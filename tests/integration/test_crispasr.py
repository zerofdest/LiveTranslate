"""Local worker integration: mock only native DLL calls, not the PCM pipeline."""
from dataclasses import replace
import queue
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from livetranslate.asr.crispasr import ASRSettings, CrispASREngine, VADEndpointDetector
from livetranslate.asr.native import FRAME_SAMPLES as N


def frame(i):
    return np.full(N, i, dtype=np.float32)


class DetectorTest(unittest.TestCase):
    def test_one_frame_pre_roll_and_first_low_frame_end(self):
        detector = VADEndpointDetector(.6, .35, 100)
        probs = [.05, .2, .6, .9, .1, .2, .4, .2, .1]
        output = [detector.process(frame(i), p) for i, p in enumerate(probs)]
        self.assertTrue(all(x is None for x in output[:-1]))
        np.testing.assert_array_equal(output[-1], np.repeat([1, 2, 3, 4], N))
        self.assertFalse(detector.in_speech)

    def test_threshold_cancels_candidate_and_band_does_not_confirm(self):
        detector = VADEndpointDetector(.6, .35, 32)
        probs = [.6, .1, .4, .6, .34, .4, .35, .2]
        output = [detector.process(frame(i), p) for i, p in enumerate(probs)]
        self.assertTrue(all(x is None for x in output[:-1]))
        np.testing.assert_array_equal(output[-1], np.repeat(range(5), N))

    def test_zero_silence_and_no_overlap(self):
        detector = VADEndpointDetector(.6, .35, 0)
        self.assertIsNone(detector.process(frame(0), .6))
        first = detector.process(frame(1), .1)
        self.assertIsNone(detector.process(frame(2), .9))
        second = detector.process(frame(3), .1)
        np.testing.assert_array_equal(first, np.repeat([0, 1], N))
        np.testing.assert_array_equal(second, np.repeat([2, 3], N))

    def test_exact_500ms_confirmation(self):
        detector = VADEndpointDetector(.6, .35, 500)
        detector.process(frame(0), .8)
        for i in range(1, 17):
            self.assertIsNone(detector.process(frame(i), .1))
        out = detector.process(frame(17), .1)
        np.testing.assert_array_equal(out, np.repeat([0, 1], N))


    def test_default_limit_repeated_without_reset_or_overlap(self):
        detector = VADEndpointDetector(.6, .35, 32)
        self.assertIsNone(detector.process(frame(0), .1))
        # One frame of existing pre-roll counts toward the first segment.
        # 5 seconds is reached on frame 157 (5.024 s at 16 kHz).
        for i in range(1, 156):
            self.assertIsNone(detector.process(frame(i), .8))
        first = detector.process(frame(156), .8)
        np.testing.assert_array_equal(first, np.repeat(range(157), N))
        self.assertTrue(detector.in_speech)
        self.assertEqual(detector.start_sample, 157 * N)
        for i in range(157, 313):
            self.assertIsNone(detector.process(frame(i), .8))
        second = detector.process(frame(313), .8)
        np.testing.assert_array_equal(second, np.repeat(range(157, 314), N))
        self.assertTrue(detector.in_speech)
        self.assertIsNone(detector.process(frame(314), .8))
        self.assertIsNone(detector.process(frame(315), .1))
        tail = detector.process(frame(316), .1)
        np.testing.assert_array_equal(tail, np.repeat([314, 315], N))
        self.assertFalse(detector.in_speech)

    def test_pending_silence_survives_cut_without_empty_submission(self):
        detector = VADEndpointDetector(.6, .35, 96, max_speech=.128)
        for i, p in enumerate([.8, .8, .1]):
            self.assertIsNone(detector.process(frame(i), p))
        first = detector.process(frame(3), .1)
        np.testing.assert_array_equal(first, np.repeat(range(4), N))
        self.assertTrue(detector.in_speech)
        self.assertEqual(detector.pending_end_sample, 3 * N)
        self.assertIsNone(detector.process(frame(4), .1))
        self.assertIsNone(detector.process(frame(5), .1))
        self.assertFalse(detector.in_speech)
        self.assertEqual(detector.last_end_sample, 4 * N)
        self.assertIsNone(detector.process(frame(6), .8))

    def test_natural_confirmation_wins_when_both_due(self):
        detector = VADEndpointDetector(.6, .35, 64, max_speech=.128)
        for i, p in enumerate([.8, .1, .1]):
            self.assertIsNone(detector.process(frame(i), p))
        np.testing.assert_array_equal(detector.process(frame(3), .1), np.repeat([0, 1], N))
        self.assertFalse(detector.in_speech)

    def test_no_limit_while_silent(self):
        detector = VADEndpointDetector(.6, .35, 32, max_speech=.128)
        for i in range(20):
            self.assertIsNone(detector.process(frame(i), .1))
        self.assertFalse(detector.in_speech)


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


