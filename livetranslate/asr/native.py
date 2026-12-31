"""Small ctypes binding to the CrispASR C ABI (Windows x64, cdecl)."""
import ctypes as C
import logging
import math
import os
import re
import unicodedata
from pathlib import Path
import threading

from livetranslate.cuda import _CUDA_DLL_PREFIXES, _cuda_dll_names, external_cuda_dirs, required_major
from livetranslate.asr.language_detection import detect_source_language, language_content
from livetranslate.config.defaults import ASR_SAMPLE_RATE as SAMPLE_RATE, ASR_VAD_FRAME_SAMPLES as FRAME_SAMPLES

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
    if not message:
        return
    severity = {1: logging.DEBUG, 3: logging.WARNING, 4: logging.ERROR}.get(level, logging.INFO)
    # Silero reports four routine diagnostics for each 512-sample frame.
    # Drop these at the callback boundary before logging, formatting or IPC,
    # while keeping native warnings/errors and model initialization logs.
    if severity < logging.WARNING and message.lstrip().startswith(b"whisper_vad_detect_speech_impl:"):
        return
    log.log(severity, "%s", message.decode("utf-8", "replace").rstrip())


_SENTENCE_END = re.compile(r"\.+|[。！？!?]")
_SENTENCE_END_CHARS = ".。！？!?"
_JA_COMMA = re.compile("、")
_JA_COMMA_MIN_PREFIX = 18
_JA_COMMA_MIN_SUFFIX = 5
_QUESTION_WORD = re.compile(
    r"\b(?:Why|What|Who|Whom|Whose|Which|When|Where|How|Whether|If)\b", re.ASCII
)


def _sentence_tail_start(text):
    """Start of terminal sentence marks, whitespace and closing delimiters."""
    end = len(text)
    while end:
        char = text[end - 1]
        # A final quote/bracket is not spoken content; a sentence mark just
        # inside it is still terminal. These delimiters are not cut markers.
        if (char.isspace() or char in _SENTENCE_END_CHARS or char in ("'", '"')
                or unicodedata.category(char) in ("Pe", "Pf")):
            end -= 1
        else:
            break
    return end


def sentence_end_count(text):
    """Count internal markers plus one virtual end for nonempty ASR text."""
    if not text.strip():
        return 0
    return len(_SENTENCE_END.findall(text, 0, _sentence_tail_start(text))) + 1


def _japanese_comma_skip(text, source_lang):
    """Count commas after the latest length-qualified Japanese comma, or None."""
    if "、" not in text:
        return None
    content = language_content(text)
    total = len(content)
    if total < _JA_COMMA_MIN_PREFIX + _JA_COMMA_MIN_SUFFIX:
        return None
    # Match the pipeline's Unicode override, even for a manually selected language.
    if (detect_source_language(content) or source_lang) != "ja":
        return None
    suffix_length = 0
    for skip, clause in enumerate(reversed(text.split("、")[1:])):
        suffix_length += len(language_content(clause))
        if total - suffix_length < _JA_COMMA_MIN_PREFIX:
            break
        if suffix_length >= _JA_COMMA_MIN_SUFFIX:
            return skip
    return None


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


def _missing_dll_dependency(exc):
    # ctypes may report WinError 126 as FileNotFoundError without winerror.
    return isinstance(exc, FileNotFoundError) or getattr(exc, "winerror", None) == 126


def _bind(dll, name, result, *arguments):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = list(arguments)
    return function


def _pcm(value):
    import numpy as np

    return np.ascontiguousarray(value, dtype=np.float32).reshape(-1)


