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
from livetranslate.asr.native import FRAME_SAMPLES as N, ASRModel, SileroEuphonVAD, OpenParams, VADContextParams
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.audio import capture as audio_capture
from livetranslate.pipeline.controller import LiveTranslateApp

@pytest.fixture
def capture(monkeypatch):
    monkeypatch.setattr(audio_capture.pyaudio, "PyAudio", Mock())
    capture = audio_capture.AudioCapture()
    assert capture.chunk_duration == 0.020
    assert capture.sample_rate == 16000
    capture._native_rate = 48000
    capture._stream = Mock()
    capture._stream.get_read_available.return_value = 960
    capture._stream.read.return_value = np.ones((960, 2), dtype=np.float32).tobytes()
    capture._running = True
    return capture


def test_source_change_discards_queued_and_in_flight_audio(capture):
    capture.audio_queue.put((np.ones(N), None))

    def resample(*args):
        capture.set_device("Headphones")
        capture._running = False
        return np.ones(N)

    capture._resample_to_mono = resample
    capture._read_loop()

    assert capture.audio_queue.empty()
    assert capture._restart_event.is_set()
    assert capture.source_revision == 1



def test_idle_loopback_keeps_periodic_vad_clock_running(capture):
    """Real playback gaps must not compress several minutes into one VAD round."""
    from types import SimpleNamespace

    chunk = 0.020
    resume_at = 17.0  # 15 s after a 2000 ms speech burst.
    now = 0.0
    first_frames = 100
    # The loopback provides no packets (not even zeros) during the gap.
    ready_times = [(i + 1) * chunk for i in range(first_frames)]
    ready_times += [resume_at + (i + 1) * chunk for i in range(400)]
    cursor = 0

    def available():
        return 960 if cursor < len(ready_times) and now >= ready_times[cursor] else 0

    def read(count, **kwargs):
        nonlocal cursor
        assert count == 960 and available()
        cursor += 1
        return np.ones((count, 2), dtype=np.float32).tobytes()

    def sleep(seconds):
        nonlocal now
        now += seconds
        if now > resume_at + 8.2:
            capture._running = False

    capture._device_name = "Test loopback"
    capture._stream.get_read_available.side_effect = available
    capture._stream.read.side_effect = read
    detector = VADEndpointDetector(.6, .35, 1000, 8, periodic_asr=True)
    requests = []
    actual_frames = 0
    pending = np.empty(0, dtype=np.float32)

    def consume(item):
        nonlocal actual_frames, pending
        pcm, mic_rms = item
        assert len(pcm) == N and mic_rms is None  # Capture and VAD both use 20 ms frames.
        # A 2.5 ms filter tail in the next packet is not a voiced 20 ms frame.
        actual_frames += np.mean(np.abs(pcm)) > .5
        pending = np.concatenate((pending, pcm))
        while len(pending) >= N:
            vad_frame, pending = pending[:N], pending[N:]
            voiced = np.mean(np.abs(vad_frame)) > .5
            if request := detector.process(vad_frame, .8 if voiced else .1):
                requests.append((now, request))

    capture.audio_queue = Mock()
    capture.audio_queue.put_nowait.side_effect = consume
    with patch.object(audio_capture, "time", SimpleNamespace(monotonic=lambda: now, sleep=sleep)):
        capture._read_loop()

    assert actual_frames == 500  # No real packet lost or replayed.
    assert requests[0][1].reason == "periodic"
    assert requests[0][1].end == 2000 * 16
    first_end, first_request = requests[1]
    assert first_request.reason == "silence"
    assert 1.0 <= first_end - 2.0 < 1.15
    assert first_request.end == 3020 * 16
    second_round = requests[2][1].speech
    assert second_round is not first_request.speech
    assert second_round.origin / 16000 > 16.9
    max_end, max_request = requests[-1]
    assert max_request.reason == "max speech" and max_request.end == 8000 * 16
    assert 7.9 <= max_end - resume_at < 8.15


