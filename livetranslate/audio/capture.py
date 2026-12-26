"""WASAPI capture with independent loopback and microphone sample clocks."""

import logging
import queue
import threading
import time

import numpy as np
import pyaudiowpatch as pyaudio

from livetranslate.audio.endpoints import active_endpoints
from livetranslate.audio.resample import StreamingResampler
from livetranslate.config.defaults import STARTUP_CONFIG

log = logging.getLogger("LiveTranslate.Audio")

DEVICE_CHECK_INTERVAL = 2.0  # seconds


def _wasapi_info(pa):
    for index in range(pa.get_host_api_count()):
        info = pa.get_host_api_info_by_index(index)
        if "WASAPI" in info["name"]:
            return info
    raise RuntimeError("WASAPI host API not found")


def _devices(pa, host_index):
    for i in range(pa.get_device_count()):
        dev = pa.get_device_info_by_index(i)
        if dev["hostApi"] == host_index:
            yield dev


def _list_devices(flow):
    try:
        return active_endpoints()[flow][0]
    except OSError:
        # An MMDevice query failure is not proof that a device is gone.
        pa = pyaudio.PyAudio()
        try:
            channels = ("maxOutputChannels", "maxInputChannels")[flow]
            return [dev["name"] for dev in _devices(pa, _wasapi_info(pa)["index"])
                    if dev[channels] > 0 and not dev.get("isLoopbackDevice", False)]
        finally:
            pa.terminate()


def list_output_devices():
    return _list_devices(0)


def list_input_devices():
    return _list_devices(1)


def _output_name(name):
    # PyAudioWPatch appends this suffix to the actual WASAPI endpoint name.
    return name.removesuffix(" [Loopback]")


def _unique_device(matches, name):
    if not matches:
        raise RuntimeError(f"WASAPI device not found: {name}")
    if len(matches) > 1:
        raise RuntimeError(f"Multiple WASAPI devices named {name}")
    return matches[0]


class AudioFrame(tuple):
    """Preserve (pcm, mic_rms) unpacking and track the source across a blocking read."""

    def __new__(cls, pcm, mic_rms, revision):
        frame = super().__new__(cls, (pcm, mic_rms))
        frame.revision = revision
        return frame


