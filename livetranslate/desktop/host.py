"""Launch and supervise a local Tauri renderer for one Python generation.

The public translation gateway is never used for UI commands. One authenticated
loopback stream carries requests/replies and ordered events. The socket writer
is isolated from audio, inference and logging callbacks.
"""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import json
import logging
import os
import secrets
import socket
import subprocess
from threading import BoundedSemaphore, Condition, Lock, Thread
import time

from livetranslate import i18n
from livetranslate.config.defaults import OBS_DEFAULT_PORT, OVERLAY_DEFAULTS
from livetranslate.desktop import editor
from livetranslate.desktop.metadata import metadata
from livetranslate.desktop.obs import OBSOutput
from livetranslate.paths import APP_DIR
from livetranslate.startup import gui_step

log = logging.getLogger("LiveTranslate.Desktop")
MAX_FRAME = 16 * 1024 * 1024
UI_EXE = APP_DIR / "tools" / "livetranslate-ui.exe"


def _read(stream, limit=MAX_FRAME):
    line = stream.readline(limit + 1)
    if not line:
        raise EOFError
    if not line.endswith(b"\n") or len(line) > limit:
        raise ValueError("Invalid desktop frame")
    value = json.loads(line)
    if not isinstance(value, dict):
        raise ValueError("Expected JSON object")
    return value


def _connect(listener, child, token):
    listener.settimeout(.4)
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        if child.poll() is not None:
            raise OSError(f"Desktop process exited ({child.returncode}). Check WebView2 installation.")
        try:
            client, _ = listener.accept()
        except socket.timeout:
            continue
        client.settimeout(2)
        stream = client.makefile("rb")
        try:
            peer = _read(stream, 512).get("token")
            if isinstance(peer, str) and secrets.compare_digest(token, peer):
                client.settimeout(None)
                client.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                return client, stream
        except (EOFError, ValueError, OSError, TypeError):
            pass
        stream.close()
        client.close()
    raise TimeoutError("Desktop UI did not connect within 45 s")


def _public(settings):
    """Only the editor's own bootstrap needs API credentials."""
    return {**settings, "models": [{k: item[k] for k in ("name", "model", "prompt_profile") if k in item}
                                    for item in settings.get("models", [])]}