def test_idle_loopback_preserves_partial_packet_and_mixes_microphone(capture):
    from types import SimpleNamespace

    now = 0.0
    capture._device_name = "Test loopback"
    capture._stream.get_read_available.return_value = 480  # Half a 20 ms frame at 48 kHz
    capture._stream.read.return_value = np.ones((480, 2), dtype=np.float32).tobytes()
    capture._mic_buf = np.full(N, .25, dtype=np.float32)

    def sleep(seconds):
        nonlocal now
        now += seconds
        if now > .1:
            capture._running = False

    def consume(item):
        capture._running = False
        pcm, rms = item
        # The 240-tap FIR at 48 kHz delays a half-frame pulse by 40 output samples.
        np.testing.assert_array_equal(np.flatnonzero(pcm > .75), np.arange(40, 40 + N // 2))
        np.testing.assert_allclose(pcm[80:N // 2], 1.25, atol=1e-6)
        np.testing.assert_allclose(pcm[-80:], .25, atol=1e-6)
        assert np.sum(pcm - .25) == pytest.approx(N // 2, abs=.001)
        assert rms == .25

    capture.audio_queue = Mock()
    capture.audio_queue.put_nowait.side_effect = consume
    with patch.object(audio_capture, "time", SimpleNamespace(monotonic=lambda: now, sleep=sleep)):
        capture._read_loop()
    capture.audio_queue.put_nowait.assert_called_once()
    capture._stream.read.assert_called_once_with(480, exception_on_overflow=False)
    assert .040 <= now < .050


def frame(i):
    return np.full(N, i, dtype=np.float32)


class FakeVAD:
    def __init__(self, probabilities):
        self.probabilities = iter(probabilities)
        self.closed = False
        self.frames = []
        self.worker_ids = set()
    def reset_stream(self):
        pass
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
    def open_vad(self, path, euphon_path):
        self.vad_path = path
        self.euphon_path = euphon_path
        return self.vad


@pytest.fixture
def worker(tmp_path, monkeypatch):
    active = []

    def start(probabilities, max_speech=5.0, min_speech_ms=0, *, periodic_asr=False,
              asr=None, periodic_interval_ms=2000):
        asr_path, vad_path = tmp_path / "speech.gguf", tmp_path / "vad.bin"
        asr_path.touch()
        vad_path.touch()
        euphon_path = tmp_path / "euphon.gguf"
        euphon_path.touch()
        cfg = ASRSettings(tmp_path, asr_path, vad_path, "cohere_v2", "ja", .6, .35, 20,
                          max_speech, min_speech_ms, periodic_asr, periodic_interval_ms,
                          euphon_path=euphon_path)
        lib = FakeLibrary(probabilities)
        if asr is not None:
            lib.asr = asr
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
        assert vad_ms == 60


def test_max_speech_queues_while_previous_asr_is_running(worker):
    engine, lib, results, _, cfg = worker([.8] * 9 + [.1, .1], .080)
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
        assert results.get(timeout=1)[4] == len(indices) * 20


def test_periodic_asr_keeps_pcm_prefix_when_native_text_drops_it(worker, caplog):
    from unittest.mock import call

    lib = Mock()
    lib.asr_open.return_value = 1
    lib.asr_rate.return_value = 16000
    lib.asr_word_timestamps.return_value = 0
    lib.asr_count.return_value = 2
    output = {
        1: (("配信にも映ってない...", "配信にも", "映ってない..."), ("",)),
        2: (("配信にも映ってない。", "配信にも", "映ってない。"), ("",)),
        # The DLL can skip the first sentence despite receiving the same prefix.
        3: (("えっ何でそれ?", "えっ", "何で", "それ?"), ("",)),
        4: (("配信にも映ってない。えっ何でそれ", "配信にも", "映ってない。", "えっ何で", "それ"), ("",)),
        5: (("えっ何でそれ分かる?", "えっ", "何で", "分かる?"), ("",)),
        6: (("えっ何でそれ分かる?最後の文章です。",), ("",)),
        7: (("短い発話です。",), ("",)),
    }
    lib.asr_text.side_effect = lambda result, segment: output[result][segment][0].encode()
    lib.asr_n_words.side_effect = lambda result, segment: len(output[result][segment]) - 1
    lib.asr_word_text.side_effect = lambda result, segment, word: output[result][segment][word + 1].encode()
    lib.asr_word_t1.return_value = 216

    audio = []
    started, release = threading.Event(), threading.Event()

    def transcribe(_, pcm, count, language):
        audio.append(np.ctypeslib.as_array(pcm, shape=(count,)).copy())
        if len(audio) == 1:
            started.set()
            assert release.wait(5)
        return len(audio)

    lib.asr_transcribe_lang.side_effect = transcribe
    model = ASRModel(lib, "cohere.gguf", "cohere_v2", "ja")
    model.release = release
    caplog.set_level("INFO", logger="LiveTranslate.ASR.CrispASR")
    probabilities = [.8] * 353 + [.1, .1]
    engine, _, results, _, _ = worker(probabilities, max_speech=7.0, periodic_asr=True,
                                     asr=model, periodic_interval_ms=1000)
    pcm = np.arange(len(probabilities) * N, dtype=np.float32)
    try:
        engine.feed_audio(pcm[:100*N])
        assert started.wait(3)
        # Non-frame-aligned capture chunks still preserve the request ends.
        for start in range(100*N, len(pcm), 733):
            engine.feed_audio(pcm[start:start+733])
        wait_until(lambda: engine._session.segments.qsize() == 6)
        assert results.empty()
    finally:
        release.set()
    engine.finish()

    cut = 216 * 160
    expected_ranges = [
        (0, 100*N), (0, 150*N), (0, 200*N), (0, 250*N),
        (cut, 300*N), (cut, 350*N), (350*N, 355*N),
    ]
    for actual, (start, end) in zip(audio, expected_ranges, strict=True):
        np.testing.assert_array_equal(actual, pcm[start:end])
    assert [(result[1], result[5]) for result in list(results.queue)] == [
        ("配信にも映ってない...", ""),
        ("配信にも映ってない。", ""),
        ("えっ何でそれ?", ""),
        ("配信にも映ってない。えっ何でそれ", "配信にも映ってない。"),
        ("えっ何でそれ分かる?", ""),
        ("えっ何でそれ分かる?最後の文章です。", "えっ何でそれ分かる?最後の文章です。"),
        ("短い発話です。", "短い発話です。"),
    ]
    assert lib.asr_word_t1.call_args_list == [call(4, 0, 1)]
    assert lib.asr_result_free.call_args_list == [call(i) for i in range(1, 8)]
    assert lib.asr_word_timestamps.call_args_list == [call(1, 0), call(1, 1), call(1, 0)]

    reports = [record for record in caplog.records if getattr(record, "show_on_main_console", False)]
    assert all(record.vad_triggered_wall_time <= record.asr_completed_wall_time for record in reports)
    records = [record.getMessage() for record in reports]
    assert len(records) == 7
    assert "periodic: 0–4000 ms" in records[2] and "PCM 64000 samples" in records[2]
    assert "1 punctuation marks incl. virtual end): keep start at 0 ms" in records[2]
    assert "periodic: 0–5000 ms" in records[3]
    assert "配信にも映ってない。えっ何でそれ" in records[3] and "next start 2160 ms" in records[3]
    assert "periodic: 2160–6000 ms" in records[4]
    assert "endpoint (max speech): 2160–7000 ms" in records[5]
    assert "endpoint (silence): 0–100 ms" in records[6] and "round start 7000 ms" in records[6]


def test_periodic_max_speech_ends_round_and_restarts_schedule():
    detector = VADEndpointDetector(.6, .35, 1000, 8, periodic_asr=True)
    requests = [
        result for i in range(514)
        if (result := detector.process(frame(i), .8)) is not None
    ]
    assert [(request.end // 16, request.final) for request in requests] == [
        (2000, False), (4000, False), (6000, False), (8000, True), (2000, False),
    ]
    assert requests[0].speech is requests[-2].speech
    assert requests[-1].speech is not requests[-2].speech
    assert requests[-1].speech.frames[0][0] == 400


def test_periodic_punctuation_cuts_reset_only_max_speech_clock():
    from livetranslate.asr.crispasr import _CaptureSession

    detector = VADEndpointDetector(.6, .35, 1000, 8, periodic_asr=True,
                                   periodic_interval_ms=1000)
    session = _CaptureSession(Mock(), 7)
    model = Mock()
    pcm = np.arange(650 * N, dtype=np.float32)
    requests = []
    starts = []
    cuts = {3000: 2160 * 16, 5000: 4320 * 16}

    def transcribe(audio, *, find_sentence_cut=False):
        end = requests[-1].end
        start = starts[-1]
        np.testing.assert_array_equal(audio, pcm[start:end])
        if not find_sentence_cut:
            return "最後です。"
        if end // 16 in cuts:
            return "前の文。次の文。", ("前の文。", cuts[end // 16] - start)
        return "まだ続く。", None

    model.transcribe.side_effect = transcribe
    for i in range(650):
        request = detector.process(pcm[i*N:(i+1)*N], .8)
        if request is None:
            continue
        requests.append(request)
        starts.append(request.speech.next_start)
        session._run_periodic_asr(model, request, "ja")
        if request.final:
            break

    # The original 8 s boundary is ignored. The latest cut (4.32 s)
    # extends it to 12.32 s, without shifting the periodic schedule.
    assert [(r.end // 16, r.reason) for r in requests] == [
        (ms, "periodic") for ms in range(2000, 12320, 1000)
    ] + [(12320, "max speech")]
    assert starts[:5] == [0, 0, 2160 * 16, 2160 * 16, 4320 * 16]
    assert starts[-1] == 4320 * 16
    assert requests[-1].speech.origin == 0
    assert not detector.in_speech
    # Whole committed frames are released, but the partial cut frame remains.
    speech = requests[-1].speech
    assert speech.discarded_frames == (4320 * 16) // N
    assert len(speech.frames) == requests[-1].end // N - speech.discarded_frames


def test_periodic_silence_reuses_the_previous_asr_start_after_two_splits():
    from livetranslate.asr.crispasr import _CaptureSession

    detector = VADEndpointDetector(.6, .35, 40, 8, periodic_asr=True,
                                   periodic_interval_ms=1000)
    engine = Mock()
    session = _CaptureSession(engine, 7)
    model = Mock()
    pcm = np.arange(163 * N, dtype=np.float32)
    first_cut, second_cut = 1350 * 16, 2600 * 16
    full_result = "新しい二文目です。最後まで話しました。"
    model.transcribe.side_effect = [
        ("一文目です。続きです？", ("一文目です。", first_cut)),
        ("二文目です。続きです？", ("二文目です。", second_cut - first_cut)),
        full_result,
    ]
    requests = []
    for i in range(163):
        request = detector.process(pcm[i*N:(i+1)*N], .8 if i < 160 else .1)
        if request is not None:
            requests.append(request)
            session._run_periodic_asr(model, request, "ja")

    assert [(request.reason, request.end) for request in requests] == [
        ("periodic", 100*N), ("periodic", 150*N), ("silence", 163*N),
    ]
    for call, (start, end) in zip(model.transcribe.call_args_list,
                                 [(0, 100*N), (first_cut, 150*N), (first_cut, 163*N)], strict=True):
        np.testing.assert_array_equal(call.args[0], pcm[start:end])
    assert [call.args[5:] for call in engine.on_result.call_args_list] == [
        ("一文目です。", True), ("二文目です。", True), (full_result, False),
    ]
    assert [call.args for call in engine.on_trigger.call_args_list] == [
        (7, "periodic"), (7, "periodic"), (7, "silence"),
    ]
    assert requests[-1].speech.next_start == second_cut
    assert requests[-1].speech.discarded_frames == first_cut // N


def test_periodic_custom_interval_on_frame_grid_and_live_update():
    detector = VADEndpointDetector(.6, .35, 1000, 8, periodic_asr=True, periodic_interval_ms=1000)
    with pytest.raises(ValueError):
        detector.update_parameters(.6, .35, 1000, 8, 320, 1024)
    times = []
    for i in range(352):
        if i == 208:
            detector.update_parameters(.6, .35, 1000, 8, 320, 2000)
        elif i == 288:
            detector.update_parameters(.6, .35, 1000, 8, 320, 1000)
        request = detector.process(frame(i), .8)
        if request is not None:
            times.append(request.end // 16)
    assert times == [2000, 3000, 4000, 5780, 6780]


def test_live_settings_preserve_workers_buffer_and_language(worker):
    engine, lib, results, status, cfg = worker([.8] * 7 + [.5, .5, .1, .1], .080)
    session = engine._session
    engine.feed_audio(np.concatenate([frame(i) for i in range(4)]))
    assert lib.asr.started.wait(3)
    live = replace(cfg, max_speech=.160, threshold=.7,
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
    probs = [.05, .2, .6, .9, .1, .2, .4, .2, .1, .1]
    output = [detector.process(frame(i), p) for i, p in enumerate(probs)]
    assert all(x is None for x in output[:-1])
    np.testing.assert_array_equal(output[-1], np.repeat([1, 2, 3, 4], N))
    assert not detector.in_speech

    # Confirmation uses the first low frame as the endpoint, then waits 500 ms.
    detector = VADEndpointDetector(.6, .35, 500, min_speech_ms=0)
    detector.process(frame(0), .8)
    for i in range(1, 26):
        assert detector.process(frame(i), .1) is None
    np.testing.assert_array_equal(detector.process(frame(26), .1), np.repeat([0, 1], N))


def test_vad_cut_during_pending_silence_never_replays_or_emits_empty_audio():
    detector = VADEndpointDetector(.6, .35, 60, max_speech=.080, min_speech_ms=0)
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
    detector = VADEndpointDetector(.6, .35, 40, max_speech=.080, min_speech_ms=0)
    for i, p in enumerate([.8, .1, .1]):
        assert detector.process(frame(i), p) is None
    np.testing.assert_array_equal(detector.process(frame(3), .1), np.repeat([0, 1], N))
    assert not detector.in_speech


def test_min_speech_discards_short_confirmed_segment_and_keeps_next(worker):
    # First endpoint length: 3 frames (60 ms); second: 13 frames (260 ms).
    # Both are confirmed with one additional low-probability frame.
    probs = [.1, .8, .1, .1, .1] + [.8] * 11 + [.1, .1]
    engine, lib, results, _, _ = worker(probs, min_speech_ms=250)
    lib.asr.release.set()
    engine.feed_audio(np.concatenate([frame(i) for i in range(len(probs))]))
    engine.finish()
    assert len(lib.asr.audio) == results.qsize() == 1
    np.testing.assert_array_equal(lib.asr.audio[0], np.repeat(range(4, 17), N))


@pytest.mark.parametrize("min_ms,accepted", [(160, True), (161, False)])
def test_min_speech_uses_endpoint_not_confirmation_time(min_ms, accepted):
    detector = VADEndpointDetector(.6, .35, 250, min_speech_ms=min_ms)
    probs = [.8] * 7 + [.1] * 14  # 160 ms endpoint, then 260 ms confirmation.
    output = [detector.process(frame(i), p) for i, p in enumerate(probs)]
    assert all(value is None for value in output[:-1])
    assert not detector.in_speech and detector.last_end_sample == 8 * N
    assert detector.frames == [] and detector.pending_end_sample is None
    if accepted:
        np.testing.assert_array_equal(output[-1], np.repeat(range(8), N))
    else:
        assert output[-1] is None


def test_min_speech_hot_update_during_pending_silence_and_forced_cuts():
    detector = VADEndpointDetector(.6, .35, 40, min_speech_ms=250)
    for i, p in enumerate([.8, .1, .1]):
        assert detector.process(frame(i), p) is None
    detector.update_parameters(.6, .35, 40, 5.0, 40)
    np.testing.assert_array_equal(detector.process(frame(3), .1), np.repeat(range(2), N))

    detector = VADEndpointDetector(.6, .35, 40, max_speech=.080)
    for i in range(4):
        assert detector.process(frame(i), .8) is None
    assert detector.in_speech and detector.start_sample == detector.last_end_sample == 4 * N
    detector.update_parameters(.6, .35, 40, .080, 80)
    for i in range(4, 7):
        assert detector.process(frame(i), .8) is None
    np.testing.assert_array_equal(detector.process(frame(7), .8), np.repeat(range(4, 8), N))


def test_haas_asr_settings_force_japanese():
    language = "en"
    assert ASRSettings.from_settings({"asr_model": "haas-ja-v1.5"}, language).language == "ja"
    for model in ("cohere-transcribe-2", "cohere-transcribe-2-nano"):
        assert ASRSettings.from_settings({"asr_model": model}, language).language == (language or "auto")


def test_native_streaming_vad_keeps_context_and_frees_it():
    lib = Mock()
    lib.vad_defaults.return_value = VADContextParams(4, True, 0)
    lib.vad_init.return_value = 99
    lib.vad_reset.return_value = lib.vad_continue.return_value = True
    lib.vad_count.return_value = 1
    lib.vad_probs.return_value = (C.c_float * 1)(.75)
    vad = SileroEuphonVAD(lib, "vad.bin", "euphon.gguf")
    assert lib.vad_init.call_args.args[0] == b"vad.bin+euphon.gguf"
    lib.vad_enable_context.assert_not_called()
    params = lib.vad_init.call_args.args[1]
    assert not params.use_gpu and params.n_threads == 1
    assert vad.probability(frame(0)) == vad.probability(frame(1)) == .75
    lib.vad_reset.assert_called_once()
    lib.vad_continue.assert_called_once()
    assert lib.vad_reset.call_args.args[-1] == lib.vad_continue.call_args.args[-1] == 320
    vad.reset_stream()
    assert vad.probability(frame(2)) == .75
    assert lib.vad_reset.call_count == 2
    lib.vad_continue.assert_called_once()
    lib.vad_init.assert_called_once()
    with pytest.raises(ValueError, match="320 samples"):
        vad.probability(np.zeros(512, dtype=np.float32))
    vad.close()
    lib.vad_free.assert_called_once_with(99)


@pytest.mark.parametrize("model,expected_backend,language,gpu_device", [
    ("cohere-transcribe-2", "cohere_v2", "auto", 0),
    ("haas-ja-v1.5", "haas", "ja", 123),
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
    model_path, backend, ptr = lib.asr_open.call_args.args
    params = C.cast(ptr, C.POINTER(OpenParams)).contents
    assert model_path.endswith(f"{model}-q8_0.gguf".encode())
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
    legacy = {"periodic_asr": False}
    engine = app._asr = CrispASREngine(ASRSettings.from_settings(legacy, "ja"), Mock(), Mock())
    app._asr_config_key = (legacy, "ja")
    app._asr_generation = 7
    app._audio = Mock(source_revision=1)
    app._crispasr_audio_revision = 1
    app._overlay = None
    app._accept_asr_results = True
    app._start_crispasr_session = Mock()
    app._asr_queue = queue.Queue()
    app._process_segment_text = Mock()
    app._on_crispasr_result(7, "old", 12, "ja", 320)
    app._configure_crispasr({"asr_language": "en", CRISPASR_SETTINGS: {
        "periodic_asr": False,
        "max_speech": 2.5, "vad_threshold": .7, "neg_threshold": .2,
        "vad_min_silence_duration_ms": 100, "vad_min_speech_duration_ms": 320,
    }})
    assert app._asr is engine and app._asr_generation == 7
    assert engine.settings.vad_parameters == (.7, .2, 100, 2.5, 320, 2000)
    app._start_crispasr_session.assert_not_called()
    app._on_crispasr_result(7, "new", 13, "en", 640)
    app._asr_queue.put(None)
    app._asr_loop()
    assert [c.args for c in app._process_segment_text.call_args_list] == [
        ("old", "ja", 12, 320, None, None), ("new", "en", 13, 640, None, None)]
    app._audio.source_revision = 2
    app._configure_crispasr({CRISPASR_SETTINGS: {"periodic_asr": False, "max_speech": 2.5}})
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
    app._overlay = None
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




@pytest.mark.parametrize("text,expected", [
    ("", 0), ("  ", 0), ("まだ続く", 1), ("まだ続く。", 1),
    ("まだ続く......", 1), ("まだ続く！？  ?", 1),
    ("一文目。次の文", 2), ("一文目。次の文。", 2),
    ("一文目。二文目？三文目", 3), ("First... Next", 2),
    ("First! Next!?  ", 2), ("First, next", 1), ("第一句……第二句", 1),
    ("「まだ続く。」", 1), ("「一文目。次の文。」", 2),
])
def test_periodic_virtual_sentence_end_counts(text, expected):
    from livetranslate.asr.native import sentence_end_count
    assert sentence_end_count(text) == expected


@pytest.mark.parametrize("segments,expected", [
    ((("一文目。次の文", ("一文目。", "次の文")),), ("一文目。", 0, 0)),
    ((("一文目。次の文。", ("一文目。", "次の文。")),), ("一文目。", 0, 0)),
    ((("一文目。二文目？三文目", ("一文目。", "二文目？", "三文目")),), ("一文目。二文目？", 0, 1)),
    ((("First... Next", ("First...", "Next")),), ("First...", 0, 0)),
    ((("First! Next!? ", ("First!", "Next", "!?",)),), ("First!", 0, 0)),
    ((("First! Next!? ", ("First!", "Next!?",)),), ("First!", 0, 0)),
    ((("第一句。", ("第一句。",)), ("第二句", ("第二句",))), ("第一句。", 0, 0)),
    ((("第一句。", ("第一句。",)), ("第二句！？", ("第二句", "！？")), ("?", ("?",))), ("第一句。", 0, 0)),
    ((("一文目。", ("一文目。",)),), None),
    ((("「一文目。」", ("「一文目。」",)),), None),
    ((("「一文目。次の文。」", ("「一文目。", "次の文。」")),), ("「一文目。", 0, 0)),
    ((("一文目！？", ("一文目", "！", "？")),), None),
    ((("一文目", ("一文目",)),), None),
    # No independent t1 for the internal mark when the native word contains the following speech.
    ((("一文目。次の文", ("一文目。次の文",)),), None),
    ((("一文目。次の文。", ("一文目。次の文。",)),), None),
    # Mismatching segment/word punctuation still fails closed.
    ((("First. Next?", ("First!", "Next?")),), None),
])
def test_periodic_virtual_sentence_end_selects_latest_internal_timestamp(segments, expected):
    lib = Mock()
    lib.asr_open.return_value = 1
    lib.asr_rate.return_value = 16000
    lib.asr_word_timestamps.return_value = 0
    lib.asr_transcribe_lang.return_value = 2
    lib.asr_count.return_value = len(segments)
    lib.asr_text.side_effect = lambda _result, segment: segments[segment][0].encode()
    lib.asr_n_words.side_effect = lambda _result, segment: len(segments[segment][1])
    lib.asr_word_text.side_effect = lambda _result, segment, word: segments[segment][1][word].encode()
    lib.asr_word_t1.side_effect = lambda _result, segment, word: 50 + 10 * segment + 5 * word
    model = ASRModel(lib, "test.gguf", "cohere_v2", "ja")
    try:
        # This exercises native transcript/word matching, not only the regex.
        raw, cut = model.transcribe(np.ones(32000, dtype=np.float32), find_sentence_cut=True)
        assert raw == " ".join(text.strip() for text, _ in segments)
        if expected is None:
            assert cut is None
            lib.asr_word_t1.assert_not_called()
        else:
            prefix, seg, word = expected
            assert cut == (prefix, (50 + 10 * seg + 5 * word) * 160)
            lib.asr_word_t1.assert_called_once_with(2, seg, word)
            # Out-of-range timestamps must not advance the PCM start.
            lib.asr_word_t1.side_effect = None
            lib.asr_word_t1.return_value = 200
            assert model.transcribe(np.ones(32000, dtype=np.float32), find_sentence_cut=True)[1] is None
    finally:
        model.close()
