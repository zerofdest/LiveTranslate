"""Forward supervisor diagnostics and authenticated ASR events to the terminal tabs."""

from livetranslate.config.defaults import LOCAL_HOST

import json
import secrets
import socket
import threading
from collections import deque

_MAX_MESSAGE = 16 * 1024 * 1024


def _encode(value):
    return (json.dumps(value, ensure_ascii=False) + "\n").encode("utf-8")


class ConsoleRelay:
    """Buffer diagnostics until the tab connects. Only the ASR process needs IPC."""

    def __init__(self):
        self._stopped = threading.Event()
        self._worker = None
        self._control = None
        self._write_lock = threading.Lock()
        # The gateway may receive a request while Windows Terminal is opening.
        # Keep a bounded queue rather than leaking early output to the main tab.
        self._pending = deque(maxlen=2048)
        self._fallback = False

    def start_receiver(self, port_env, token_env):
        """Receive ASR diagnostics from the GUI process before the tab connects."""
        self.listener = socket.create_server((LOCAL_HOST, 0))
        self.listener.settimeout(0.1)
        self.token = secrets.token_hex(32)
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()
        return {port_env: str(self.listener.getsockname()[1]), token_env: self.token}

    def start(self, control):
        # Receive/buffer messages even before the Terminal tab connects.
        with self._write_lock:
            self._control = control
            control.settimeout(0.5)
            while self._pending:
                self._write_locked(self._pending.popleft())

    def _write_locked(self, message):
        if self._control is not None:
            try:
                self._control.sendall(_encode(message))
                return
            except OSError:
                self._control = None
                self._fallback = True
        if self._fallback:
            print(message, flush=True)
        else:
            self._pending.append(message)

    def write(self, message):
        with self._write_lock:
            if not self._stopped.is_set():
                self._write_locked(message)

    def fallback(self):
        """Use the main console only if opening the model tab failed."""
        with self._write_lock:
            self._fallback = True
            while self._pending:
                self._write_locked(self._pending.popleft())

    def _run(self):
        while not self._stopped.is_set():
            try:
                conn, _ = self.listener.accept()
            except TimeoutError:
                continue
            except OSError:
                return
            try:
                with conn:
                    conn.settimeout(0.5)
                    with conn.makefile("rb") as stream:
                        raw = stream.readline(_MAX_MESSAGE + 1)
                    if len(raw) > _MAX_MESSAGE or not raw.endswith(b"\n"):
                        continue
                    data = json.loads(raw)
                    if not isinstance(data, dict):
                        continue
                    token, message = data.get("token"), data.get("message")
                    if (not isinstance(token, str) or not isinstance(message, str)
                            or not secrets.compare_digest(token, self.token)):
                        continue
                    self.write(message)
                    conn.sendall(b"1")
            except (OSError, ValueError, TypeError):
                continue

    def close(self):
        self._stopped.set()
        if self._worker is not None:
            self.listener.close()
            self._worker.join()
        with self._write_lock:
            self._control = None
            self._pending.clear()
