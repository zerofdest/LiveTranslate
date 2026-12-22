"""Audio capture, native ABI, segmentation and ASR worker lifecycle."""
import ctypes as C
from dataclasses import replace
import queue
import threading
import time
from unittest.mock import Mock, patch

import numpy as np
import pytest

from livetranslate.asr.crispasr import ASRSettings, CrispASREngine, VADEndpointDetector, VADReading
from livetranslate.asr.native import FRAME_SAMPLES as N, ASRModel, SileroVAD, OpenParams, VADContextParams
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.audio import capture as audio_capture
from livetranslate.pipeline.controller import LiveTranslateApp

@pytest.fixture
def capture(monkeypatch):
    monkeypatch.setattr(audio_capture.pyaudio, "PyAudio", Mock())
    capture = audio_capture.AudioCapture()
    assert capture.chunk_duration == 0.032
    assert capture.sample_rate == 16000
    capture._native_rate = 48000
    capture._stream = Mock()
    capture._stream.get_read_available.return_value = 1536
    capture._stream.read.return_value = np.ones((1536, 2), dtype=np.float32).tobytes()
    capture._running = True
    return capture


def test_source_change_discards_queued_and_in_flight_audio(capture):
    capture.audio_queue.put((np.ones(512), None))

    def resample(*args):
        capture.set_device("Headphones")
        capture._running = False
        return np.ones(512)

    capture._resample_to_mono = resample
    capture._read_loop()

    assert capture.audio_queue.empty()
    assert capture._restart_event.is_set()
    assert capture.source_revision == 1


def test_default_device_read_still_delivers_audio(capture):
    def read(*args, **kwargs):
        capture._running = False
        return capture._stream.read.return_value

    capture._stream.read.side_effect = read
    capture._read_loop()

    samples, mic_rms = capture.get_audio(timeout=0)
    np.testing.assert_array_equal(samples, np.ones(512))
    assert mic_rms is None


def frame(i):
    return np.full(N, i, dtype=np.float32)


class FakeVAD:
    def __init__(self, probabilities):
        self.probabilities = iter(probabilities)
        self.closed = False
        self.frames = []
        self.worker_ids = set()
    def probability(self, pcm):
        self.worker_ids.add(threading.get_ident())
        self.frames.append(pcm.copy())
        return next(self.probabilities)
    def close(self):
        self.closed = True


class FakeASR:
    def __init__(self):
        self.closed = False
        self.audio = []
        self.languages = []
        self.worker_ids = set()
        self.started = threading.Event()
        self.release = threading.Event()
    def transcribe(self, pcm):
        self.worker_ids.add(threading.get_ident())
        self.audio.append(pcm.copy())
        self.languages.append(self.language)
        self.started.set()
        if not self.release.wait(3):
            raise RuntimeError("test did not release inference")
        return "認識結果"
    def close(self):
        self.closed = True


class FakeLibrary:
    def __init__(self, probs):
        self.vad = FakeVAD(probs)
        self.asr = FakeASR()
        self.open_args = None
    def open_asr(self, *args):
        self.open_args = args
        return self.asr
    def open_vad(self, path):
        self.vad_path = path
        return self.vad


@pytest.fixture
def worker(tmp_path, monkeypatch):
    active = []

    def start(probabilities, max_speech=5.0, min_speech_ms=0):
        asr_path, vad_path = tmp_path / "speech.gguf", tmp_path / "vad.bin"
        asr_path.touch()
        vad_path.touch()
        cfg = ASRSettings(tmp_path, asr_path, vad_path, "cohere_v2", "ja", .6, .35, 32, max_speech, min_speech_ms)
        lib = FakeLibrary(probabilities)
        results, status = queue.Queue(), queue.Queue()
        monkeypatch.setattr("livetranslate.asr.crispasr.get_library", lambda _: lib)
        engine = CrispASREngine(cfg, lambda *a: results.put(a), lambda *a: status.put(a))
        active.append((engine, lib))
        engine.start(7)
        assert status.get(timeout=3) == (7, True)
        return engine, lib, results, status, cfg

    yield start
    for engine, lib in active:
        lib.asr.release.set()
        engine.shutdown()


def wait_until(predicate, timeout=3):
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        time.sleep(.01)
    assert predicate()


