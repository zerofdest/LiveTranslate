"""Local silero+euphon endpoint detection and independent CrispASR inference."""
from dataclasses import dataclass, field
import logging
import math
from pathlib import Path
import queue
import threading
import time

from livetranslate.assets import ASR_DEFAULT, ASR_MODELS, HAAS_ASR_MODEL, NANO_ASR_MODEL, VAD_DEFAULT, VAD_MODELS
from livetranslate.asr.diagnostics import watch_repetition
from livetranslate.asr.local_settings import (
    MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, PERIODIC_MAX_SPEECH_MIN_S,
    periodic_asr_parameters, periodic_interval_max_ms,
)
from livetranslate.asr.native import get_library, sentence_end_count
from livetranslate.config.defaults import (
    ASR_PARAMETER_DEFAULTS as DEFAULTS, ASR_SAMPLE_RATE as SAMPLE_RATE,
    ASR_VAD_FRAME_SAMPLES as FRAME_SAMPLES, PERIODIC_ASR_DEFAULT, PERIODIC_ASR_DEFAULTS,
    PERIODIC_ASR_KEY, PERIODIC_INTERVAL_STEP_MS, PERIODIC_FIRST_TRIGGER_MS,
)
from livetranslate.startup import mark
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR, resolve_user_path

log = logging.getLogger("LiveTranslate.ASR.CrispASR")
BACKENDS = {ASR_DEFAULT: "cohere_v2",
            NANO_ASR_MODEL: "cohere_v2", HAAS_ASR_MODEL: "haas"}
# Native ASR inference cannot be cancelled mid-call. Serialize ASR model
# lifetimes across old/new engines to avoid overlapping model loads.
_ASR_SESSION_LOCK = threading.Lock()
_STOP = object()
_FIRST_PERIODIC_SAMPLES = PERIODIC_FIRST_TRIGGER_MS * SAMPLE_RATE // 1000
_DEFAULT_PERIODIC_INTERVAL_MS = PERIODIC_ASR_DEFAULTS["periodic_interval_ms"]


@dataclass(frozen=True)
class ASRSettings:
    runtime_dir: Path
    asr_path: Path
    vad_path: Path
    backend: str
    language: str
    threshold: float
    neg_threshold: float
    min_silence_ms: int
    max_speech: float = DEFAULTS["max_speech"]
    min_speech_ms: int = DEFAULTS["vad_min_speech_duration_ms"]
    periodic_asr: bool = PERIODIC_ASR_DEFAULT
    periodic_interval_ms: int = _DEFAULT_PERIODIC_INTERVAL_MS
    euphon_path: Path = field(kw_only=True)

    @property
    def model_key(self):
        return self.runtime_dir, self.asr_path, self.vad_path, self.euphon_path, self.backend

    @property
    def vad_parameters(self):
        return (self.threshold, self.neg_threshold, self.min_silence_ms, self.max_speech,
                self.min_speech_ms, self.periodic_interval_ms)

    @classmethod
    def from_settings(cls, settings, language):
        asr_model = settings.get("asr_model") or ASR_DEFAULT
        if asr_model not in ASR_MODELS:
            raise ValueError("Unsupported CrispASR model selection")
        p = {key: settings.get(key, default) for key, default in DEFAULTS.items()}
        periodic = settings.get(PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT) is True
        if periodic:
            p.update(periodic_asr_parameters(settings))
        interval = p.get("periodic_interval_ms", _DEFAULT_PERIODIC_INTERVAL_MS)
        threshold, neg = float(p["vad_threshold"]), float(p["neg_threshold"])
        silence = int(p["vad_min_silence_duration_ms"])
        speech = p["vad_min_speech_duration_ms"]
        if type(speech) is not int or not 0 <= speech <= 2**31 - 1:
            raise ValueError("VAD minimum speech duration must be a nonnegative integer in milliseconds")
        max_speech = float(p["max_speech"])
        if not MAX_SPEECH_MIN_S <= max_speech <= MAX_SPEECH_MAX_S:
            raise ValueError(f"Max speech must be between {MAX_SPEECH_MIN_S:g} and {MAX_SPEECH_MAX_S:g} seconds")
        if periodic:
            if max_speech < PERIODIC_MAX_SPEECH_MIN_S:
                raise ValueError(f"Periodic Max speech must be at least {PERIODIC_MAX_SPEECH_MIN_S:g} seconds")
            if (type(interval) is not int or interval % PERIODIC_INTERVAL_STEP_MS
                    or not PERIODIC_INTERVAL_STEP_MS <= interval <= periodic_interval_max_ms(max_speech)):
                raise ValueError(f"Periodic ASR interval must be a positive multiple of {PERIODIC_INTERVAL_STEP_MS} ms, at most half of Max speech")
        if not (0 <= neg <= threshold <= 1) or not (0 <= silence <= 2**31 - 1):
            raise ValueError("VAD requires 0 <= neg_threshold <= threshold <= 1 and nonnegative silence duration")
        model_dir = resolve_user_path(settings.get("model_path") or MODEL_DIR).resolve()
        silero, euphon = VAD_MODELS[VAD_DEFAULT]
        return cls(
            resolve_user_path(settings.get("crispasr_path") or CRISPASR_DIR).resolve(),
            model_dir / ASR_MODELS[asr_model].filename,
            model_dir / silero.filename,
            BACKENDS[asr_model], language, threshold, neg, silence,
            max_speech, speech, periodic, interval, euphon_path=model_dir / euphon.filename,
        )