class CrispASRLibrary:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()
        missing = missing_runtime_files(self.directory)
        if missing:
            raise FileNotFoundError(f"{self.directory}: missing {', '.join(missing)}")
        if os.name != "nt":
            raise OSError("The supplied CrispASR runtime requires Windows")
        # Like CrispASR's Python binding, use explicit DLL directory registration
        # and the normal ctypes loader. Keep cookies for lazy ggml backend loads.
        self._dll_directories = [os.add_dll_directory(str(self.directory))]
        try:
            path = str(self.directory / "crispasr.dll")
            try:
                self.dll = C.CDLL(path)
            except OSError as exc:
                if not _missing_dll_dependency(exc):
                    raise
                # Retry in discovery order; do not register later PATH entries
                # when an earlier CUDA_PATH directory already resolves imports.
                for _ in self._register_external_cuda_dirs():
                    try:
                        self.dll = C.CDLL(path)
                    except OSError as retry:
                        if not _missing_dll_dependency(retry):
                            raise
                        exc = retry
                    else:
                        break
                else:
                    raise exc
            else:
                # A dynamically loaded CUDA backend may not resolve its runtime
                # until ASR opens. Full local bundles need no external search.
                if any(self.directory.glob("ggml-cuda*.dll")):
                    local = _cuda_dll_names(self.directory)
                    major = required_major(self.directory)
                    if not all(any(name.startswith(prefix + str(major or "")) for name in local)
                               for prefix in _CUDA_DLL_PREFIXES):
                        for _ in self._register_external_cuda_dirs():
                            pass
            self._bind_api()
        except BaseException:
            for cookie in reversed(self._dll_directories):
                cookie.close()
            raise

    def _register_external_cuda_dirs(self):
        # Compare filenames only; Windows resolves the actual imports. No CUDA
        # version probing/validation and no global PATH or loader-policy changes.
        available = _cuda_dll_names(self.directory)
        for path in external_cuda_dirs(self.directory, os.environ):
            names = _cuda_dll_names(path)
            if not names - available:
                continue
            try:
                self._dll_directories.append(os.add_dll_directory(str(path)))
            except OSError as exc:
                log.debug("Cannot register CUDA DLL directory %s: %s", path, exc)
                continue
            available.update(names)
            log.info("Registered external CUDA DLL directory: %s", path)
            yield path

    def _bind_api(self):
        dll = self.dll
        p, i, s, b = C.c_void_p, C.c_int, C.c_char_p, C.c_bool
        self.vad_defaults = _bind(dll, "whisper_vad_default_context_params", VADContextParams)
        self.vad_init = _bind(dll, "whisper_vad_init_from_file_with_params", p, s, VADContextParams)
        self.vad_reset = _bind(dll, "whisper_vad_detect_speech", b, p, FLOAT_PTR, i)
        self.vad_continue = _bind(dll, "whisper_vad_detect_speech_continue", b, p, FLOAT_PTR, i)
        self.vad_count = _bind(dll, "whisper_vad_n_probs", i, p)
        self.vad_probs = _bind(dll, "whisper_vad_probs", FLOAT_PTR, p)
        self.vad_free = _bind(dll, "whisper_vad_free", None, p)
        self.asr_open = _bind(dll, "crispasr_session_open_with_params", p, s, s, C.POINTER(OpenParams))
        self.asr_transcribe = _bind(dll, "crispasr_session_transcribe", p, p, FLOAT_PTR, i)
        self.asr_transcribe_lang = _bind(dll, "crispasr_session_transcribe_lang", p, p, FLOAT_PTR, i, s)
        self.asr_count = _bind(dll, "crispasr_session_result_n_segments", i, p)
        self.asr_text = _bind(dll, "crispasr_session_result_segment_text", s, p, i)
        self.asr_n_words = _bind(dll, "crispasr_session_result_n_words", i, p, i)
        self.asr_word_text = _bind(dll, "crispasr_session_result_word_text", s, p, i, i)
        self.asr_word_t1 = _bind(dll, "crispasr_session_result_word_t1", C.c_int64, p, i, i)
        self.asr_result_free = _bind(dll, "crispasr_session_result_free", None, p)
        self.asr_close = _bind(dll, "crispasr_session_close", None, p)
        self.asr_rate = _bind(dll, "crispasr_session_input_sample_rate", i, p)
        self.asr_word_timestamps = _bind(dll, "crispasr_session_set_word_timestamps", i, p, i)
        # Disable unused internal polling buffers (otherwise they grow each turn).
        self.asr_segment_callback = _bind(dll, "crispasr_session_set_segment_callback", None, p, SEGMENT_CB, p)
        self.asr_token_callback = _bind(dll, "crispasr_session_set_token_callback", None, p, TOKEN_CB, p)
        _bind(dll, "whisper_log_set", None, LOG_CB, p)(_native_log, None)

    def open_vad(self, silero_path, euphon_path):
        return SileroEuphonVAD(self, silero_path, euphon_path)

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