def test_frames_and_workers_are_independent(worker):
    engine, lib, results, _, cfg = worker([.1, .8, .1, .1, .1, .9, .1, .1, .9])
    audio = np.concatenate([frame(i) for i in range(9)])
    # Arbitrary capture chunk sizes do not change the VAD frame grid.
    for offset in range(0, len(audio), 733):
        engine.feed_audio(audio[offset:offset+733])
    assert lib.asr.started.wait(3)
    wait_until(lambda: len(lib.vad.frames) == 9)
    assert results.empty()
    lib.asr.release.set()
    engine.finish()
    assert lib.open_args == (cfg.asr_path, "cohere_v2", "ja")
    assert lib.vad_path == cfg.vad_path
    assert len(lib.asr.audio) == 2  # Unconfirmed tail must not be emitted.
    np.testing.assert_array_equal(lib.asr.audio[0], np.repeat([0, 1, 2], N))
    np.testing.assert_array_equal(lib.asr.audio[1], np.repeat([4, 5, 6], N))
    assert lib.vad.worker_ids != lib.asr.worker_ids
    assert lib.vad.closed and lib.asr.closed
    for _ in range(2):
        generation, text, elapsed, language, vad_ms = results.get(timeout=1)
        assert (generation, text, language) == (7, "認識結果", "ja")
        assert elapsed >= 0
        assert vad_ms == 96


def test_max_speech_queues_while_previous_asr_is_running(worker):
    engine, lib, results, _, _ = worker([.8] * 9 + [.1, .1], .128)
    engine.feed_audio(np.concatenate([frame(i) for i in range(4)]))
    assert lib.asr.started.wait(3)
    assert engine.vad_status == "SPEECH"
    engine.feed_audio(np.concatenate([frame(i) for i in range(4, 11)]))
    wait_until(lambda: engine.vad_status == "SILENCE")
    assert results.empty()
    lib.asr.release.set()
    engine.finish()
    assert len(lib.asr.audio) == results.qsize() == 3
    for segment, indices in zip(lib.asr.audio, [range(4), range(4, 8), range(8, 10)]):
        np.testing.assert_array_equal(segment, np.repeat(indices, N))
        assert results.get(timeout=1)[4] == len(indices) * 32


def test_live_settings_preserve_workers_buffer_and_language(worker):
    engine, lib, results, status, cfg = worker([.8] * 7 + [.5, .5, .1, .1], .128)
    session = engine._session
    engine.feed_audio(np.concatenate([frame(i) for i in range(4)]))
    assert lib.asr.started.wait(3)
    live = replace(cfg, max_speech=.256, threshold=.7,
                   neg_threshold=.6, min_silence_ms=0, language="en")
    engine.update_runtime_settings(live)
    assert engine._session is session
    engine.feed_audio(np.concatenate([frame(i) for i in range(4, 11)]))
    lib.asr.release.set()
    engine.finish()
    assert len(lib.asr.audio) == 2
    np.testing.assert_array_equal(lib.asr.audio[0], np.repeat(range(4), N))
    np.testing.assert_array_equal(lib.asr.audio[1], np.repeat(range(4, 8), N))
    assert lib.asr.languages == ["ja", "en"]
    assert [results.get(timeout=1)[3] for _ in range(2)] == ["ja", "en"]
    assert status.empty()
    assert engine.settings == live


def test_vad_reading_tracks_native_frames_and_applied_thresholds(worker):
    engine, lib, _, _, cfg = worker([.2, .8, .1, .45, .45])
    assert engine.vad_reading is None  # No fabricated startup probability.

    def process(index, expected):
        engine.feed_audio(frame(index))
        wait_until(lambda: engine.vad_reading == expected)

    process(0, VADReading(.2, .6, .35, "SILENCE"))
    process(1, VADReading(.8, .6, .35, "SPEECH"))
    # The raw probability falls immediately, but speech state is retained
    # until the configured silence duration is actually confirmed.
    process(2, VADReading(.1, .6, .35, "SPEECH"))
    engine.update_runtime_settings(replace(cfg, threshold=.75, neg_threshold=.5))
    assert engine.vad_reading == VADReading(.1, .6, .35, "SPEECH")
    process(3, VADReading(.45, .75, .5, "SILENCE"))
    process(4, VADReading(.45, .75, .5, "SILENCE"))
    lib.asr.release.set()
    engine.finish()
    assert engine.vad_reading is None
    engine.suspend()
    assert engine.vad_reading is None


