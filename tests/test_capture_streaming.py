"""Capture timing, filter continuity and hotplug with simulated WASAPI endpoints."""

from queue import Empty, Queue
from types import SimpleNamespace
from unittest.mock import Mock
import time

import numpy as np
import pytest

from livetranslate.audio import capture
from livetranslate.audio.resample import StreamingResampler


@pytest.mark.parametrize("rate", [44100, 48000])
def test_downsampling_is_continuous_and_rejects_aliases(rate):
    t = np.arange(rate) / rate
    pcm = np.sin(2 * np.pi * 1000 * t).astype(np.float32)
    reference = StreamingResampler(rate, 16000).process(pcm)
    # Include packets shorter than a single output sample's time step.
    stream = StreamingResampler(rate, 16000)
    pieces = np.split(pcm, [1, 2, 3, *range(9, rate, 317)])
    actual = np.concatenate([stream.process(piece) for piece in pieces])
    assert len(actual) == 16000 and actual.dtype == np.float32
    np.testing.assert_array_equal(actual, reference)
    assert np.std(actual[160:]) == pytest.approx(2 ** -.5, abs=.0001)
    # A 12 kHz tone would fold down to 4 kHz with simple subsampling.
    high = np.sin(2 * np.pi * 12000 * t)
    filtered = stream.process(high)
    assert np.std(filtered[160:]) < 1e-5


def test_device_selectors_share_one_snapshot_without_a_microphone(monkeypatch):
    from livetranslate.desktop.runtime import devices

    endpoints = Mock(return_value=((["Headset"], "Headset"), ([], None)))
    monkeypatch.setattr(capture, "active_endpoints", endpoints)
    assert devices() == {"outputs": ["Headset"], "inputs": []}
    endpoints.assert_called_once_with()


def test_device_selectors_share_one_wasapi_fallback(monkeypatch):
    from livetranslate.desktop.runtime import devices

    endpoints = Mock(side_effect=OSError("MMDevice unavailable"))
    monkeypatch.setattr(capture, "active_endpoints", endpoints)
    pa = Mock()
    factory = Mock(return_value=pa)
    monkeypatch.setattr(capture.pyaudio, "PyAudio", factory)
    pa.get_host_api_count.return_value = 1
    pa.get_host_api_info_by_index.return_value = dict(index=1, name="WASAPI")
    inventory = [
        dict(hostApi=0, name="Other", maxInputChannels=1),
        dict(hostApi=1, name="Speaker", maxOutputChannels=2),
        dict(hostApi=1, name="Speaker [Loopback]", maxInputChannels=2, isLoopbackDevice=True),
        dict(hostApi=1, name="Mic", maxInputChannels=1),
    ]
    pa.get_device_count.return_value = len(inventory)
    pa.get_device_info_by_index.side_effect = inventory.__getitem__
    assert devices() == {"outputs": ["Speaker"], "inputs": ["Mic"]}
    endpoints.assert_called_once_with()
    factory.assert_called_once_with()
    assert pa.get_device_info_by_index.call_count == len(inventory)
    pa.terminate.assert_called_once_with()


@pytest.fixture
def hardware(monkeypatch):
    pa = Mock()
    outputs = ["Speakers Pro"]
    inputs = ["Mic", "Other mic"]
    opened, failures = Queue(), Queue()

    def devices():
        names = outputs + inputs + [name + " [Loopback]" for name in outputs]
        return [dict(name=name, index=i, hostApi=1, defaultSampleRate=16000,
                     maxInputChannels=int(i >= len(outputs)), maxOutputChannels=int(i < len(outputs)),
                     isLoopbackDevice=i >= len(outputs) + len(inputs)) for i, name in enumerate(names)]

    def open_stream(input_device_index, stream_callback=None, **kwargs):
        stream = Mock()
        stream.is_active.return_value = True
        stream.get_read_available.return_value = 0
        opened.put((devices()[input_device_index]["name"], stream, stream_callback))
        return stream

    pa.get_host_api_count.return_value = 1
    pa.get_host_api_info_by_index.return_value = dict(index=1, name="WASAPI", defaultOutputDevice=0,
                                                      defaultInputDevice=1)
    pa.get_device_count.side_effect = lambda: len(devices())
    pa.get_device_info_by_index.side_effect = lambda i: devices()[i]
    pa.open.side_effect = open_stream
    monkeypatch.setattr(capture.pyaudio, "PyAudio", lambda: pa)
    monkeypatch.setattr(capture, "active_endpoints",
                        lambda: ((list(outputs), outputs[0]), (list(inputs), inputs[0])))
    monkeypatch.setattr(capture, "DEVICE_CHECK_INTERVAL", .025)
    audio = capture.AudioCapture()
    audio.on_device_error = lambda *args: failures.put(args)
    try:
        yield audio, opened, failures, outputs, inputs
    finally:
        reader = audio._read_thread
        audio.stop()
        assert not reader or not reader.is_alive()