class SileroEuphonVAD:
    """Native pair on its 320-sample grid, with one uninterrupted stream state."""

    def __init__(self, lib, silero_path, euphon_path):
        self.lib = lib
        self.ctx = None
        paths = (os.fspath(silero_path), os.fspath(euphon_path))
        if any("+" in path for path in paths):
            raise ValueError("CrispASR's paired VAD requires model paths without '+'")
        # The native loader recognizes '+' and owns both model contexts. Its
        # Euphon path uses a 320-sample hop and buffers Silero's 512-sample
        # windows internally. Do not call crispasr_silero_enable_context on
        # this paired context: that helper only accepts standalone Silero.
        vad_params = lib.vad_defaults()
        vad_params.use_gpu = False
        vad_params.n_threads = 1
        model_path = "+".join(paths)
        self.ctx = lib.vad_init(os.fsencode(model_path), vad_params)
        if not self.ctx:
            raise RuntimeError(
                f"Could not initialize silero+euphon VAD: {model_path}. "
                "Check that the models and CrispASR runtime support this detector."
            )
        self.reset_stream()

    def reset_stream(self):
        """Run the paired detector's reset entry point on the next real frame."""
        self.first = True

    def probability(self, frame):
        frame = _pcm(frame)
        if len(frame) != FRAME_SAMPLES:
            raise ValueError("silero+euphon streaming expects exactly 320 samples (20 ms)")
        infer = self.lib.vad_reset if self.first else self.lib.vad_continue
        if not infer(self.ctx, frame.ctypes.data_as(FLOAT_PTR), len(frame)):
            raise RuntimeError("silero+euphon VAD inference failed")
        self.first = False
        if self.lib.vad_count(self.ctx) != 1:
            raise RuntimeError("silero+euphon VAD returned an unexpected probability count")
        probs = self.lib.vad_probs(self.ctx)
        if not probs:
            raise RuntimeError("silero+euphon VAD did not return probabilities")
        probability = float(probs[0])
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            raise RuntimeError(f"Invalid silero+euphon probability: {probability}")
        return probability

    def close(self):
        if self.ctx:
            self.lib.vad_free(self.ctx)
            self.ctx = None