@dataclass(frozen=True)
class VADReading:
    """Latest processed native frame and the thresholds actually used for it."""
    probability: float
    threshold: float
    neg_threshold: float
    status: str


@dataclass
class _SpeechRound:
    # VAD appends frames. ASR alone updates the window state and drops frames.
    frames: list
    origin: int  # First PCM sample of this round on the capture clock.
    next_start: int = 0  # Published to VAD; relative to origin, not the buffer.
    previous_start: int = 0  # Replay start for a subsequent silence request.
    discarded_frames: int = 0


@dataclass(frozen=True)
class _PeriodicRequest:
    speech: _SpeechRound
    end: int  # Relative to the first sample in the round, including pre-roll.
    reason: str
    triggered_at: float = field(default_factory=time.perf_counter)
    triggered_wall_time: float = field(default_factory=time.time)

    @property
    def final(self):
        return self.reason != "periodic"


class VADEndpointDetector:
    """Own audio on the 320-sample grid; emit confirmed or length-limited segments."""

    def __init__(self, threshold, neg_threshold, min_silence_ms, max_speech=DEFAULTS["max_speech"],
                 min_speech_ms=DEFAULTS["vad_min_speech_duration_ms"],
                 periodic_interval_ms=_DEFAULT_PERIODIC_INTERVAL_MS, *, periodic_asr=False):
        from numpy import concatenate

        self._concatenate = concatenate
        self.current_sample = 0
        self.previous_frame = None
        self.start_sample = None
        self.pending_end_sample = None
        self.last_end_sample = 0
        self.periodic_asr = periodic_asr
        self._clear_frames()
        self._periodic_interval_samples = None
        self.update_parameters(threshold, neg_threshold, min_silence_ms, max_speech,
                               min_speech_ms, periodic_interval_ms)

    def _periodic_request(self, reason):
        length = self.current_sample - self.start_sample
        if self._speech is None:
            self._speech = _SpeechRound(self.frames, self.start_sample)
        return _PeriodicRequest(self._speech, length, reason)

    def _clear_frames(self):
        self.frames = []
        self._speech = None
        self._next_periodic = _FIRST_PERIODIC_SAMPLES
        self._last_periodic = None

    def update_parameters(self, threshold, neg_threshold, min_silence_ms, max_speech, min_speech_ms,
                          periodic_interval_ms=None):
        """Apply on the VAD worker only, preserving all timing and PCM state."""
        self.threshold = threshold
        self.neg_threshold = neg_threshold
        self.min_silence_samples = math.ceil(min_silence_ms * SAMPLE_RATE / 1000)
        self.max_speech_samples = math.ceil(max_speech * SAMPLE_RATE)
        self.min_speech_samples = math.ceil(min_speech_ms * SAMPLE_RATE / 1000)
        if periodic_interval_ms is not None:
            if (type(periodic_interval_ms) is not int or periodic_interval_ms < PERIODIC_INTERVAL_STEP_MS
                    or periodic_interval_ms % PERIODIC_INTERVAL_STEP_MS):
                raise ValueError(f"Periodic ASR interval must be a positive multiple of {PERIODIC_INTERVAL_STEP_MS} ms")
            interval_samples = periodic_interval_ms * SAMPLE_RATE // 1000
            if interval_samples != self._periodic_interval_samples:
                self._periodic_interval_samples = interval_samples
                if self._last_periodic is not None:
                    # A shortened live interval may already be overdue.
                    # Schedule it on the next frame, never replay old slots.
                    self._next_periodic = max(
                        self._last_periodic + interval_samples,
                        self.current_sample - self.start_sample + FRAME_SAMPLES,
                    )

    @property
    def in_speech(self):
        return self.start_sample is not None

    def process(self, frame, probability):
        if len(frame) != FRAME_SAMPLES:
            raise ValueError("VAD detector requires 320 samples")
        frame_start = self.current_sample
        self.current_sample += FRAME_SAMPLES
        frame = frame.copy()
        if probability >= self.threshold:
            if not self.in_speech:
                # One complete frame of look-back, or stream start. Never
                # replay a frame already included in the preceding segment.
                self.start_sample = max(self.last_end_sample, frame_start - FRAME_SAMPLES)
                if self.previous_frame is not None and self.start_sample < frame_start:
                    self.frames.append(self.previous_frame)
            self.pending_end_sample = None
        if self.in_speech:
            self.frames.append(frame)
        result = None
        if self.in_speech and probability < self.neg_threshold:
            if self.pending_end_sample is None:
                # Requested endpoint: END of the first low-probability frame.
                self.pending_end_sample = self.current_sample
            if self.current_sample - self.pending_end_sample >= self.min_silence_samples:
                # A forced cut may have already submitted the pending endpoint.
                # Never emit empty audio, replay audio or move the boundary back.
                length = self.pending_end_sample - self.start_sample
                # Measure the endpoint interval, not the later confirmation
                # time. Discard short segments before they reach the ASR queue.
                if length > 0 and length >= self.min_speech_samples:
                    if self.periodic_asr:
                        # The confirmation frame is the ASR trigger and PCM end.
                        result = self._periodic_request("silence")
                    else:
                        result = self._concatenate(self.frames[:length // FRAME_SAMPLES])
                end_sample = self.current_sample if self.periodic_asr else self.pending_end_sample
                self.last_end_sample = max(self.last_end_sample, end_sample)
                self.start_sample = self.pending_end_sample = None
                self._clear_frames()
        # A punctuation cut or a committed preview advances the uncommitted
        # ASR window. Reset only the Max speech clock to that sample; the VAD
        # round, silence candidate and periodic schedule stay on their old clock.
        # A result from a finished round cannot change this round's deadline.
        max_start = self.start_sample
        if self.periodic_asr and self._speech is not None:
            max_start += self._speech.next_start
        if self.in_speech and self.current_sample - max_start >= self.max_speech_samples:
            # Apply the same minimum to forced segments, including when
            # Max speech was configured below the minimum speech duration.
            if self.current_sample - self.start_sample >= self.min_speech_samples:
                result = (self._periodic_request("max speech") if self.periodic_asr
                          else self._concatenate(self.frames))
            self.last_end_sample = self.current_sample
            if self.periodic_asr:
                # Max speech ends this VAD round. The next threshold crossing
                # starts a fresh periodic schedule at or after this boundary.
                self.start_sample = self.pending_end_sample = None
            else:
                # Non-periodic forced cuts preserve speech state and pending silence.
                self.start_sample = self.current_sample
            self._clear_frames()
        elif self.periodic_asr and self.in_speech:
            elapsed = self.current_sample - self.start_sample
            # Deadlines use the shared 20 ms grid. A hot interval change can
            # make one overdue; emit once, then preserve the sample cadence.
            if elapsed >= self._next_periodic:
                result = self._periodic_request("periodic")
                self._last_periodic = elapsed
                self._next_periodic += self._periodic_interval_samples
        # The hysteresis band preserves the candidate; only >= threshold
        # cancels it. Confirmation is evaluated on a low-probability frame.
        self.previous_frame = frame
        return result


class CrispASREngine:
    """Keep native models and their owner threads across audio source changes."""

    def __init__(self, settings, on_result, on_connection, *, on_trigger=None):
        self.settings = settings
        self.on_result = on_result
        self.on_connection = on_connection
        self.on_trigger = on_trigger
        self._workers = None
        self._retired = []

    @property
    def _session(self):
        workers = self._workers
        return workers.session if workers is not None else None

    @property
    def generation(self):
        session = self._session
        return session.generation if session is not None else None

    @property
    def model_ready(self):
        """Combined ASR/VAD ready event for the current capture generation."""
        session = self._session
        return session.ready if session is not None else None

    @property
    def model_failed(self):
        session = self._session
        return session is not None and session.cancelled.is_set()

    @property
    def vad_reading(self):
        session = self._session
        if session is None or not session.ready.is_set() or session.cancelled.is_set():
            return None
        return session.vad_reading

    def update_runtime_settings(self, settings):
        """Publish a complete immutable snapshot without replacing workers."""
        if self.settings.model_key != settings.model_key:
            raise ValueError("Model changes require a new ASR engine")
        self.settings = settings
        session = self._session
        if session is not None:
            session.update_runtime_settings(settings)

    def start(self, generation):
        session = _CaptureSession(self, generation)
        if self._workers is not None and self._workers.switch_source(session):
            return
        self.suspend()
        self._retired = [w for w in self._retired if w.alive]
        self._workers = _ModelWorkers(session)
        self._workers.start()

    def feed_audio(self, chunk):
        session = self._session
        if session is not None:
            session.feed_audio(chunk)

    def suspend(self):
        workers, self._workers = self._workers, None
        if workers is not None:
            workers.cancel()
            self._retired.append(workers)

    def finish(self, timeout=10.0):
        workers = self._workers
        if workers is None:
            return
        workers.session.finish()
        workers.join(timeout)
        if workers.alive:
            log.warning("Timed out waiting for local CrispASR; cancelling remaining work")
            workers.cancel()

    def shutdown(self):
        self.suspend()
        deadline = time.monotonic() + 1.5
        for workers in self._retired:
            workers.join(max(0, deadline - time.monotonic()))
        self._retired = [w for w in self._retired if w.alive]


class _ModelWorkers:
    """Own a pair of native models, independent of the current audio queues."""

    def __init__(self, session):
        self.session = session
        self.lock = threading.Lock()
        self.stopped = threading.Event()
        self.asr_ready = threading.Event()
        self.asr_thread = threading.Thread(target=self._run_asr, name="CrispASR-ASR", daemon=True)
        self.vad_thread = threading.Thread(target=self._run_vad, name="Silero-Euphon-VAD-CPU", daemon=True)

    @property
    def alive(self):
        return self.vad_thread.is_alive() or self.asr_thread.is_alive()

    def start(self):
        try:
            self.asr_thread.start()
            self.vad_thread.start()
        except BaseException:
            self.cancel()
            raise

    def join(self, timeout):
        deadline = time.monotonic() + timeout
        for thread in (self.vad_thread, self.asr_thread):
            if thread.ident is not None:  # Either worker may have failed to start.
                thread.join(max(0, deadline - time.monotonic()))

    def switch_source(self, session):
        with self.lock:
            old = self.session
            if self.stopped.is_set() or old.cancelled.is_set() or old.finishing:
                return False
            # Loaded models can accept new PCM immediately. Only the VAD
            # owner will consume it, after resetting its native stream.
            if old.ready.is_set():
                session.ready.set()
            # Publish first. Both workers will pick up the latest generation
            # when woken, even after several switches during one native call.
            self.session = session
            old.cancel()
            return True

    def cancel(self):
        with self.lock:
            self.stopped.set()
            self.session.cancel()

    def _fail(self, exc, stage, session=None):
        with self.lock:
            if self.stopped.is_set() or (session is not None and session is not self.session):
                return
            self.stopped.set()
            current = self.session
            current.cancel()
        mark(f"FAILED: {stage}: {str(exc)[:300]}")
        log.error("Local CrispASR: %s", exc, exc_info=True)
        current.engine.on_connection(current.generation, False)

    def _run_sessions(self, process, model, stage):
        while not self.stopped.is_set():
            session = self.session
            try:
                process(session, model)
            except Exception as exc:
                # An old source can still be inside a native call at switch.
                # Its error, like its transcript, belongs to that source only.
                self._fail(exc, stage, session)
            if session is self.session:
                return

    def _run_asr(self):
        mark("ASR worker started")
        cfg = self.session.settings
        model = None
        acquired = False
        try:
            # The preceding engine may still be inside a native ASR call.
            while not self.stopped.is_set():
                if _ASR_SESSION_LOCK.acquire(timeout=0.1):
                    acquired = True
                    break
            if not acquired or self.stopped.is_set():
                return
            if not cfg.asr_path.is_file():
                raise FileNotFoundError(cfg.asr_path)
            mark("ASR model file validated")
            mark("CrispASR DLL initialization started")
            self.library = get_library(cfg.runtime_dir)
            mark("CrispASR DLL loaded")
            mark("ASR model load started")
            model = self.library.open_asr(cfg.asr_path, cfg.backend, cfg.language)
            log.info("Local ASR loaded: backend=%s, language=%s, prefer_gpu=True", cfg.backend, cfg.language)
            # Session open registers ggml backends. CPU VAD can now initialize.
            if self.stopped.is_set():
                return
            mark("ASR model ready")
            self.asr_ready.set()
            self._run_sessions(_CaptureSession._run_asr, model, "ASR")
        except Exception as exc:
            self._fail(exc, "ASR")
        finally:
            try:
                if model is not None:
                    model.close()
            finally:
                if acquired:
                    _ASR_SESSION_LOCK.release()

    def _run_vad(self):
        mark("VAD worker started")
        cfg = self.session.settings
        vad = None
        try:
            for path in (cfg.vad_path, cfg.euphon_path):
                if not path.is_file():
                    raise FileNotFoundError(path)
            mark("VAD model file validated")
            while not self.asr_ready.wait(0.1):
                if self.stopped.is_set():
                    return
            if self.stopped.is_set():
                return
            mark("VAD model load started")
            vad = self.library.open_vad(cfg.vad_path, cfg.euphon_path)
            if self.stopped.is_set():
                return
            self._run_sessions(_CaptureSession._run_vad, vad, "VAD")
        except Exception as exc:
            self._fail(exc, "VAD")
        finally:
            if vad is not None:
                vad.close()


class _CaptureSession:
    """Per-source PCM, VAD state, pending requests and result generation."""

    def __init__(self, engine, generation):
        self.engine = engine
        self.generation = generation
        self.settings = engine.settings
        self.cancelled = threading.Event()
        self.ready = threading.Event()
        self.vad_reading = None
        self.audio = queue.Queue()
        self.segments = queue.Queue()
        self.lock = threading.Lock()
        self.queued_samples = 0
        self.finishing = False
        self.error = None

    def update_runtime_settings(self, settings):
        with self.lock:
            self.settings = settings

    def feed_audio(self, chunk):
        with self.lock:
            if not self.ready.is_set() or self.finishing or self.cancelled.is_set():
                return
            import numpy as np

            pcm = np.array(chunk, dtype=np.float32, order="C", copy=True).reshape(-1)
            if self.queued_samples + len(pcm) > 12 * SAMPLE_RATE:
                # Never silently skip frames and then join unrelated audio.
                self.error = "VAD audio queue exceeded 12 seconds"
                self.cancelled.set()
                self.ready.clear()
                self.audio.put(_STOP)
                return
            self.queued_samples += len(pcm)
            self.audio.put(pcm)

    def cancel(self):
        with self.lock:
            self.cancelled.set()
            self.ready.clear()
            self.audio.put(_STOP)
            self.segments.put(_STOP)

    def finish(self):
        with self.lock:
            self.finishing = True
            self.audio.put(_STOP)

    def _trigger(self, reason):
        if self.cancelled.is_set():
            return False
        callback = self.engine.on_trigger
        if callback is not None:
            # Resolve any deferred prefix even if inference returns no text.
            callback(self.generation, reason)
        return not self.cancelled.is_set()

    def _run_asr(self, model):
        while not self.cancelled.is_set():
            item = self.segments.get()
            if item is _STOP or self.cancelled.is_set():
                break
            pcm, language = item
            # The language is a per-inference argument, not a model-load option.
            model.language = language
            if isinstance(pcm, _PeriodicRequest):
                self._run_periodic_asr(model, pcm, language)
                continue
            if not self._trigger("segment"):
                break
            started_at = time.perf_counter()
            text = model.transcribe(pcm).strip()
            elapsed = (time.perf_counter() - started_at) * 1000
            if self.cancelled.is_set():
                continue
            if text:
                self.engine.on_result(self.generation, text, elapsed, language,
                                      len(pcm) * 1000 / SAMPLE_RATE)

    def _run_periodic_asr(self, model, request, language):
        import numpy as np

        speech = request.speech
        silent_endpoint = request.reason == "silence"
        start_sample = speech.previous_start if silent_endpoint else speech.next_start
        first_frame, offset = divmod(start_sample, FRAME_SAMPLES)
        last_frame = request.end // FRAME_SAMPLES
        # The next silence endpoint may replay this window from its start.
        # Release older whole frames and retain the partial starting frame.
        del speech.frames[:first_frame - speech.discarded_frames]
        speech.discarded_frames = first_frame
        pcm = np.concatenate(speech.frames[:last_frame - speech.discarded_frames])[offset:]
        if len(pcm) != request.end - start_sample:
            raise RuntimeError("Periodic ASR PCM does not match its requested sample range")

        if not self._trigger(request.reason):
            return
        started_at = time.perf_counter()
        watch = None
        if request.final:
            text = model.transcribe(pcm)
            cut = None
        else:
            with watch_repetition(enabled=self.settings.backend == "cohere_v2") as watch:
                text, cut = model.transcribe(pcm, find_sentence_cut=True)
        elapsed = (time.perf_counter() - started_at) * 1000
        completed_wall_time = time.time()
        if self.cancelled.is_set():
            return

        text = text.strip()
        marks = sentence_end_count(text)
        history_text = ""
        speech.previous_start = start_sample
        defer_history = False
        if request.final:
            history_text = text
            decision = "submit entire result to history" if text else "empty result"
        elif watch is not None and watch.found:
            # Commit once instead of deferring a prefix from this same window.
            # Neither a queued preview nor silence may replay committed audio.
            speech.next_start = speech.previous_start = request.end
            history_text = text
            action = "submit entire result to history" if text else "empty result"
            decision = f"repetitive decode, {action}, next start {request.end * 1000 / SAMPLE_RATE:.0f} ms"
        elif cut is not None:
            history_text, cut_samples = cut
            next_start = start_sample + cut_samples
            speech.next_start = next_start
            defer_history = bool(text and history_text)
            next_ms = next_start * 1000 / SAMPLE_RATE
            decision = f"next start {next_ms:.0f} ms, defer history prefix until next ASR trigger: {history_text}"
            if history_text.endswith("、"):
                decision += " (Japanese comma fallback)"
        else:
            decision = f"keep start at {start_sample * 1000 / SAMPLE_RATE:.0f} ms"
            if marks >= 2:
                decision += " (no matching punctuated word with a usable t1)"

        # Keep input, raw hypothesis and decision together even if the GUI or
        # translation worker falls behind. The text can change on a larger input.
        label = f"endpoint ({request.reason})" if request.final else "periodic"
        start_ms = start_sample * 1000 / SAMPLE_RATE
        end_ms = (start_sample + len(pcm)) * 1000 / SAMPLE_RATE
        origin_ms = speech.origin * 1000 / SAMPLE_RATE
        wait_ms = (started_at - request.triggered_at) * 1000
        message = (
            f"VAD ASR {label}: {start_ms:.0f}–{end_ms:.0f} ms "
            f"(generation {self.generation}, round start {origin_ms:.0f} ms, "
            f"PCM {len(pcm)} samples, wait {wait_ms:.0f} ms)\n"
            f"CrispASR [{language}] ({elapsed:.0f}ms): {' '.join(text.splitlines()) or '(empty)'}\n"
            f"VAD ASR decision ({marks} punctuation marks incl. virtual end): {' '.join(decision.splitlines())}"
        )
        log.info(message, extra={
            "show_on_main_console": True,
            "vad_triggered_wall_time": request.triggered_wall_time,
            "asr_completed_wall_time": completed_wall_time,
        })
        if text:
            self.engine.on_result(self.generation, text, elapsed, language,
                                  len(pcm) * 1000 / SAMPLE_RATE, history_text, defer_history)

    def _put_segment(self, segment, language):
        self.segments.put_nowait((segment, language))
        if not isinstance(segment, _PeriodicRequest):
            log.info("VAD segment: %.0f ms", len(segment) * 1000 / SAMPLE_RATE)

    def _run_vad(self, vad):
        cfg = self.settings
        # Only the VAD owner touches the recurrent state. Reset the pair on
        # the first actual frame, including after a mid-frame source switch.
        vad.reset_stream()
        try:
            # Audio processing needs NumPy; model/DLL preload does not.
            import numpy as np

            detector = VADEndpointDetector(*cfg.vad_parameters, periodic_asr=cfg.periodic_asr)
            remainder = np.empty(0, dtype=np.float32)
            with self.lock:
                if self.error:
                    raise RuntimeError(self.error)
                if self.cancelled.is_set():
                    return
                self.ready.set()
            mark("silero+euphon VAD ready")
            self.engine.on_connection(self.generation, True)
            log.info("Local streaming silero+euphon ready: CPU, threshold=%s, neg_threshold=%s, silence=%sms, max_speech=%ss, min_speech=%sms",
                     cfg.threshold, cfg.neg_threshold, cfg.min_silence_ms, cfg.max_speech, cfg.min_speech_ms)
            while not self.cancelled.is_set():
                chunk = self.audio.get()
                if chunk is _STOP:
                    break
                with self.lock:
                    self.queued_samples -= len(chunk)
                data = np.concatenate((remainder, chunk)) if len(remainder) else chunk
                end = len(data) // FRAME_SAMPLES * FRAME_SAMPLES
                for offset in range(0, end, FRAME_SAMPLES):
                    if self.cancelled.is_set():
                        break
                    frame = data[offset:offset + FRAME_SAMPLES]
                    probability = vad.probability(frame)
                    # Capture one settings snapshot at the frame boundary.
                    # VAD state is only mutated on this worker, never by the GUI.
                    with self.lock:
                        live = self.settings
                    if live is not cfg:
                        # Finish any open round with the parameters and mode
                        # that scheduled its requests before changing modes.
                        switching = live.periodic_asr != detector.periodic_asr
                        if not switching or not detector.in_speech or not detector.frames:
                            if switching:
                                detector.start_sample = detector.pending_end_sample = None
                            detector.periodic_asr = live.periodic_asr
                            detector.update_parameters(*live.vad_parameters)
                            cfg = live
                    segment = detector.process(frame, probability)
                    # Publish the whole immutable reading in one assignment, so
                    # the monitor cannot mix a probability with other thresholds.
                    self.vad_reading = VADReading(
                        probability, detector.threshold, detector.neg_threshold,
                        "SPEECH" if detector.in_speech else "SILENCE",
                    )
                    if segment is not None:
                        self._put_segment(segment, live.language)
                remainder = data[end:].copy()
            if self.error:
                raise RuntimeError(self.error)
            # Do not synthesize silence or force an unconfirmed endpoint on stop.
            # Drain only segments already emitted by the detector.
            if not self.cancelled.is_set():
                self.segments.put_nowait(_STOP)
        finally:
            self.ready.clear()
            self.vad_reading = None
