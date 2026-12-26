"""Read-only loopback caption output for OBS Browser Source."""

from collections import deque
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import socket
from threading import BoundedSemaphore, Condition, Lock, Thread
import time

from livetranslate.config.defaults import OBS_DEFAULT_PORT
from livetranslate.desktop.editor import background_image, subtitle_state
from livetranslate.paths import RESOURCE_DIR

HOST = "127.0.0.1"
ASSETS = {
    "/": ("overlay.html", "text/html; charset=utf-8"),
    "/overlay.js": ("overlay.js", "text/javascript; charset=utf-8"),
}
HOLD_FIELDS = ("min_display_ms_short", "min_display_ms_medium", "min_display_ms_long")
STYLE_FIELDS = (
    "sentences", "line_spacing", "bg_color", "bg_opacity", "bg_image", "border_radius",
    "auto_hide_timeout", "auto_hide_animation", "auto_hide_duration",
    "translation_length_threshold_1", "translation_length_threshold_2",
    *HOLD_FIELDS,
)
LINE_FIELDS = (
    "type", "lang", "enabled", "font_family", "font_size", "color", "opacity",
    "outline_enabled", "outline_color", "outline_width", "align", "bg_image",
    "entry_animation", "exit_animation", "animation_duration",
)
MAX_SENTENCES = 50


def _browser_config(settings):
    source = subtitle_state(settings)
    backgrounds = {}

    def style(values, fields):
        result = {key: values[key] for key in fields if key in values}
        path = result.get("bg_image")
        result["bg_image"] = ""
        if isinstance(path, str) and path:
            url = "/background/" + sha256(path.encode()).hexdigest()
            backgrounds[url] = path
            result["bg_image"] = url
        return result

    config = style(source, STYLE_FIELDS)
    config["enabled"] = True
    config["lines"] = [style(line, LINE_FIELDS) for line in source["lines"]]
    count = config["sentences"]
    config["sentences"] = min(MAX_SENTENCES, max(1, count)) if type(count) is int else 1
    return config, backgrounds


class OBSOutput:
    def __init__(self):
        self._lifecycle = Lock()
        self._ready = Condition()
        self._config = {}
        self._backgrounds = {}
        self._rows = deque(maxlen=MAX_SENTENCES)
        self._revision = 0
        self._sequence = 0
        self._requested_port = None
        self._server = None

    def status(self):
        with self._ready:
            server = self._server
            return {
                "requestedPort": self._requested_port,
                "activePort": server.server_port if server else None,
                "url": f"http://{server.authority}/" if server else None,
            }

    def configure(self, settings, *, retry=True):
        subtitle = settings["subtitle_mode"]
        if not subtitle.get("obs_enabled"):
            self.close()
            return
        port = subtitle.get("obs_port", OBS_DEFAULT_PORT)
        config, backgrounds = _browser_config(settings)
        with self._lifecycle:
            with self._ready:
                previous = self._server
                changed = self._requested_port != port
                self._requested_port = port
                # Keep style changes live even if the new port cannot bind.
                if config != self._config:
                    self._config, self._backgrounds = config, backgrounds
                    self._changed()
                if previous is not None and previous.server_port == port:
                    return
                if not changed and not retry:
                    return

            # Binding can fail or take time. Keep accepting captions and serving
            # the old URL until the new listener and its worker are both ready.
            candidate = _Server(port, self)
            with self._ready:
                try:
                    candidate.start()
                except (OSError, RuntimeError):
                    candidate.server_close()
                    raise
                self._server = candidate
                self._changed()
            if previous is not None:
                previous.close()

    def publish(self, data):
        with self._ready:
            if self._server is None:
                return
            snapshot = {**data, "revision": self._revision + 1}
            if data.get("update"):
                # Replace the immutable snapshot in place. An old translation
                # cannot append a new sentence or resurrect a cleared caption.
                for index in range(len(self._rows) - 1, -1, -1):
                    _, row = self._rows[index]
                    if row.get("id") == data["id"]:
                        snapshot["seq"] = row["seq"]
                        self._rows[index] = (time.monotonic(), snapshot)
                        break
                else:
                    return
            else:
                self._sequence += 1
                snapshot["seq"] = self._sequence
                self._rows.append((time.monotonic(), snapshot))
            self._changed()

    def clear(self):
        with self._ready:
            if self._rows:
                self._rows.clear()
                self._changed()

    def close(self):
        with self._lifecycle:
            with self._ready:
                if self._requested_port is None and self._server is None:
                    return
                server, self._server = self._server, None
                self._requested_port = None
                self._rows.clear()
                self._config, self._backgrounds = {}, {}
                self._changed()
            if server is not None:
                server.close()

    def _changed(self):
        self._revision += 1
        self._ready.notify_all()

    def wait_snapshot(self, server, revision):
        """Leave the producer lock before serializing or writing to a socket."""
        with self._ready:
            self._ready.wait_for(lambda: self._server is not server or self._revision != revision, 5)
            if self._server is not server:
                return revision, None, True
            if self._revision == revision:
                return revision, None, False
            limit = self._config["sentences"]
            retained = list(self._rows)
            rows = retained[-limit:]
            state = {
                "config": self._config,
                "rows": [row for _, row in rows],
                "age": time.monotonic() - rows[-1][0] if rows else 0,
            }
            # A minimum display time can keep a previous row on screen while
            # newer ASR results arrive. Only patch rows the client already saw.
            if revision >= 0 and len(retained) > limit and any(self._config[key] for key in HOLD_FIELDS):
                state["updates"] = [row for _, row in retained[:-limit]
                                    if row.get("update") and row["revision"] > revision]
            return self._revision, state, False

    def image_path(self, server, url):
        with self._ready:
            if self._server is server:
                return self._backgrounds.get(url)
        return None


