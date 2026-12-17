from unittest.mock import Mock

import numpy as np
import pytest

pytest.importorskip("pyaudiowpatch")
import livetranslate.audio.capture as audio_capture

@pytest.fixture
def capture(monkeypatch):
    monkeypatch.setattr(audio_capture.pyaudio, "PyAudio", Mock())
    capture = audio_capture.AudioCapture(chunk_duration=0.032)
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
