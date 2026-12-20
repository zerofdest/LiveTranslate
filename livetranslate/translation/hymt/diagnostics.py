"""Send Hy-MT3 diagnostics to the managed llama.cpp console, not to the API."""

from livetranslate.config.defaults import LOCAL_HOST

import json
import logging
import os
import secrets
import socket
import threading
from itertools import count

log = logging.getLogger("LiveTranslate.HyMT3")
ENV_PORT = "LIVETRANSLATE_HYMT_DIAGNOSTICS_PORT"
ENV_TOKEN = "LIVETRANSLATE_HYMT_DIAGNOSTICS_TOKEN"
_MAX_MESSAGE = 16 * 1024 * 1024
_REQUEST_IDS = count(1)


def _encode(value):
    return (json.dumps(value, ensure_ascii=False) + "\n").encode("utf-8")


def console(message, *, environment=None):
    """Best-effort local IPC; diagnostic failure never interrupts inference."""
    env = os.environ if environment is None else environment
    port, token = env.get(ENV_PORT), env.get(ENV_TOKEN)
    if not port or not token:
        return
    try:
        with socket.create_connection((LOCAL_HOST, int(port)), timeout=0.5) as conn:
            conn.sendall(_encode({"token": token, "message": message}))
            conn.recv(1)
    except (OSError, ValueError, UnicodeError) as error:
        log.debug("Hy-MT3 console diagnostics unavailable: %s", error)


def begin(prompt, *, writer=console):
    label = f"[Hy-MT3 #{next(_REQUEST_IDS)}]"
    writer(f"{label} BEGIN PROMPT\n{prompt}\n{label} END PROMPT")
    return label


def report_usage(label, usage, *, writer=console):
    prompt = getattr(usage, "prompt_tokens", None)
    completion = getattr(usage, "completion_tokens", None)
    total = getattr(usage, "total_tokens", None)
    if total is None and prompt is not None and completion is not None:
        total = prompt + completion
    fields = zip(("prompt_tokens", "completion_tokens", "total_tokens"),
                 (prompt, completion, total))
    writer(f"{label} " + " ".join(
        f"{key}={value if value is not None else 'N/A'}" for key, value in fields))


class ConsoleRelay:
    """Receive authenticated GUI events and forward to the server-tab control socket."""

    def __init__(self):
        self.listener = socket.create_server((LOCAL_HOST, 0))
        self.listener.settimeout(0.1)
        self.token = secrets.token_hex(32)
        self._stopped = threading.Event()
        self._worker = None
        self._control = None
        self._write_lock = threading.Lock()

    def environment(self):
        return {ENV_PORT: str(self.listener.getsockname()[1]), ENV_TOKEN: self.token}

    def start(self, control):
        self._control = control
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def write(self, message):
        with self._write_lock:
            if self._control is not None:
                try:
                    self._control.sendall(_encode(message))
                    return
                except OSError:
                    self._control = None
            print(message, flush=True)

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
            except (OSError, ValueError, UnicodeError, TypeError):
                continue

    def close(self):
        self._stopped.set()
        self.listener.close()
        if self._worker is not None:
            self._worker.join()
        with self._write_lock:
            self._control = None
