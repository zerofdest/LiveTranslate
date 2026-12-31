"""ASR/VAD log relay, including best-effort native C stdout/stderr capture."""
from contextlib import contextmanager
import ctypes
import itertools
import json
import logging
import os
import queue
import socket
import sys
import threading
import time

from livetranslate.config.defaults import LOCAL_HOST

PORT_ENV = "LIVETRANSLATE_ASR_DIAGNOSTICS_PORT"
TOKEN_ENV = "LIVETRANSLATE_ASR_DIAGNOSTICS_TOKEN"

_stderr_capture = None
_request_ids = itertools.count()
_MARKER = b"\x1eLT-ASR-"
_REPETITION = (b"cohere_v2: repetitive decode at ", b"cohere_v2: warning: repetitive decode at ")


class _RepetitionWatch:
    def __init__(self):
        tag = _MARKER + b"%d-" % next(_request_ids)
        self.begin = tag + b"BEGIN"
        self.end = tag + b"END"
        self.active = False
        self.found = False
        self.done = threading.Event()

    def read(self, line):
        if line == self.begin:
            self.active = True
        elif line == self.end:
            self.active = False
            self.done.set()
        elif self.active and line.startswith(_REPETITION):
            self.found = True


@contextmanager
def watch_repetition(*, enabled):
    """Bracket one serialized Cohere preview on the native stderr pipe."""
    capture = _stderr_capture
    if not enabled or capture is None:
        yield None
        return
    watch = _RepetitionWatch()
    capture.watch = watch
    try:
        os.write(2, watch.begin + b"\n")
        yield watch
        # Only wait for the local reader, never the log relay or a periodic timer.
        os.write(2, watch.end + b"\n")
        if not watch.done.wait(1):
            logging.getLogger("LiveTranslate.ASR").warning("Native stderr reader did not reach the ASR boundary")
    finally:
        capture.watch = None


