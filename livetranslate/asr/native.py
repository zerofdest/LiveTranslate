"""Small ctypes binding to the CrispASR C ABI (Windows x64, cdecl)."""
import ctypes as C
import logging
import math
import os
from pathlib import Path
import threading

import numpy as np

log = logging.getLogger("LiveTranslate.ASR.Native")
REQUIRED_DLLS = ("crispasr.dll", "ggml.dll", "ggml-base.dll", "ggml-cpu.dll")
FLOAT_PTR = C.POINTER(C.c_float)
SEGMENT_CB = C.CFUNCTYPE(None, C.c_char_p, C.c_int64, C.c_int64, C.c_int, C.c_void_p)
TOKEN_CB = C.CFUNCTYPE(None, C.c_char_p, C.c_int, C.c_void_p)
LOG_CB = C.CFUNCTYPE(None, C.c_int, C.c_char_p, C.c_void_p)
# Null callbacks restore the default polling callbacks; use actual no-op callbacks.
_IGNORE_SEGMENT = SEGMENT_CB(lambda *_: None)
_IGNORE_TOKEN = TOKEN_CB(lambda *_: None)


@LOG_CB
def _native_log(level, message, _):
    if level in (3, 4) and message:
        log.log(logging.WARNING if level == 3 else logging.ERROR, "%s",
                message.decode("utf-8", "replace").rstrip())
FRAME_SAMPLES = 512
SAMPLE_RATE = 16000


class VADContextParams(C.Structure):
    # whisper_vad_context_params, NOT whisper_vad_params (segmentation options).
    _fields_ = [("n_threads", C.c_int), ("use_gpu", C.c_bool), ("gpu_device", C.c_int)]


class OpenParams(C.Structure):
    # crispasr_open_params_v1, ABI version 2; reserved padding is part of ABI.
    _fields_ = [(name, C.c_int) for name in (
        "abi_version", "n_threads", "use_gpu", "verbosity", "flash_attn", "n_gpu_layers"
    )] + [("reserved", C.c_int * 6)]


def missing_runtime_files(directory):
    return [name for name in REQUIRED_DLLS if not (Path(directory) / name).is_file()]


def _bind(dll, name, result, *arguments):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = list(arguments)
    return function


def _pcm(value):
    return np.ascontiguousarray(value, dtype=np.float32).reshape(-1)


class CrispASRLibrary:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()
        missing = missing_runtime_files(self.directory)
        if missing:
            raise FileNotFoundError(f"{self.directory}: missing {', '.join(missing)}")
        if os.name != "nt":
            raise OSError("The supplied CrispASR runtime requires Windows")
        # Keep the directory registration alive: ggml can load GPU plugins lazily.
        self._dll_directory = os.add_dll_directory(str(self.directory))
        try:
            dll = self.dll = C.CDLL(str(self.directory / "crispasr.dll"))
            p, i, s, b = C.c_void_p, C.c_int, C.c_char_p, C.c_bool
            self.vad_defaults = _bind(dll, "whisper_vad_default_context_params", VADContextParams)
            self.vad_init = _bind(dll, "whisper_vad_init_from_file_with_params", p, s, VADContextParams)
            self.vad_reset = _bind(dll, "whisper_vad_detect_speech", b, p, FLOAT_PTR, i)
            self.vad_continue = _bind(dll, "whisper_vad_detect_speech_continue", b, p, FLOAT_PTR, i)
            self.vad_count = _bind(dll, "whisper_vad_n_probs", i, p)
            self.vad_probs = _bind(dll, "whisper_vad_probs", FLOAT_PTR, p)
            self.vad_free = _bind(dll, "whisper_vad_free", None, p)
            self.vad_enable_context = _bind(dll, "crispasr_silero_enable_context", b, p)
            self.asr_open = _bind(dll, "crispasr_session_open_with_params", p, s, s, C.POINTER(OpenParams))
            self.asr_transcribe = _bind(dll, "crispasr_session_transcribe", p, p, FLOAT_PTR, i)
            self.asr_transcribe_lang = _bind(dll, "crispasr_session_transcribe_lang", p, p, FLOAT_PTR, i, s)
            self.asr_count = _bind(dll, "crispasr_session_result_n_segments", i, p)
            self.asr_text = _bind(dll, "crispasr_session_result_segment_text", s, p, i)
            self.asr_result_free = _bind(dll, "crispasr_session_result_free", None, p)
            self.asr_close = _bind(dll, "crispasr_session_close", None, p)
            self.asr_rate = _bind(dll, "crispasr_session_input_sample_rate", i, p)
            self.asr_word_timestamps = _bind(dll, "crispasr_session_set_word_timestamps", i, p, i)
            # Disable unused internal polling buffers (otherwise they grow each turn).
            self.asr_segment_callback = _bind(dll, "crispasr_session_set_segment_callback", None, p, SEGMENT_CB, p)
            self.asr_token_callback = _bind(dll, "crispasr_session_set_token_callback", None, p, TOKEN_CB, p)
            # ggml's registry is initialized by the session ABI when opening ASR.
            ggml = self.ggml = C.CDLL(str(self.directory / "ggml.dll"))
            self.gpu_device = _bind(ggml, "ggml_backend_dev_by_type", p, i)
            _bind(dll, "whisper_log_set", None, LOG_CB, p)(_native_log, None)
        except BaseException:
            self._dll_directory.close()
            raise

    def open_vad(self, path):
        return SileroVAD(self, path)

    def open_asr(self, path, backend, language):
        return ASRModel(self, path, backend, language)


