"""Local worker integration: mock only native DLL calls, not the PCM pipeline."""
from dataclasses import replace
import queue
import threading
import time
import pytest

import numpy as np

from livetranslate.asr.crispasr import ASRSettings, CrispASREngine
from livetranslate.asr.native import FRAME_SAMPLES as N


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

    def start(probabilities, max_speech=5.0):
        asr_path, vad_path = tmp_path / "speech.gguf", tmp_path / "vad.bin"
        asr_path.touch()
        vad_path.touch()
        cfg = ASRSettings(tmp_path, asr_path, vad_path, "cohere_v2", "ja", .6, .35, 32, max_speech)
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
        generation, text, elapsed, language = results.get(timeout=1)
        assert (generation, text, language) == (7, "認識結果", "ja")
        assert elapsed >= 0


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