class _Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"

    def __init__(self, port, output):
        self.output = output
        self._slots = BoundedSemaphore(24)
        self._clients = set()
        self._clients_lock = Lock()
        super().__init__((HOST, port), _Handler)
        self.authority = f"{HOST}:{self.server_port}"
        self._thread = Thread(target=self.serve_forever, kwargs={"poll_interval": 0.1},
                              name="LiveTranslate-OBS", daemon=True)

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def start(self):
        self._thread.start()

    def close(self):
        self.shutdown()
        with self._clients_lock:
            for client in self._clients:
                try:
                    client.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
        self.server_close()
        self._thread.join()

    def process_request(self, request, client_address):
        if not self._slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        with self._clients_lock:
            self._clients.add(request)
        try:
            super().process_request(request, client_address)
        except BaseException:
            self._release(request)
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._release(request)

    def _release(self, request):
        with self._clients_lock:
            self._clients.remove(request)
        self._slots.release()


class _Handler(BaseHTTPRequestHandler):
    timeout = 3
    disable_nagle_algorithm = True

    def log_message(self, *args):
        pass

    def do_GET(self):
        # Reject alternate Host names and cross-origin browser reads. The
        # desktop command socket and API settings never enter this server.
        authority = self.server.authority
        if (self.headers.get_all("Host") != [authority]
                or self.headers.get("Origin") not in (None, f"http://{authority}")
                or self.headers.get("Sec-Fetch-Site") == "cross-site"):
            self.send_error(403)
            return
        try:
            if self.path == "/events":
                self._events()
                return
            asset = ASSETS.get(self.path)
            if asset:
                filename, content_type = asset
                data = (RESOURCE_DIR / "obs" / filename).read_bytes()
            else:
                path = self.server.output.image_path(self.server, self.path)
                if path is None:
                    self.send_error(404)
                    return
                content_type, data = background_image(path)
            self._headers(content_type, len(data))
            self.wfile.write(data)
        except (FileNotFoundError, ValueError, PermissionError):
            self.send_error(404)
        except OSError:
            pass  # OBS closed or refreshed the source.

    def _headers(self, content_type, size=None):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        if size is not None:
            self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; "
                         "connect-src 'self'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()

    def _events(self):
        self._headers("text/event-stream; charset=utf-8")
        self.wfile.write(b"retry: 1000\n\n")
        revision = -1
        while True:
            revision, state, closed = self.server.output.wait_snapshot(self.server, revision)
            if closed:
                return
            if state is None:
                self.wfile.write(b": heartbeat\n\n")
            else:
                data = json.dumps(state, ensure_ascii=False, separators=(",", ":")).encode()
                self.wfile.write(b"event: snapshot\ndata: " + data + b"\n\n")