_library = None
_library_lock = threading.Lock()


def get_library(directory):
    """One native module per process. Changing its folder needs an app restart."""
    global _library
    directory = Path(directory).resolve()
    with _library_lock:
        if _library is None:
            _library = CrispASRLibrary(directory)
        elif _library.directory != directory:
            raise RuntimeError("CrispASR DLL directory changed; restart LiveTranslate to load the new runtime")
        return _library


class SileroVAD:
    def __init__(self, lib, path):
        self.lib = lib
        vad_params = lib.vad_defaults()
        vad_params.use_gpu = False
        vad_params.n_threads = 1
        self.ctx = lib.vad_init(os.fsencode(path), vad_params)
        if not self.ctx:
            raise RuntimeError(f"Could not initialize Silero VAD: {path}")
        # Silero v6 uses 64 samples of waveform context in addition to
        # recurrent state. The native flag enables released-wrapper behavior.
        if not lib.vad_enable_context(self.ctx):
            self.close()
            raise RuntimeError("Silero VAD must support 512-sample windows and 64-sample context")
        self.first = True

    def probability(self, frame):
        frame = _pcm(frame)
        if len(frame) != FRAME_SAMPLES:
            raise ValueError("Silero streaming expects exactly 512 samples")
        infer = self.lib.vad_reset if self.first else self.lib.vad_continue
        if not infer(self.ctx, frame.ctypes.data_as(FLOAT_PTR), len(frame)):
            raise RuntimeError("Silero VAD inference failed")
        self.first = False
        if self.lib.vad_count(self.ctx) != 1:
            raise RuntimeError("Silero VAD returned an unexpected probability count")
        probs = self.lib.vad_probs(self.ctx)
        if not probs:
            raise RuntimeError("Silero VAD did not return probabilities")
        probability = float(probs[0])
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            raise RuntimeError(f"Invalid Silero probability: {probability}")
        return probability

    def close(self):
        if self.ctx:
            self.lib.vad_free(self.ctx)
            self.ctx = None


class ASRModel:
    def __init__(self, lib, path, backend, language):
        self.lib = lib
        self.language = language
        params = OpenParams(2, 4, 1, 0, 1, -1)
        self.ctx = lib.asr_open(os.fsencode(path), backend.encode("ascii"), C.byref(params))
        if not self.ctx:
            raise RuntimeError(f"Could not initialize ASR ({backend}): {path}")
        try:
            # GGML_BACKEND_DEVICE_TYPE_GPU = 1; IGPU = 2.
            # use_gpu is a preference in the C ABI, so refuse a CPU-only runtime.
            if not (lib.gpu_device(1) or lib.gpu_device(2)):
                raise RuntimeError("No ggml GPU device registered. Install a GPU-enabled CrispASR build and its GPU dependencies")
            if lib.asr_rate(self.ctx) != SAMPLE_RATE:
                raise RuntimeError("ASR backend must accept 16 kHz PCM")
            if lib.asr_word_timestamps(self.ctx, 0) != 0:
                raise RuntimeError("Could not disable ASR word timestamps")
            lib.asr_segment_callback(self.ctx, _IGNORE_SEGMENT, None)
            lib.asr_token_callback(self.ctx, _IGNORE_TOKEN, None)
        except BaseException:
            self.close()
            raise

    def transcribe(self, audio):
        audio = _pcm(audio)
        if not len(audio):
            return ""
        args = (self.ctx, audio.ctypes.data_as(FLOAT_PTR), len(audio))
        # Auto means no language argument, exactly like omitting -l.
        result = (self.lib.asr_transcribe(*args) if self.language == "auto"
                  else self.lib.asr_transcribe_lang(*args, self.language.encode("ascii")))
        if not result:
            raise RuntimeError("ASR transcription failed")
        try:
            parts = [(self.lib.asr_text(result, i) or b"").decode("utf-8", "replace").strip()
                     for i in range(self.lib.asr_count(result))]
            return " ".join(part for part in parts if part)
        finally:
            self.lib.asr_result_free(result)

    def close(self):
        if self.ctx:
            self.lib.asr_close(self.ctx)
            self.ctx = None

