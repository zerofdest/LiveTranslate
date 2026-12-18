"""Pure endpoint detection on the 512-sample grid."""
import unittest
import numpy as np
from livetranslate.asr.crispasr import VADEndpointDetector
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