class WorkerTest(unittest.TestCase):
    def test_frames_and_workers_are_independent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for p in ("speech.gguf", "vad.bin"):
                (root / p).touch()
            cfg = ASRSettings(root, root/"speech.gguf", root/"vad.bin",
                              "cohere_v2", "ja", .6, .35, 32)
            lib = FakeLibrary([.1, .8, .1, .1, .1, .9, .1, .1, .9])
            results, status = queue.Queue(), queue.Queue()
            with patch("livetranslate.asr.crispasr.get_library", return_value=lib):
                engine = CrispASREngine(cfg, lambda *a: results.put(a), lambda *a: status.put(a))
                engine.start(7)
                try:
                    self.assertEqual(status.get(timeout=3), (7, True))
                    audio = np.concatenate([frame(i) for i in range(9)])
                    # Arbitrary audio-capture chunk sizes must not alter the VAD frame grid.
                    for p in range(0, len(audio), 733):
                        engine.feed_audio(audio[p:p+733])
                    self.assertTrue(lib.asr.started.wait(3))
                    # VAD still advances while ASR is blocked.
                    import time
                    deadline = time.monotonic() + 3
                    while len(lib.vad.frames) < 9 and time.monotonic() < deadline:
                        time.sleep(.01)
                    self.assertEqual(len(lib.vad.frames), 9)
                    self.assertTrue(results.empty())
                    lib.asr.release.set()
                    engine.finish()
                    self.assertEqual(lib.open_args, (cfg.asr_path, "cohere_v2", "ja"))
                    self.assertEqual(lib.vad_path, cfg.vad_path)
                    self.assertEqual(len(lib.asr.audio), 2)  # Last unconfirmed turn is not emitted on stop.
                    np.testing.assert_array_equal(lib.asr.audio[0], np.repeat([0, 1, 2], N))
                    np.testing.assert_array_equal(lib.asr.audio[1], np.repeat([4, 5, 6], N))
                    self.assertNotEqual(lib.vad.worker_ids, lib.asr.worker_ids)
                    self.assertTrue(lib.vad.closed and lib.asr.closed)
                    for _ in range(2):
                        generation, text, elapsed, language = results.get(timeout=1)
                        self.assertEqual(language, "ja")
                        self.assertEqual((generation, text), (7, "認識結果"))
                        self.assertGreaterEqual(elapsed, 0)
                finally:
                    lib.asr.release.set()
                    engine.shutdown()


    def test_max_speech_queues_while_previous_asr_is_running(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for p in ("speech.gguf", "vad.bin"):
                (root / p).touch()
            cfg = ASRSettings(root, root/"speech.gguf", root/"vad.bin",
                              "cohere_v2", "ja", .6, .35, 32, .128)
            lib = FakeLibrary([.8] * 9 + [.1, .1])
            results, status = queue.Queue(), queue.Queue()
            with patch("livetranslate.asr.crispasr.get_library", return_value=lib):
                engine = CrispASREngine(cfg, lambda *a: results.put(a), lambda *a: status.put(a))
                engine.start(7)
                try:
                    self.assertEqual(status.get(timeout=3), (7, True))
                    engine.feed_audio(np.concatenate([frame(i) for i in range(4)]))
                    self.assertTrue(lib.asr.started.wait(3))
                    self.assertEqual(engine.vad_status, "SPEECH")
                    engine.feed_audio(np.concatenate([frame(i) for i in range(4, 11)]))
                    import time
                    deadline = time.monotonic() + 3
                    while engine.vad_status != "SILENCE" and time.monotonic() < deadline:
                        time.sleep(.01)
                    self.assertEqual(engine.vad_status, "SILENCE")
                    self.assertTrue(results.empty())
                    lib.asr.release.set()
                    engine.finish()
                    self.assertEqual(len(lib.asr.audio), 3)
                    for segment, indices in zip(lib.asr.audio, [range(4), range(4, 8), range(8, 10)]):
                        np.testing.assert_array_equal(segment, np.repeat(indices, N))
                    self.assertEqual(results.qsize(), 3)
                finally:
                    lib.asr.release.set()
                    engine.shutdown()


    def test_live_settings_preserve_workers_buffer_and_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for p in ("speech.gguf", "vad.bin"):
                (root / p).touch()
            cfg = ASRSettings(root, root/"speech.gguf", root/"vad.bin",
                              "cohere_v2", "ja", .6, .35, 32, .128)
            lib = FakeLibrary([.8] * 7 + [.5, .5, .1, .1])
            results, status = queue.Queue(), queue.Queue()
            with patch("livetranslate.asr.crispasr.get_library", return_value=lib):
                engine = CrispASREngine(cfg, lambda *a: results.put(a), lambda *a: status.put(a))
                engine.start(7)
                try:
                    self.assertEqual(status.get(timeout=3), (7, True))
                    session = engine._session
                    engine.feed_audio(np.concatenate([frame(i) for i in range(4)]))
                    self.assertTrue(lib.asr.started.wait(3))
                    # Keep the first ASR blocked; change the next segment's
                    # length, thresholds, silence and language in-place.
                    live = replace(cfg, max_speech=.256, threshold=.7,
                                   neg_threshold=.6, min_silence_ms=0, language="en")
                    engine.update_runtime_settings(live)
                    self.assertIs(engine._session, session)
                    engine.feed_audio(np.concatenate([frame(i) for i in range(4, 11)]))
                    lib.asr.release.set()
                    engine.finish()
                    self.assertEqual(len(lib.asr.audio), 2)
                    np.testing.assert_array_equal(lib.asr.audio[0], np.repeat(range(4), N))
                    np.testing.assert_array_equal(lib.asr.audio[1], np.repeat(range(4, 8), N))
                    self.assertEqual(lib.asr.languages, ["ja", "en"])
                    self.assertEqual([results.get(timeout=1)[3] for _ in range(2)], ["ja", "en"])
                    self.assertTrue(status.empty())
                    self.assertEqual(engine.settings, live)
                finally:
                    lib.asr.release.set()
                    engine.shutdown()

    def test_detector_parameter_update_keeps_active_audio_and_timer(self):
        detector = VADEndpointDetector(.6, .35, 500, 5)
        for i in range(3):
            self.assertIsNone(detector.process(frame(i), .8))
        detector.update_parameters(.7, .4, 250, .128)
        output = detector.process(frame(3), .8)
        np.testing.assert_array_equal(output, np.repeat(range(4), N))
        self.assertTrue(detector.in_speech)
        self.assertEqual(detector.start_sample, 4 * N)

    def test_detector_silence_update_keeps_pending_endpoint(self):
        detector = VADEndpointDetector(.6, .35, 500)
        self.assertIsNone(detector.process(frame(0), .8))
        self.assertIsNone(detector.process(frame(1), .1))
        detector.update_parameters(.6, .35, 32, 5)
        np.testing.assert_array_equal(detector.process(frame(2), .1), np.repeat(range(2), N))
        self.assertFalse(detector.in_speech)


if __name__ == "__main__":
    unittest.main()