class ASRLogFormatter(logging.Formatter):
    def __init__(self):
        super().__init__("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    def formatMessage(self, record):
        if hasattr(record, "vad_triggered_wall_time"):
            return self.format_asr_report(record.message, record.vad_triggered_wall_time,
                                          record.asr_completed_wall_time, record.levelname)
        if getattr(record, "asr_result", False):
            return f"{record.asctime} [{record.levelname}] {record.message}"
        return super().formatMessage(record)

    def format_asr_report(self, message, triggered_at, completed_at, level="INFO"):
        vad_line, _, result_and_decision = message.partition("\n")
        vad_time = self._format_event_time(triggered_at)
        asr_time = self._format_event_time(completed_at)
        return (f"{vad_time} [{level}] {vad_line}\n"
                f"{asr_time} [{level}] {result_and_decision}")

    def _format_event_time(self, timestamp):
        seconds, milliseconds = divmod(int(timestamp * 1000), 1000)
        return self.default_msec_format % (
            time.strftime(self.default_time_format, self.converter(seconds)), milliseconds
        )


class ASRLogFilter(logging.Filter):
    def filter(self, record):
        return getattr(record, "show_on_main_console", False) or not record.name.startswith("LiveTranslate.ASR")


class ASRConsole(logging.Handler):
    """Never block native inference on a slow or unavailable Terminal tab."""
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.port = int(os.environ[PORT_ENV]) if os.environ.get(PORT_ENV) else None
        self.token = os.environ[TOKEN_ENV] if self.port is not None else None
        self.watch = None
        self.queue = queue.Queue(maxsize=4096)
        # Keep both original streams alive while their descriptors are redirected.
        self._streams = ((1, "stdout", sys.stdout), (2, "stderr", sys.stderr))
        if self.port is None:
            self._streams = self._streams[1:]
        self.fallback_stream = sys.stdout
        self.stopping = threading.Event()
        self.saved_fds = {}
        self.readers = []
        self.dropped = 0
        self.worker = threading.Thread(target=self._send, name="ASR-Log-Relay", daemon=True)
        if self.port is not None:
            self.worker.start()

    def emit(self, record):
        if record.name.startswith("LiveTranslate.ASR"):
            self.submit(self.format(record), fallback=not getattr(record, "show_on_main_console", False))

    def submit(self, message, *, fallback=True):
        try:
            self.queue.put_nowait((message, fallback))
        except queue.Full:
            self.dropped += 1

    def _send(self):
        while not self.stopping.is_set() or not self.queue.empty():
            try:
                message, fallback = self.queue.get(timeout=.1)
            except queue.Empty:
                continue
            if self.dropped:
                message = f"[ASR/VAD] {self.dropped} log messages dropped (relay overloaded)\n{message}"
                self.dropped = 0
            try:
                data = (json.dumps({"token": self.token, "message": message}, ensure_ascii=False) + "\n").encode("utf-8")
                with socket.create_connection((LOCAL_HOST, self.port), timeout=.5) as conn:
                    conn.sendall(data)
                    if conn.recv(1) != b"1":
                        raise OSError("ASR console acknowledgement missing")
            except (OSError, UnicodeError):
                if not fallback:
                    continue
                try:
                    print(message, file=self.fallback_stream, flush=True)
                except (OSError, ValueError):
                    pass

    @staticmethod
    def _set_handle(fd):
        if os.name == "nt":
            import msvcrt
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            set_handle = kernel.SetStdHandle
            set_handle.argtypes = (ctypes.c_ulong, ctypes.c_void_p)
            set_handle.restype = ctypes.c_int
            if not set_handle(-11 if fd == 1 else -12, msvcrt.get_osfhandle(fd)):
                raise ctypes.WinError(ctypes.get_last_error())

    def capture_native(self):
        """Redirect CRT fds and Win32 standard handles, keeping Python logs on
        duplicates of the original console. Process-wide, not thread-local.
        """
        global _stderr_capture
        for fd, name, original in self._streams:
            original.flush()
            saved = os.dup(fd)
            self.saved_fds[fd] = saved
            # StreamHandler must be constructed after this redirection.
            replacement = os.fdopen(os.dup(saved), "w", encoding=original.encoding or "utf-8",
                                    errors="replace", buffering=1)
            setattr(sys, name, replacement)
            if fd == 1:
                self.fallback_stream = replacement
            read_fd, write_fd = os.pipe()
            try:
                os.dup2(write_fd, fd)
            except OSError:
                os.close(read_fd)
                raise
            finally:
                os.close(write_fd)
            reader = threading.Thread(target=self._read, args=(read_fd, name),
                                      name=f"ASR-native-{name}", daemon=True)
            self.readers.append(reader)
            reader.start()
            self._set_handle(fd)
        _stderr_capture = self

    def _read(self, fd, name):
        with os.fdopen(fd, "rb") as stream:
            while data := stream.readline(8192):
                if name == "stderr":
                    # A partial diagnostic may precede a private marker.
                    line, marker, suffix = data.partition(_MARKER)
                    watch = self.watch
                    if watch is not None:
                        watch.read(line.lstrip())
                        if marker:
                            watch.read((marker + suffix).rstrip(b"\r\n"))
                    if marker:
                        if not line:
                            continue
                        data = line
                if self.port is None:
                    sys.stderr.buffer.write(data)
                    sys.stderr.buffer.flush()
                    continue
                self.submit(f"[native {name}] {data.decode('utf-8', 'replace').rstrip()}")

    def close_capture(self):
        global _stderr_capture
        if _stderr_capture is self:
            _stderr_capture = None
        # Called after worker shutdown. Restore native handles first so pipe
        # readers see EOF; keep Python duplicate streams alive for logging.
        if self.saved_fds and os.name == "nt":
            # Native stdout can be fully buffered when attached to a pipe.
            # Flush the shared UCRT before restoring its descriptors.
            try:
                fflush = ctypes.CDLL("ucrtbase.dll").fflush
                fflush.argtypes = (ctypes.c_void_p,)
                fflush.restype = ctypes.c_int
                fflush(None)
            except OSError:
                pass
        for fd, saved in self.saved_fds.items():
            try:
                os.dup2(saved, fd)
                self._set_handle(fd)
            except OSError as exc:
                print(f"[ASR/VAD] Could not restore native fd {fd}: {exc}",
                      file=self.fallback_stream, flush=True)
            finally:
                os.close(saved)
        self.saved_fds.clear()
        for reader in self.readers:
            reader.join(.5)
        self.stopping.set()
        if self.port is not None:
            self.worker.join(2)
        super().close()