class AudioCapture:
    """Only the reader thread owns PortAudio and the active streams."""

    def __init__(
        self,
        device=STARTUP_CONFIG["audio"]["device"],
        sample_rate=STARTUP_CONFIG["audio"]["sample_rate"],
        chunk_duration=STARTUP_CONFIG["audio"]["chunk_duration"],
    ):
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration
        self.audio_queue = queue.Queue(maxsize=100)
        self.source_revision = 0
        self.on_device_error = None
        self._running = False
        self._read_thread = None
        self._lock = threading.Lock()
        self._restart_event = threading.Event()
        self._opened = threading.Event()
        self._failed = False
        self._device_name = device
        self._mic_device_name = None
        self._loopback_disabled = device == "__disabled__"
        self._pa = None
        self._stream = self._mic_stream = None
        self._current_device_name = self._current_mic_name = None
        self._native_channels = 2
        self._native_rate = 44100
        self._mic_native_channels = 1
        self._mic_native_rate = 44100
        self._mic_packets = queue.SimpleQueue()
        self._mic_buf = np.empty(0, dtype=np.float32)
        self._resamplers = {}

    def _find_loopback_device(self):
        info = _wasapi_info(self._pa)
        target = self._device_name
        if target is None:
            index = info["defaultOutputDevice"]
            if index < 0:
                raise RuntimeError("No default WASAPI output")
            target = self._pa.get_device_info_by_index(index)["name"]
        matches = [d for d in _devices(self._pa, info["index"])
                   if d.get("isLoopbackDevice") and _output_name(d["name"]) == target]
        return _unique_device(matches, target)

    def _find_mic_device(self):
        info = _wasapi_info(self._pa)
        if self._mic_device_name == "__default__":
            index = info["defaultInputDevice"]
            if index >= 0:
                dev = self._pa.get_device_info_by_index(index)
                if dev["maxInputChannels"] > 0 and not dev.get("isLoopbackDevice"):
                    return dev
            raise RuntimeError("No default WASAPI input")
        matches = [d for d in _devices(self._pa, info["index"])
                   if d["maxInputChannels"] > 0 and not d.get("isLoopbackDevice")
                   and d["name"] == self._mic_device_name]
        return _unique_device(matches, self._mic_device_name)

    def _open_stream(self):
        dev = self._find_loopback_device()
        self._native_channels = dev["maxInputChannels"]
        self._native_rate = int(dev["defaultSampleRate"])
        self._current_device_name = _output_name(dev["name"])
        log.info("Loopback: %s (%d Hz, %d ch)", dev["name"], self._native_rate, self._native_channels)
        self._stream = self._pa.open(
            format=pyaudio.paFloat32,
            channels=self._native_channels,
            rate=self._native_rate,
            input=True,
            input_device_index=dev["index"],
            frames_per_buffer=round(self._native_rate * self.chunk_duration),
        )

    def _open_mic_stream(self):
        dev = self._find_mic_device()
        self._current_mic_name = dev["name"]
        self._mic_native_channels = dev["maxInputChannels"]
        self._mic_native_rate = int(dev["defaultSampleRate"])
        log.info("Mic: %s (%d Hz, %d ch)", dev["name"], self._mic_native_rate, self._mic_native_channels)
        # A late callback can only write to its own session's queue.
        packets = self._mic_packets

        def on_samples(data, frame_count, time_info, status):
            packets.put(data)
            return None, pyaudio.paContinue

        self._mic_stream = self._pa.open(
            format=pyaudio.paFloat32,
            channels=self._mic_native_channels,
            rate=self._mic_native_rate,
            input=True,
            input_device_index=dev["index"],
            frames_per_buffer=round(self._mic_native_rate * self.chunk_duration),
            stream_callback=on_samples,
        )

    def _close_sources(self):
        for stream in (self._stream, self._mic_stream):
            if stream is None:
                continue
            try:
                stream.stop_stream()
            except Exception as error:
                log.debug("Stop stream: %s", error)
            try:
                stream.close()
            except Exception as error:
                log.debug("Close stream: %s", error)
        self._stream = self._mic_stream = None
        self._current_device_name = self._current_mic_name = None
        self._mic_buf = np.empty(0, dtype=np.float32)
        self._mic_packets = queue.SimpleQueue()
        self._resamplers.clear()
        if self._pa is not None:
            try:
                self._pa.terminate()
            except Exception as error:
                log.warning("PortAudio termination failed: %s", error)
            self._pa = None

    def _request_restart(self):
        """Called under _lock. Wake either a blocked mic read or an idle reader."""
        self.source_revision += 1
        self.discard_pending_audio()
        self._failed = False
        if self._running:
            self._restart_event.set()
            self._mic_packets.put(None)

    def set_devices(self, device_name, mic_name):
        """Apply a complete selection atomically, including a mixed source."""
        with self._lock:
            if (device_name, mic_name) == (self._device_name, self._mic_device_name):
                return
            self._device_name = device_name
            self._mic_device_name = mic_name
            self._loopback_disabled = device_name == "__disabled__"
            self._request_restart()

    def set_mic_device(self, device_name):
        self.set_devices(self._device_name, device_name)

    def set_device(self, device_name):
        self.set_devices(device_name, self._mic_device_name)

    def retry_failed_devices(self):
        """A settings save can explicitly retry the same selection after reconnect."""
        with self._lock:
            if self._failed:
                self._request_restart()

    def discard_pending_audio(self):
        while True:
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                return

    def _device_error(self, key, error, *, opening=False):
        # Pause the whole mix. Continuing with only one selected source can
        # silently change what the user is recording.
        with self._lock:
            if self._restart_event.is_set() or not self._running:
                return
            name = self._device_name if key == "audio_device" else self._mic_device_name
            self._failed = name not in (None, "__default__", "__disabled__")
            notify = self.on_device_error if self._failed else None
            # Changes already invalidated the previous session before opening.
            if not opening:
                self.source_revision += 1
                self.discard_pending_audio()
        log.error("Audio capture paused (%s %r): %s", key, name, error)
        self._close_sources()
        if notify and self._running and not self._restart_event.is_set():
            try:
                notify(key, name, str(error))
            except Exception:
                log.exception("Unable to report audio device failure")

    def _restart_stream(self):
        self._close_sources()
        with self._lock:
            self._restart_event.clear()
            sources = []
            if not self._loopback_disabled:
                sources.append(("audio_device", self._open_stream))
            if self._mic_device_name:
                sources.append(("mic_device", self._open_mic_stream))
            if not sources or not self._running:
                return
            # A missing default output must not hide a named mic failure.
            if self._device_name is None and self._mic_device_name not in (None, "__default__"):
                sources.reverse()
            key = sources[0][0]
            try:
                self._pa = pyaudio.PyAudio()
                for key, open_source in sources:
                    open_source()
                return
            except Exception as exc:
                error = exc
        self._device_error(key, error, opening=True)

    def _check_devices(self):
        # A disconnected loopback stream can return zero packets forever,
        # indistinguishable from silence through PortAudio's read API alone.
        try:
            endpoints = active_endpoints()
        except OSError as error:
            log.debug("Endpoint query failed: %s", error)
            endpoints = (None, None)
        sources = (
            ("audio_device", self._stream, self._current_device_name, self._device_name),
            ("mic_device", self._mic_stream, self._current_mic_name, self._mic_device_name),
        )
        for (key, stream, current, selected), listing in zip(sources, endpoints):
            if stream is None:
                continue
            try:
                if not stream.is_active():
                    raise OSError("WASAPI stream is no longer active")
                if listing is None or current is None:
                    continue
                names, default = listing
                if selected in (None, "__default__") and current != default:
                    with self._lock:
                        if not self._restart_event.is_set():
                            self._request_restart()
                    return
                if current not in names:
                    raise OSError(f"WASAPI device disconnected: {current}")
            except Exception as error:
                self._device_error(key, error)
                return

    def _resample_to_mono(self, data, native_channels, native_rate, microphone=False):
        samples = np.frombuffer(data, dtype=np.float32)
        if native_channels > 1:
            samples = samples.reshape(-1, native_channels).mean(axis=1)
        resampler = self._resamplers.get(microphone)
        if resampler is None or resampler.input_rate != native_rate:
            resampler = self._resamplers[microphone] = StreamingResampler(native_rate, self.sample_rate)
        return resampler.process(samples)

    def _read_loopback(self, now, deadline):
        count = round(self._native_rate * self.chunk_duration)
        available = self._stream.get_read_available()
        if available < 0:
            raise OSError(f"WASAPI loopback read failed: {available}")
        if available < count and now < deadline:
            return None, deadline
        take = min(available, count)
        data = self._stream.read(take, exception_on_overflow=False) if take else b""
        if take < count:
            # Pad in the native domain, so the FIR tail decays during silence.
            data += bytes((count - take) * self._native_channels * 4)
            deadline = max(deadline + self.chunk_duration, now)
        else:
            deadline = now + 2 * self.chunk_duration
        return self._resample_to_mono(data, self._native_channels, self._native_rate), deadline

    def _collect_mic(self, timeout):
        try:
            data = self._mic_packets.get(timeout=timeout)
        except queue.Empty:
            return
        if data:
            audio = self._resample_to_mono(data, self._mic_native_channels, self._mic_native_rate, True)
            self._mic_buf = np.concatenate((self._mic_buf, audio)) if len(self._mic_buf) else audio

    def _publish(self, audio, mic=None):
        rms = float(np.sqrt(np.mean(mic**2))) if mic is not None else None
        with self._lock:
            if self._restart_event.is_set() or not self._running:
                return
            item = AudioFrame(audio, rms, self.source_revision)
            try:
                self.audio_queue.put_nowait(item)
            except queue.Full:
                try:
                    self.audio_queue.get_nowait()
                except queue.Empty:
                    pass
                self.audio_queue.put_nowait(item)

    def _read_loop(self):
        frame = round(self.sample_rate * self.chunk_duration)
        check_at = time.monotonic() + DEVICE_CHECK_INTERVAL
        deadline = time.monotonic() + 2 * self.chunk_duration
        while self._running:
            if self._restart_event.is_set():
                self._restart_stream()
                self._opened.set()
                deadline = time.monotonic() + 2 * self.chunk_duration
                check_at = time.monotonic() + DEVICE_CHECK_INTERVAL
                continue

            if self._stream is None and self._mic_stream is None:
                # A named device stays paused until the user reselects or
                # retries it. Only a missing system default can auto-recover.
                disabled = self._loopback_disabled and not self._mic_device_name
                if not self._restart_event.wait(None if self._failed or disabled else DEVICE_CHECK_INTERVAL):
                    self._restart_event.set()
                continue

            now = time.monotonic()
            if now >= check_at:
                self._check_devices()
                check_at = now + DEVICE_CHECK_INTERVAL
                continue

            if self._loopback_disabled:
                # Block for a packet, a source change, or the next device
                # check. Never pace the microphone with the wall clock.
                try:
                    self._collect_mic(check_at - now)
                    while len(self._mic_buf) >= frame:
                        mic, self._mic_buf = self._mic_buf[:frame], self._mic_buf[frame:]
                        self._publish(mic, mic)
                except Exception as error:
                    self._device_error("mic_device", error)
                continue

            try:
                audio, deadline = self._read_loopback(now, deadline)
            except Exception as error:
                self._device_error("audio_device", error)
                continue
            if audio is None:
                time.sleep(0.005)  # WASAPI loopback alone needs idle-gap polling.
                continue

            mic = None
            count = len(audio)
            if self._mic_stream is not None:
                try:
                    while len(self._mic_buf) < count and not self._mic_packets.empty():
                        self._collect_mic(0)
                except Exception as error:
                    self._device_error("mic_device", error)
                    continue
            if len(self._mic_buf):
                mic, self._mic_buf = self._mic_buf[:count], self._mic_buf[count:]
                if len(mic) < count:
                    mic = np.pad(mic, (0, count - len(mic)))
                audio = audio + mic
            self._publish(audio, mic)

    def _run(self):
        try:
            self._read_loop()
        finally:
            self._opened.set()
            self._close_sources()

    def start(self):
        if not self._running:
            self._running = True
            self._failed = False
            self._opened.clear()
            self._restart_event.set()
            self._read_thread = threading.Thread(target=self._run, name="WASAPI", daemon=True)
            self._read_thread.start()
            self._opened.wait()
        return self._stream is not None or self._mic_stream is not None

    def stop(self):
        self._running = False
        self._restart_event.set()
        self._mic_packets.put(None)
        if self._read_thread:
            self._read_thread.join(timeout=3)
            self._read_thread = None
        log.info("Audio capture stopped")

    def get_audio(self, timeout=1.0):
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None