class Outbox:
    def __init__(self):
        self.ready = Condition()
        self.queue = deque()
        self.closed = False
        self.meter = None

    def put(self, msg):
        kind = msg.get("event")
        with self.ready:
            if self.closed:
                return
            if kind == "monitor":
                if self.meter is not None:
                    self.meter["data"] = msg["data"]
                    return
                self.meter = msg
            if kind == "log" and len(self.queue) >= 256:
                return  # file and terminal logging are independent
            if len(self.queue) >= 2048:
                self.closed = True  # fail closed on sustained loss of the consumer
            else:
                self.queue.append(msg)
            self.ready.notify()

    def stop(self):
        with self.ready:
            self.closed = True
            self.ready.notify_all()

    def write(self, client):
        try:
            while True:
                with self.ready:
                    self.ready.wait_for(lambda: self.closed or self.queue)
                    if self.closed:
                        return
                    msg = self.queue.popleft()
                    if msg is self.meter:
                        self.meter = None
                data = json.dumps(msg, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
                if len(data) >= MAX_FRAME:
                    if "id" not in msg:
                        continue
                    data = json.dumps({"id": msg["id"], "error": "Desktop response exceeds limit"}).encode()
                client.sendall(data + b"\n")
        except (ConnectionError, OSError):
            pass
        finally:
            self.stop()
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


class Desktop:
    def __init__(self):
        self.out = Outbox()
        self.downloads = editor.Downloads(self.emit)
        self.obs = OBSOutput()
        self.started = False
        self._caption_lock = Lock()
        self._last_message_id = 0
        self._cleared_through = 0
        self._last_caption_id = 0
        self.last_subtitle = None
        self.submitted = BoundedSemaphore(64)

    def emit(self, event, data):
        if event == "settings":
            if self.started:
                # Geometry/autosave commits can refresh styles, but only a
                # new port, re-enabling OBS or explicit retry should rebind.
                self._configure_obs(data, retry=False)
            if not data["subtitle_mode"]["enabled"]:
                with self._caption_lock:
                    self.last_subtitle = None
            data = _public(data)
        elif event in ("message", "subtitle", "clear"):
            # ASR, translation and clear come from different threads. Give
            # OBS, the desktop stream and a freshly opened view the same order.
            with self._caption_lock:
                if event == "message":
                    self._last_message_id = data["id"]
                elif event == "clear":
                    # Captions are first published after translation, possibly
                    # long after their overlay messages were cleared.
                    self._cleared_through = self._last_message_id
                    self.last_subtitle = None
                    self.obs.clear()
                else:
                    if "id" in data:
                        if data["id"] <= max(self._cleared_through, self._last_caption_id):
                            return
                        self._last_caption_id = data["id"]
                    self.last_subtitle = (time.monotonic(), data)
                    self.obs.publish(data)
                self.out.put({"event": event, "data": data})
            return
        self.out.put({"event": event, "data": data})

    def _configure_obs(self, settings, *, retry=True):
        try:
            self.obs.configure(settings, retry=retry)
        except (OSError, RuntimeError) as error:
            port = settings["subtitle_mode"].get("obs_port", OBS_DEFAULT_PORT)
            log.warning("Could not start OBS Browser Source on port %s: %s", port, error)
            url = self.obs.status()["url"]
            message = i18n.t("obs_bind_failed_active" if url else "obs_bind_failed")
            self.emit("warning", {"text": message.format(port=port, url=url)})

    def dispatch(self, view, method, params):
        if view not in {"main", "settings", "subtitle"}:
            raise ValueError("Unknown window")
        if view == "subtitle" and method not in {"subtitleState", "background"}:
            raise ValueError("Unsupported subtitle request")
        if method == "bootstrap":
            settings = self.runtime.settings()
            meta = metadata()
            if self.setup and getattr(self.runtime, "repair", None):
                meta["repair"] = self.runtime.repair
                if getattr(self.runtime, "update_error", None):
                    meta["updateError"] = self.runtime.update_error
            if view == "main" and not self.setup:
                settings = _public(settings)
                meta = {k: meta[k] for k in ("sources", "targets", "plamoTargets", "asrModels", "uiLanguages",
                                              "translationModels", "plamoModels", "folders", "assets")}
            return dict(settings=settings, meta=meta, firstRun=self.setup, overlay=OVERLAY_DEFAULTS,
                        configStatus=None if self.setup else self.runtime.config_status(),
                        strings=i18n._strings, locale=i18n.get_lang())
        if method == "ready" and view == "main":
            if not self.setup and not self.started:
                self.started = True
                self._configure_obs(self.runtime.settings())
                self.runtime.start()
            return True
        if method == "obsStatus":
            return self.obs.status()
        if method == "retryObs" and self.started and view == "settings":
            self._configure_obs(self.runtime.settings())
            return self.obs.status()
        if method == "subtitleState":
            cfg = editor.subtitle_state(self.runtime.settings())
            last = self.last_subtitle
            age = time.monotonic() - last[0] if last else 0
            timeout = cfg.get("auto_hide_timeout", 0)
            return dict(config=cfg, last=last[1] if last and (not timeout or age < timeout) else None,
                        age=age, strings={"drag": i18n.t("subwin_drag_hint")})
        if method == "background":
            return editor.background(self.runtime.settings(), params["path"])
        if method == "clear":
            self.emit("clear", {})
            return True
        if method == "fonts":
            # First-run Custom hosts the settings editor in the main window.
            if view != "settings" and not (self.setup and view == "main"):
                raise ValueError("Only the settings editor can request fonts")
            return editor.fonts()
        if method == "devices":
            from livetranslate.desktop.runtime import devices
            return devices()
        if method == "open":
            return editor.open_path(**params)
        if method == "validate":
            return editor.validate(**params)
        if method in {"download", "runtimeInstall"}:
            group = params["group"]
            if group not in editor.RUNTIME_GROUPS:
                if method != "download":
                    raise ValueError("Only runtime packages support local installation")
                return self.downloads.asset(**params)
            if view != "settings" and not (self.setup and view == "main"):
                raise ValueError("Only Settings can install engine packages")
            handoff = None if self.setup else self.runtime.prepare_runtime_update
            return self.downloads.runtime(group, params.get("key"), params.get("directory", ""),
                                          files=params.get("files"), handoff=handoff)
        if method in {"confirmRuntimeUpdate", "cancelRuntimeUpdate"}:
            if self.setup or view != "settings":
                raise ValueError("Only running Settings can confirm a runtime update")
            result = self.runtime.handle(method, params)
            if isinstance(result, dict) and result.get("settings"):
                result = {**result, "settings": _public(result["settings"])}
            return result
        if method == "cancel":
            self.downloads.cancel()
            return True
        if method == "restart" and (self.setup or view != "main"):
            raise ValueError("Restart is only available in the running overlay")
        if self.setup:
            return self.runtime.handle(method, params, self.downloads)
        if method not in {"patch", "source", "commit", "disableGlossary", "restart"}:
            raise ValueError("Unknown desktop request")
        result = self.runtime.handle(method, params)
        if isinstance(result, dict) and result.get("settings"):
            result = {**result, "settings": _public(result["settings"])}
        return result

    def _reply(self, request):
        key = request["id"]
        try:
            result = self.dispatch(key.split("-", 1)[0], request["method"], request["params"])
            self.out.put({"id": key, "result": result})
        except Exception as exc:
            log.warning("Desktop operation %s failed (%s)", request["method"], type(exc).__name__)
            self.out.put({"id": key, "error": str(exc) or type(exc).__name__})
        finally:
            self.submitted.release()

    def _serve(self, client, stream):
        writer = Thread(target=self.out.write, args=(client,), name="DesktopEvents", daemon=True)
        writer.start()
        # Preserve ordering for all settings changes. Probes and file transfers
        # may take seconds, so keep them out of the command queue.
        with ThreadPoolExecutor(1, "DesktopState") as state, ThreadPoolExecutor(3, "DesktopIO") as io:
            try:
                while True:
                    req = _read(stream)
                    key, method = req.get("id"), req.get("method")
                    if (not isinstance(key, str) or len(key) > 100 or not isinstance(method, str)
                            or not isinstance(req.get("params"), dict)):
                        raise ValueError("Malformed desktop request")
                    if not self.submitted.acquire(blocking=False):
                        self.out.put({"id": key, "error": "Busy"})
                    elif method in {"cancel", "ready"}:
                        self._reply(req)
                    else:
                        pool = io if method in {"validate", "download", "runtimeInstall", "background", "devices", "fonts", "open"} else state
                        pool.submit(self._reply, req)
            except (EOFError, ConnectionError):
                pass
            finally:
                self.out.stop()
                self.downloads.cancel()
                writer.join(timeout=1)

    def run(self, runtime, setup=False):
        self.runtime, self.setup = runtime, setup
        token = secrets.token_urlsafe(32)
        child = None
        try:
            if not UI_EXE.is_file():
                raise FileNotFoundError(f"{UI_EXE} missing. Run build_ui.bat or reinstall the desktop package.")
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
                listener.bind(("127.0.0.1", 0))
                listener.listen(2)
                env = {key: value for key, value in os.environ.items() if not key.startswith("LIVETRANSLATE_")}
                env.update(LIVETRANSLATE_TOKEN=token, LIVETRANSLATE_PORT=str(listener.getsockname()[1]),
                           LIVETRANSLATE_SETUP="1" if setup else "0")
                gui_step("Tauri spawn requested")
                child = subprocess.Popen([str(UI_EXE)], cwd=APP_DIR, env=env)
                client, stream = _connect(listener, child, token)
                gui_step("Tauri IPC connected")
            with client, stream:
                self._serve(client, stream)
        finally:
            self.downloads.cancel()
            self.obs.close()
            if child is not None:
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
            code = runtime.close()
        return code or child.returncode


def run_gui(config, saved, managed, preloaded, translation_readiness, publish_startup_trace, *, glossary_error=None):
    from livetranslate.desktop.runtime import Runtime
    host = Desktop()
    runtime = Runtime(config, saved, managed, preloaded, translation_readiness, publish_startup_trace, host.emit)
    runtime.glossary_error = glossary_error
    return host.run(runtime)