def test_vad_confirms_silence_with_preroll_and_excludes_unconfirmed_tail():
    detector = VADEndpointDetector(.6, .35, 100, min_speech_ms=0)
    probs = [.05, .2, .6, .9, .1, .2, .4, .2, .1]
    output = [detector.process(frame(i), p) for i, p in enumerate(probs)]
    assert all(x is None for x in output[:-1])
    np.testing.assert_array_equal(output[-1], np.repeat([1, 2, 3, 4], N))
    assert not detector.in_speech

    # 500 ms of low probability is not confirmed until the next 32 ms frame.
    detector = VADEndpointDetector(.6, .35, 500, min_speech_ms=0)
    detector.process(frame(0), .8)
    for i in range(1, 17):
        assert detector.process(frame(i), .1) is None
    np.testing.assert_array_equal(detector.process(frame(17), .1), np.repeat([0, 1], N))


def test_vad_cut_during_pending_silence_never_replays_or_emits_empty_audio():
    detector = VADEndpointDetector(.6, .35, 96, max_speech=.128, min_speech_ms=0)
    for i, p in enumerate([.8, .8, .1]):
        assert detector.process(frame(i), p) is None
    np.testing.assert_array_equal(detector.process(frame(3), .1), np.repeat(range(4), N))
    assert detector.in_speech
    assert detector.pending_end_sample == 3 * N
    assert detector.process(frame(4), .1) is None
    assert detector.process(frame(5), .1) is None
    assert not detector.in_speech
    assert detector.last_end_sample == 4 * N

    # If natural confirmation and maximum duration occur together, prefer silence.
    detector = VADEndpointDetector(.6, .35, 64, max_speech=.128, min_speech_ms=0)
    for i, p in enumerate([.8, .1, .1]):
        assert detector.process(frame(i), p) is None
    np.testing.assert_array_equal(detector.process(frame(3), .1), np.repeat([0, 1], N))
    assert not detector.in_speech


def test_min_speech_discards_short_confirmed_segment_and_keeps_next(worker):
    # First endpoint length: 3 frames (96 ms); second: 8 frames (256 ms).
    # Both are confirmed with one additional low-probability frame.
    probs = [.1, .8, .1, .1, .1] + [.8] * 6 + [.1, .1]
    engine, lib, results, _, _ = worker(probs, min_speech_ms=250)
    lib.asr.release.set()
    engine.feed_audio(np.concatenate([frame(i) for i in range(len(probs))]))
    engine.finish()
    assert len(lib.asr.audio) == results.qsize() == 1
    np.testing.assert_array_equal(lib.asr.audio[0], np.repeat(range(4, 12), N))


@pytest.mark.parametrize("min_ms,accepted", [(250, True), (256, True), (257, False)])
def test_min_speech_uses_endpoint_not_confirmation_time(min_ms, accepted):
    detector = VADEndpointDetector(.6, .35, 250, min_speech_ms=min_ms)
    probs = [.8] * 7 + [.1] * 9  # 256 ms endpoint, then 256 ms confirmation.
    output = [detector.process(frame(i), p) for i, p in enumerate(probs)]
    assert all(value is None for value in output[:-1])
    assert not detector.in_speech and detector.last_end_sample == 8 * N
    assert detector.frames == [] and detector.pending_end_sample is None
    if accepted:
        np.testing.assert_array_equal(output[-1], np.repeat(range(8), N))
    else:
        assert output[-1] is None


def test_min_speech_hot_update_during_pending_silence_and_forced_cuts():
    detector = VADEndpointDetector(.6, .35, 64, min_speech_ms=250)
    for i, p in enumerate([.8, .1, .1]):
        assert detector.process(frame(i), p) is None
    detector.update_parameters(.6, .35, 64, 5.0, 64)
    np.testing.assert_array_equal(detector.process(frame(3), .1), np.repeat(range(2), N))

    detector = VADEndpointDetector(.6, .35, 64, max_speech=.128)
    for i in range(4):
        assert detector.process(frame(i), .8) is None
    assert detector.in_speech and detector.start_sample == detector.last_end_sample == 4 * N
    detector.update_parameters(.6, .35, 64, .128, 128)
    for i in range(4, 7):
        assert detector.process(frame(i), .8) is None
    np.testing.assert_array_equal(detector.process(frame(7), .8), np.repeat(range(4, 8), N))