def test_mic_only_drains_full_frames_and_isolates_old_callbacks(hardware, monkeypatch):
    audio, opened, failures, _, _ = hardware
    clock = SimpleNamespace(monotonic=time.monotonic, sleep=Mock(side_effect=AssertionError("paced by sleep")))
    monkeypatch.setattr(capture, "time", clock)
    audio.set_devices("__disabled__", "Mic")
    assert audio.start()
    _, _, callback = opened.get(timeout=1)
    samples = np.arange(981, dtype=np.float32) / 1000
    callback(samples[:319].tobytes(), 319, {}, 0)
    assert audio.get_audio(.02) is None
    callback(samples[319:].tobytes(), 662, {}, 0)
    for i in range(3):
        item = audio.get_audio(1)
        frame, rms = item.pcm, item.mic_rms
        assert item.revision == audio.source_revision
        np.testing.assert_array_equal(frame, samples[i*320:(i+1)*320])
        assert rms == pytest.approx(np.sqrt(np.mean(frame**2)))
    assert audio.get_audio(.02) is None
    audio.set_devices("__disabled__", "Other mic")
    name, _, replacement = opened.get(timeout=1)
    assert name == "Other mic"
    callback(samples.tobytes(), len(samples), {}, 0)
    replacement(samples[:320].tobytes(), 320, {}, 0)
    new = audio.get_audio(1)
    assert new.revision == item.revision + 1
    np.testing.assert_array_equal(new.pcm, samples[:320])
    clock.sleep.assert_not_called()
    assert failures.empty()


def test_named_output_never_falls_back_and_can_be_retried(hardware):
    audio, opened, failures, outputs, _ = hardware
    audio.set_devices("Speakers", None)
    assert not audio.start()
    assert failures.get(timeout=1)[:2] == ("audio_device", "Speakers")
    assert opened.empty()  # "Speakers Pro" is a different endpoint.
    outputs.append("Speakers")
    assert "Speakers" in capture.list_devices()["outputs"]
    with pytest.raises(Empty):
        opened.get(timeout=.08)  # No automatic substitution or repeated warnings.
    assert failures.empty()
    audio.retry_failed_devices()
    name, stream, _ = opened.get(timeout=1)
    assert name == "Speakers [Loopback]"
    stream.get_read_available.side_effect = OSError("driver removed")
    assert failures.get(timeout=1) == ("audio_device", "Speakers", "driver removed")
    stream.close.assert_called_once()
    assert opened.empty()


@pytest.mark.parametrize("lost", ["audio_device", "mic_device"])
def test_idle_stream_hotplug_pauses_entire_mix(hardware, lost):
    audio, opened, failures, outputs, inputs = hardware
    audio.set_devices("Speakers Pro", "Mic")
    assert audio.start()
    _, loopback, _ = opened.get(timeout=1)
    _, mic, _ = opened.get(timeout=1)
    target = "Speakers Pro" if lost == "audio_device" else "Mic"
    if lost == "audio_device":
        outputs[:] = ["TV"]
    else:
        inputs.remove(target)
    assert failures.get(timeout=1)[:2] == (lost, target)
    loopback.close.assert_called_once()
    mic.close.assert_called_once()
    assert audio.get_audio(.05) is None
    assert failures.empty() and opened.empty()
    # User chooses a different, available device and explicitly disables loopback.
    audio.set_devices("__disabled__", "Other mic")
    name, _, new_callback = opened.get(timeout=1)
    assert name == "Other mic"
    new_callback(np.ones(320, np.float32).tobytes(), 320, {}, 0)
    assert audio.get_audio(1).mic_rms == 1.0


def test_system_default_may_follow_an_endpoint_change(hardware):
    audio, opened, failures, outputs, _ = hardware
    assert audio.start()
    name, first, _ = opened.get(timeout=1)
    assert name == "Speakers Pro [Loopback]"
    revision = audio.source_revision
    outputs.insert(0, "TV")
    name, _, _ = opened.get(timeout=1)
    assert name == "TV [Loopback]" and audio.source_revision == revision + 1
    first.close.assert_called_once()
    assert failures.empty()


def test_resampler_state_is_per_source_and_cleared_on_close():
    audio = capture.AudioCapture()
    pulse = np.ones(960, np.float32).tobytes()
    silence = np.zeros(960, np.float32).tobytes()
    audio._resample_to_mono(pulse, 1, 48000)
    mic = audio._resample_to_mono(silence, 1, 48000, microphone=True)
    assert not np.any(mic)
    assert np.any(audio._resample_to_mono(silence, 1, 48000))  # FIR tail
    audio._resample_to_mono(pulse, 1, 48000)
    audio._close_sources()
    assert not np.any(audio._resample_to_mono(silence, 1, 48000))
