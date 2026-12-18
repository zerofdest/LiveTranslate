"""Check ctypes parameters and ownership with a native API stand-in."""
import ctypes as C
import unittest
from unittest.mock import Mock

import numpy as np

from livetranslate.asr.crispasr import ASRSettings, BACKENDS
from livetranslate.asr.native import ASRModel, SileroVAD, OpenParams, VADContextParams


class NativeTest(unittest.TestCase):
    def test_cpu_streaming_vad_context_and_reset(self):
        lib = Mock()
        lib.vad_defaults.return_value = VADContextParams(4, True, 0)
        lib.vad_init.return_value = 99
        lib.vad_enable_context.return_value = True
        lib.vad_reset.return_value = lib.vad_continue.return_value = True
        lib.vad_count.return_value = 1
        lib.vad_probs.return_value = (C.c_float * 1)(.75)
        vad = SileroVAD(lib, "vad.bin")
        params = lib.vad_init.call_args.args[1]
        self.assertFalse(params.use_gpu)
        self.assertEqual(params.n_threads, 1)
        for _ in range(2):
            self.assertEqual(vad.probability(np.zeros(512, np.float32)), .75)
        lib.vad_reset.assert_called_once()
        lib.vad_continue.assert_called_once()
        vad.close()
        lib.vad_free.assert_called_once_with(99)

    def test_backend_gpu_and_language(self):
        for model, backend in BACKENDS.items():
            for language in ("auto", "ja", "en", "zh"):
                with self.subTest(model=model, language=language):
                    cfg = ASRSettings.from_settings({"asr_model": model}, language)
                    self.assertEqual(cfg.backend, backend)
                    self.assertEqual(cfg.language, language)
                    lib = Mock()
                    lib.asr_rate.return_value = 16000
                    lib.asr_open.return_value = 99
                    lib.asr_word_timestamps.return_value = 0
                    lib.gpu_device.return_value = 123
                    lib.asr_transcribe.return_value = lib.asr_transcribe_lang.return_value = 100
                    lib.asr_count.return_value = 1
                    lib.asr_text.return_value = "日本語".encode()
                    asr = ASRModel(lib, cfg.asr_path, cfg.backend, cfg.language)
                    _, b, ptr = lib.asr_open.call_args.args
                    self.assertEqual(b, backend.encode())
                    params = C.cast(ptr, C.POINTER(OpenParams)).contents
                    self.assertEqual((params.abi_version, params.use_gpu), (2, 1))
                    self.assertEqual(asr.transcribe(np.zeros(512, np.float32)), "日本語")
                    if language == "auto":
                        lib.asr_transcribe.assert_called_once()
                        lib.asr_transcribe_lang.assert_not_called()
                    else:
                        lib.asr_transcribe.assert_not_called()
                        self.assertEqual(lib.asr_transcribe_lang.call_args.args[-1], language.encode())
                    lib.asr_result_free.assert_called_once_with(100)
                    asr.close()
                    lib.asr_close.assert_called_once_with(99)

    def test_max_speech_configuration(self):
        self.assertEqual(ASRSettings.from_settings({}, "ja").max_speech, 5.0)
        self.assertEqual(ASRSettings.from_settings({"max_speech": 6.5}, "ja").max_speech, 6.5)
        for invalid in (0, -1, float("nan"), float("inf"), 3601):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                ASRSettings.from_settings({"max_speech": invalid}, "ja")

    def test_cpu_only_runtime_rejected(self):
        lib = Mock()
        lib.asr_open.return_value = 99
        lib.gpu_device.return_value = None
        with self.assertRaisesRegex(RuntimeError, "No ggml GPU"):
            ASRModel(lib, "model.gguf", "haas", "auto")
        lib.asr_close.assert_called_once_with(99)


if __name__ == "__main__":
    unittest.main()