def test_min_speech_defaults_and_validation():
    from livetranslate.config.defaults import ASR_PARAMETER_DEFAULTS

    assert ASRSettings.from_settings({}, "ja").min_speech_ms == ASR_PARAMETER_DEFAULTS["vad_min_speech_duration_ms"]
    assert ASRSettings.from_settings({"vad_min_speech_duration_ms": 0}, "ja").min_speech_ms == 0
    for invalid in (-1, 2**31, 1.5, True):
        with pytest.raises(ValueError):
            ASRSettings.from_settings({"vad_min_speech_duration_ms": invalid}, "ja")


@pytest.mark.parametrize("language", ["auto", "ja", "en", "zh", None])
def test_haas_asr_settings_force_japanese(language):
    assert ASRSettings.from_settings({"asr_model": "haas-ja-v1.0"}, language).language == "ja"
    for model in ("cohere-transcribe-2", "cohere-transcribe-2-nano"):
        assert ASRSettings.from_settings({"asr_model": model}, language).language == (language or "auto")


def test_native_streaming_vad_keeps_context_and_frees_it():
    lib = Mock()
    lib.vad_defaults.return_value = VADContextParams(4, True, 0)
    lib.vad_init.return_value = 99
    lib.vad_enable_context.return_value = True
    lib.vad_reset.return_value = lib.vad_continue.return_value = True
    lib.vad_count.return_value = 1
    lib.vad_probs.return_value = (C.c_float * 1)(.75)
    vad = SileroVAD(lib, "vad.bin")
    params = lib.vad_init.call_args.args[1]
    assert not params.use_gpu and params.n_threads == 1
    assert vad.probability(frame(0)) == vad.probability(frame(1)) == .75
    lib.vad_reset.assert_called_once()
    lib.vad_continue.assert_called_once()
    vad.close()
    lib.vad_free.assert_called_once_with(99)


@pytest.mark.parametrize("model,expected_backend,language,gpu_device", [
    ("cohere-transcribe-2", "cohere_v2", "auto", 0),
    ("haas-ja-v1.0", "haas", "ja", 123),
])
def test_native_asr_accepts_cpu_or_gpu_and_releases_results(model, expected_backend, language, gpu_device):
    cfg = ASRSettings.from_settings({"asr_model": model}, language)
    lib = Mock()
    lib.asr_rate.return_value = 16000
    lib.asr_open.return_value = 99
    lib.asr_word_timestamps.return_value = 0
    lib.gpu_device.return_value = gpu_device
    lib.asr_transcribe.return_value = lib.asr_transcribe_lang.return_value = 100
    lib.asr_count.return_value = 1
    lib.asr_text.return_value = "日本語".encode()
    asr = ASRModel(lib, cfg.asr_path, cfg.backend, cfg.language)
    _, backend, ptr = lib.asr_open.call_args.args
    params = C.cast(ptr, C.POINTER(OpenParams)).contents
    assert backend == expected_backend.encode()
    assert (params.abi_version, params.use_gpu) == (2, 1)
    lib.gpu_device.assert_not_called()
    assert asr.transcribe(frame(0)) == "日本語"
    if language == "auto":
        lib.asr_transcribe.assert_called_once()
        lib.asr_transcribe_lang.assert_not_called()
    else:
        lib.asr_transcribe.assert_not_called()
        assert lib.asr_transcribe_lang.call_args.args[-1] == language.encode()
    lib.asr_result_free.assert_called_once_with(100)
    asr.close()
    lib.asr_close.assert_called_once_with(99)