class ASRModel:
    def __init__(self, lib, path, backend, language):
        self.lib = lib
        self.language = language
        # Prefer GPU acceleration; let CrispASR select a CPU backend when needed.
        # Cohere v2 reports successful repetitive-decode recovery to native
        # stderr only at verbosity >= 1. The ASR console already relays stderr.
        verbosity = 1 if backend == "cohere_v2" else 0
        params = OpenParams(2, 4, 1, verbosity, 1, -1)
        self.ctx = lib.asr_open(os.fsencode(path), backend.encode("ascii"), C.byref(params))
        if not self.ctx:
            raise RuntimeError(f"Could not initialize ASR ({backend}): {path}")
        try:
            if lib.asr_rate(self.ctx) != SAMPLE_RATE:
                raise RuntimeError("ASR backend must accept 16 kHz PCM")
            if lib.asr_word_timestamps(self.ctx, 0) != 0:
                raise RuntimeError("Could not disable ASR word timestamps")
            self._word_timestamps = False
            lib.asr_segment_callback(self.ctx, _IGNORE_SEGMENT, None)
            lib.asr_token_callback(self.ctx, _IGNORE_TOKEN, None)
        except BaseException:
            self.close()
            raise

    def transcribe(self, audio, *, find_sentence_cut=False):
        audio = _pcm(audio)
        if not len(audio):
            return ("", None) if find_sentence_cut else ""
        if find_sentence_cut != self._word_timestamps:
            if self.lib.asr_word_timestamps(self.ctx, int(find_sentence_cut)) != 0:
                raise RuntimeError("Could not configure ASR word timestamps")
            self._word_timestamps = find_sentence_cut
        args = (self.ctx, audio.ctypes.data_as(FLOAT_PTR), len(audio))
        # Auto means no language argument, exactly like omitting -l.
        result = (self.lib.asr_transcribe(*args) if self.language == "auto"
                  else self.lib.asr_transcribe_lang(*args, self.language.encode("ascii")))
        if not result:
            raise RuntimeError("ASR transcription failed")
        try:
            parts = [(self.lib.asr_text(result, i) or b"").decode("utf-8", "replace").strip()
                     for i in range(self.lib.asr_count(result))]
            text = " ".join(part for part in parts if part)
            if not find_sentence_cut:
                return text
            # Ignore all terminal marks, including runs spanning multiple segments.
            tail = _sentence_tail_start(text)
            cut = None
            if _SENTENCE_END.search(text, 0, tail):
                terminal = len(_SENTENCE_END.findall(text, tail))
                cut = self._punctuation_cut(result, parts, len(audio), _SENTENCE_END, terminal)
            if cut is None:
                if "、" in text:
                    skip = _japanese_comma_skip(text, self.language)
                    if skip is not None:
                        cut = self._punctuation_cut(result, parts, len(audio), _JA_COMMA, skip)
                else:
                    cut = self._question_word_cut(result, parts, text, len(audio))
            return text, cut
        finally:
            self.lib.asr_result_free(result)

    def _question_word_cut(self, result, parts, text, sample_count):
        # Use the last case-sensitive English word, including in mixed-language
        # text. Never cut at the beginning or inside a native word.
        matches = list(_QUESTION_WORD.finditer(text))
        if not matches:
            return None
        prefix = text[:matches[-1].start()].rstrip()
        if not prefix:
            return None

        remaining = len(prefix)
        for segment, part in enumerate(parts):
            if not part:
                continue
            if remaining > len(part):
                remaining -= len(part) + 1  # Space inserted between segments.
                continue

            # Match the selected segment's exact prefix against native words,
            # ignoring whitespace only. A complete word must end at the cut.
            target = "".join(part[:remaining].split())
            matched = 0
            for word in range(self.lib.asr_n_words(result, segment)):
                word_text = (self.lib.asr_word_text(result, segment, word) or b"").decode("utf-8", "replace")
                content = "".join(word_text.split())
                if not content:
                    continue
                if not target.startswith(content, matched):
                    return None
                matched += len(content)
                if matched == len(target):
                    cut = self.lib.asr_word_t1(result, segment, word) * (SAMPLE_RATE // 100)
                    return (prefix, cut) if 0 < cut < sample_count else None
            return None
        return None

    def _punctuation_cut(self, result, parts, sample_count, pattern, skip):
        # Match backwards against native words, skipping marks after the selected
        # one. Preserve the exact recognized prefix and a safe audio boundary.
        for segment in reversed(range(len(parts))):
            marks = list(pattern.finditer(parts[segment]))
            if not marks:
                continue
            remaining = len(marks)
            for word in reversed(range(self.lib.asr_n_words(result, segment))):
                word_text = (self.lib.asr_word_text(result, segment, word) or b"").decode("utf-8", "replace")
                punct = list(pattern.finditer(word_text))
                if not punct:
                    continue
                first = remaining - len(punct)
                # A run of periods is one marker in either representation.
                if first < 0 or [mark.group()[0] for mark in marks[first:remaining]] != [
                        mark.group()[0] for mark in punct]:
                    return None
                if skip >= len(punct):
                    skip -= len(punct)
                    remaining = first
                    continue
                # The desired boundary is in this word. If later marks or
                # spoken characters follow it inside the same word, t1 cannot
                # locate the internal mark safely. Do not cut off that speech.
                if skip or language_content(word_text[punct[-1].end():]):
                    return None
                cut = self.lib.asr_word_t1(result, segment, word) * (SAMPLE_RATE // 100)
                if 0 < cut < sample_count:
                    end = marks[remaining - 1].end()
                    prefix = (*parts[:segment], parts[segment][:end])
                    return " ".join(part for part in prefix if part), cut
                return None
            # Transcript and word punctuation must agree; keep the full window
            # rather than using an uncertain boundary.
            if remaining:
                return None
        return None

    def close(self):
        if self.ctx:
            self.lib.asr_close(self.ctx)
            self.ctx = None

