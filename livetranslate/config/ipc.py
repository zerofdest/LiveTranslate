"""Authenticated loopback control plane for settings bootstrap, commits and source-history updates.

Gateway inference reads settings and source context directly from memory.
The public translation endpoint never accepts settings or source-history updates.
"""
import json
import logging
import os
import secrets
import socket
import socketserver
from threading import Thread

from livetranslate.config.defaults import LOCAL_HOST

log = logging.getLogger("LiveTranslate.Settings.IPC")
PORT_ENV = "LIVETRANSLATE_SETTINGS_PORT"
TOKEN_ENV = "LIVETRANSLATE_SETTINGS_TOKEN"
_MAX_MESSAGE = 16 * 1024 * 1024
_TIMEOUT = 3


def _encode(message):
    data = (json.dumps(message, ensure_ascii=False) + "\n").encode("utf-8")
    if len(data) > _MAX_MESSAGE:
        raise ValueError("Settings IPC message exceeds limit")
    return data


def _read(stream):
    raw = stream.readline(_MAX_MESSAGE + 1)
    if not raw.endswith(b"\n") or len(raw) > _MAX_MESSAGE:
        raise ValueError("Invalid settings IPC message framing")
    message = json.loads(raw)
    if not isinstance(message, dict):
        raise ValueError("Expected settings IPC object")
    return message


def request(port, token, action, **fields):
    with socket.create_connection((LOCAL_HOST, int(port)), timeout=_TIMEOUT) as conn:
        conn.settimeout(_TIMEOUT)
        conn.sendall(_encode({"token": token, "action": action, **fields}))
        with conn.makefile("rb") as stream:
            reply = _read(stream)
    if reply.get("ok") is not True:
        raise OSError("Settings IPC request rejected")
    return reply


def managed_request(action, **fields):
    port, token = os.environ.get(PORT_ENV), os.environ.get(TOKEN_ENV)
    if not port or not token:
        raise OSError("Missing managed settings bootstrap channel")
    return request(port, token, action, **fields)


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(_TIMEOUT)
        try:
            message = _read(self.rfile)
            token = message.pop("token", None)
            if not isinstance(token, str) or not secrets.compare_digest(token, self.server.token):
                raise ValueError("Invalid settings IPC token")
            result = self.server.dispatch(message)
            self.wfile.write(_encode({"ok": True, **result}))
        except (OSError, ValueError, TypeError, KeyError) as error:
            # Do not log message data (settings can include API keys).
            log.warning("Settings IPC request failed: %s", type(error).__name__)
            try:
                self.wfile.write(_encode({"ok": False}))
            except OSError:
                pass


class SettingsChannel:
    """Small single-dispatch-thread server. Shutdown joins pending transactions."""
    def __init__(self, dispatch):
        self.server = socketserver.TCPServer((LOCAL_HOST, 0), _Handler)
        self.server.token = secrets.token_hex(32)
        self.server.dispatch = dispatch
        self.port = self.server.server_address[1]
        self.token = self.server.token
        self.worker = Thread(target=self.server.serve_forever,
                             kwargs={"poll_interval": .05}, daemon=True)

    def environment(self):
        return {PORT_ENV: str(self.port), TOKEN_ENV: self.token}

    def __enter__(self):
        self.worker.start()
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.worker.join()
        self.server.server_close()