def test_hot_settings_keep_model_and_source_change_restarts_session():
    app = object.__new__(LiveTranslateApp)
    app._config = {"audio": {"sample_rate": 16000}, "asr": {"language": "ja"}}
    app._asr_lock = threading.RLock()
    engine = app._asr = CrispASREngine(ASRSettings.from_settings({}, "ja"), Mock(), Mock())
    app._asr_config_key = ({}, "ja")
    app._asr_generation = 7
    app._audio = Mock(source_revision=1)
    app._crispasr_audio_revision = 1
    app._overlay = app._panel = None
    app._accept_asr_results = True
    app._start_crispasr_session = Mock()
    app._asr_queue = queue.Queue()
    app._process_segment_text = Mock()
    app._on_crispasr_result(7, "old", 12, "ja", 320)
    app._configure_crispasr({"asr_language": "en", CRISPASR_SETTINGS: {
        "max_speech": 2.5, "vad_threshold": .7, "neg_threshold": .2,
        "vad_min_silence_duration_ms": 100, "vad_min_speech_duration_ms": 320,
    }})
    assert app._asr is engine and app._asr_generation == 7
    assert engine.settings.vad_parameters == (.7, .2, 100, 2.5, 320)
    app._start_crispasr_session.assert_not_called()
    app._on_crispasr_result(7, "new", 13, "en", 640)
    app._asr_queue.put(None)
    app._asr_loop()
    assert [c.args for c in app._process_segment_text.call_args_list] == [
        ("old", "ja", 12, 320), ("new", "en", 13, 640)]
    app._audio.source_revision = 2
    app._configure_crispasr({CRISPASR_SETTINGS: {"max_speech": 2.5}})
    app._start_crispasr_session.assert_called_once_with()


def test_preloaded_session_is_adopted_without_reloading(worker):
    engine, lib, _, _, cfg = worker([.1, .9, .1, .1])
    session = engine._session
    assert engine.model_ready.is_set()
    app = object.__new__(LiveTranslateApp)
    app._config = {"audio": {"sample_rate": 16000}, "asr": {"language": "ja"}}
    app._asr_lock = threading.RLock()
    app._asr = None
    app._asr_generation = 0
    app._audio = Mock(source_revision=2)
    app._overlay = app._panel = None
    app._start_crispasr_session = Mock()
    app.adopt_preloaded(engine)
    with patch.object(ASRSettings, "from_settings", return_value=cfg):
        app._configure_crispasr({"asr_language": "ja"})
    assert app._asr is engine and engine._session is session
    assert app._crispasr_audio_revision == 2
    assert app._is_current_crispasr_session(session.generation)
    app._start_crispasr_session.assert_not_called()
    engine.suspend()
    assert not session.ready.is_set()
    assert engine.model_ready is None


def test_vad_logs_only_accepted_pcm_duration(worker, caplog):
    import logging
    caplog.set_level(logging.INFO, logger="LiveTranslate.ASR.CrispASR")
    engine, lib, _, _, _ = worker([.8, .1, .1, .1, .8, .8, .8, .1, .1],
                                   min_speech_ms=100)
    lib.asr.release.set()
    engine.feed_audio(np.concatenate([frame(i) for i in range(9)]))
    engine.finish()
    messages = [r.message for r in caplog.records if r.message.startswith("VAD segment:")]
    assert messages == ["VAD segment: 160 ms"]



def test_native_callback_suppresses_routine_vad_frame_logs(caplog):
    import logging
    from livetranslate.asr.native import _native_log

    caplog.set_level(logging.DEBUG, logger="LiveTranslate.ASR.Native")
    for text in (
        b"detecting speech in 512 samples",
        b"n_chunks: 1",
        b"props size: 1",
        b"vad time = 0.18 ms processing 512 samples",
    ):
        _native_log(2, b"whisper_vad_detect_speech_impl: " + text + b"\r\n", None)
    _native_log(1, b"whisper_vad_detect_speech_impl: routine debug", None)
    _native_log(2, b"whisper_vad_init_from_file_with_params: model loaded", None)
    _native_log(3, b"whisper_vad_detect_speech_impl: native warning", None)
    _native_log(4, b"whisper_vad_detect_speech_impl: native error", None)
    assert [(record.levelno, record.message) for record in caplog.records] == [
        (logging.INFO, "whisper_vad_init_from_file_with_params: model loaded"),
        (logging.WARNING, "whisper_vad_detect_speech_impl: native warning"),
        (logging.ERROR, "whisper_vad_detect_speech_impl: native error"),
    ]
