"""Exercise the actual loopback transport. Use a simulated shell on the client side."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from queue import Queue
import socket
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate.asr import native
from livetranslate.config import settings as store
from livetranslate.assets import VAD_DEFAULT
from livetranslate.config.defaults import ASR_DEFAULT, STARTUP_CONFIG
from livetranslate.config.first_run import Hardware
from livetranslate.desktop import editor, host, runtime, setup
from livetranslate.launch_entry import RESTART_EXIT_CODE


class _Peer:
    """Protocol as seen by Tauri, independent of the host's parser/serializer."""
    def __init__(self, stream):
        self.stream = stream

    def send(self, key, method, **params):
        frame = {"id": key, "method": method, "params": params}
        self.stream.write((json.dumps(frame) + "\n").encode())
        self.stream.flush()

    def read(self):
        return json.loads(self.stream.readline())

    def until_reply(self, key):
        events = []
        while True:
            msg = self.read()
            if "id" in msg:
                assert msg["id"] == key
                return msg, events
            events.append(msg)


@contextmanager
def _connected(monkeypatch, tmp_path, desktop, app, *, first_run=False, exit_code=0):
    """Run Desktop.run including cleanup. Only Popen is replaced by a test peer."""
    exe = tmp_path / "desktop.exe"
    exe.touch()
    monkeypatch.setattr(host, "UI_EXE", exe)
    monkeypatch.setenv("LIVETRANSLATE_SETTINGS_TOKEN", "supervisor-only")
    child = Mock(returncode=0)
    child.poll.return_value = None
    child.wait.return_value = 0
    launch = Queue()

    def start(command, *, cwd, env):
        assert command == [str(exe)]
        launch.put((env, threading.get_ident()))
        return child

    monkeypatch.setattr(host.subprocess, "Popen", start)
    with ThreadPoolExecutor(1) as pool:
        done = pool.submit(desktop.run, app, first_run)
        try:
            env, thread_id = launch.get(timeout=5)
            assert "LIVETRANSLATE_SETTINGS_TOKEN" not in env
            assert env["LIVETRANSLATE_SETUP"] == str(int(first_run))
            address = ("127.0.0.1", int(env["LIVETRANSLATE_PORT"]))
            # One failed handshake must not consume the legitimate shell's slot.
            with socket.create_connection(address, timeout=5) as invalid:
                invalid.sendall(b'{"token":"wrong"}\n')
                assert invalid.recv(1) == b""
            with socket.create_connection(address, timeout=5) as client, client.makefile("rwb") as stream:
                client.sendall((json.dumps({"token": env["LIVETRANSLATE_TOKEN"]}) + "\n").encode())
                yield _Peer(stream), thread_id
            assert done.result(timeout=5) == exit_code
            assert desktop.out.closed
            child.wait.assert_called_once()
            child.kill.assert_not_called()
        finally:
            child.poll.return_value = 0


def test_font_discovery_only_for_settings_or_custom_setup(monkeypatch):
    probe = Mock(return_value=["Segoe UI"])
    monkeypatch.setattr(editor, "fonts", probe)
    desktop = host.Desktop()
    desktop.runtime = setup.Setup()
    desktop.runtime.config_status = Mock(return_value={})
    desktop.setup = False
    for view in ("main", "settings"):
        desktop.dispatch(view, "bootstrap", {})
    for view in ("main", "subtitle"):
        with pytest.raises(ValueError):
            desktop.dispatch(view, "fonts", {})
    probe.assert_not_called()
    assert desktop.dispatch("settings", "fonts", {}) == ["Segoe UI"]
    desktop.setup = True
    desktop.dispatch("main", "bootstrap", {})
    probe.assert_called_once_with()
    assert desktop.dispatch("main", "fonts", {}) == ["Segoe UI"]
    assert probe.call_count == 2


def test_loopback_routes_settings_and_redacts_overlay_events(monkeypatch, tmp_path):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    desktop = host.Desktop()
    model = {"name": "Test API", "model": "local", "api_base": "http://127.0.0.1/v1",
             "api_key": "test-private-value", "proxy": "test-private-proxy"}
    monkeypatch.setattr(runtime, "managed_request", lambda action, **kw: {"revision": kw["revision"]})
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), {"models": [model]},
                          None, None, Mock(), desktop.emit)
    started = []
    app.start = lambda: started.append(threading.get_ident())
    app.close = Mock(wraps=app.close)
    with _connected(monkeypatch, tmp_path, desktop, app) as (peer, owner):
        peer.send("main-1", "bootstrap")
        peer.send("settings-1", "bootstrap")
        replies = {msg["id"]: msg["result"] for msg in (peer.read(), peer.read())}
        assert replies["main-1"]["settings"]["models"] == [{"name": "Test API", "model": "local"}]
        assert "test-private" not in json.dumps(replies["main-1"])
        assert replies["settings-1"]["settings"]["models"] == [model]
        assert replies["main-1"]["meta"]["haasModel"] == replies["settings-1"]["meta"]["haasModel"]
        for view in replies.values():
            assert view["meta"]["vadModel"] == VAD_DEFAULT
            assert "vad_model" not in view["settings"]["crispasr_local"]
        assert "assets" not in replies["main-1"]["meta"]
        assert replies["settings-1"]["meta"]["assets"]["asr"]
        for key in ("main-2", "main-3"):
            peer.send(key, "ready")
            assert peer.read() == {"id": key, "result": True}
        # Startup trace collection belongs to the GUI host's thread.
        assert started == [owner]

        peer.send("main-4", "patch", changes={"target_language": "zh-hant"})
        reply, events = peer.until_reply("main-4")
        assert len(events) == 1 and events[0]["event"] == "settings"
        assert reply["result"] == {"restart": False}
        assert events[0]["data"]["models"] == [{"name": "Test API", "model": "local"}]
        assert events[0]["data"]["target_language"] == "zh-hant"
        assert "test-private" not in json.dumps([reply, events])
        assert json.loads(path.read_text(encoding="utf-8"))["models"] == [model]

        caption = {"id": 1, "text": "おはよう", "translations": {"": "早安"}}
        desktop.emit("subtitle", caption)
        assert peer.read() == {"event": "subtitle", "data": caption}
        peer.send("subtitle-1", "subtitleState")
        state = peer.read()
        assert state["id"] == "subtitle-1" and state["result"]["last"] == caption
        assert "test-private" not in json.dumps(state)
        desktop.emit("clear", {})
        assert peer.read()["event"] == "clear"
        peer.send("subtitle-2", "subtitleState")
        assert peer.read()["result"]["last"] is None
        peer.send("main-5", "unsupported")
        assert peer.read()["error"]
    app.close.assert_called_once()


def test_first_run_can_cancel_failed_download_then_retry_over_tcp(monkeypatch, tmp_path):
    path = tmp_path / "user_settings.json"
    for module in (setup, store):
        monkeypatch.setattr(module, "SETTINGS_FILE", path)
    monkeypatch.setattr(setup, "detect_hardware", lambda: Hardware((13, 2), 8192, "Test GPU"))
    from livetranslate.config import first_run
    from livetranslate.desktop import quick_setup
    for key in ("CRISPASR_DIR", "LLAMA_DIR", "MODEL_DIR"):
        monkeypatch.setattr(first_run, key, tmp_path / key)
    monkeypatch.setattr(quick_setup, "_candidates", lambda *_: ())
    calls = []
    runtime_probe = Mock(side_effect=AssertionError("No runtime candidate present"))
    monkeypatch.setattr(editor, "_probe", runtime_probe)

    def transfer(asset, directory, cancelled, progress, installing=None):
        calls.append(asset.filename)
        assert not cancelled.is_set()
        progress(5)
        progress(5)
        if len(calls) == 1:
            assert cancelled.wait(5)
            raise editor.DownloadCancelled()
        if len(calls) == 2:
            raise OSError("staging failed")
        progress(100)
        if installing:
            installing()

    monkeypatch.setattr(quick_setup, "download_model", transfer)
    monkeypatch.setattr(quick_setup, "prepare_download", transfer)
    monkeypatch.setattr(quick_setup, "install_prepared", lambda a, d, c, install, **kw: install())
    desktop = host.Desktop()
    app = setup.Setup()
    with _connected(monkeypatch, tmp_path, desktop, app, first_run=True,
                    exit_code=RESTART_EXIT_CODE) as (peer, _):
        peer.send("main-1", "detect")
        hardware = peer.read()["result"]
        assert hardware["cudaWarning"] and hardware["cuda"] == "13.2"
        peer.send("main-2", "install", mode="multilingual", parallel=1)
        assert peer.read()["data"]["percent"] == -1
        assert peer.read()["data"]["items"][0]["phase"] == "queued"
        assert peer.read()["data"]["items"][0]["percent"] == -1
        assert peer.read()["data"]["items"][0]["percent"] == 5
        peer.send("main-3", "cancel")
        replies = {msg["id"]: msg["result"] for msg in (peer.read(), peer.read())}
        assert replies == {"main-2": {"restart": False, "cancelled": True}, "main-3": True}
        assert not app.saved and not path.exists()
        peer.send("main-4", "install", mode="multilingual", parallel=1)
        failed, events = peer.until_reply("main-4")
        assert "staging failed" in failed["error"]
        assert [event["data"]["items"][0]["percent"] for event in events[2:]] == [-1, 5]
        assert not app.saved and not path.exists()
        peer.send("main-5", "install", mode="multilingual", parallel=1)
        result, events = peer.until_reply("main-5")
        assert result["result"] == {"restart": True} and app.saved
        runtime_probe.assert_not_called()
        assert sum(any(row["phase"] == "installing" for row in event["data"].get("items", []))
                   for event in events) == 3
        assert [row["phase"] for row in events[-1]["data"]["items"]] == ["done"] * 7
        assert calls[:3] == ["crispasr-windows-x86_64-cuda13.zip"] * 3
        assert "cuda-13.5" in calls[3]
        assert calls[4] == "cudart-llama-bin-win-cuda-13.5-x64.zip"
        assert len(calls) == 9
        settings = json.loads(path.read_text(encoding="utf-8"))
        assert settings["crispasr_local"]["asr_model"] == ASR_DEFAULT
        assert settings["translation_backend"] == "llama_cpp_local"
        assert not desktop.started
        peer.send("main-6", "install", mode="multilingual", parallel=1)
        assert peer.read()["error"]
        assert len(calls) == 9


def test_native_restart_request_exits_managed_host_without_renderer_reply(monkeypatch, tmp_path):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    saved = {"translation_backend": "openai_compatible"}
    path.write_text(json.dumps(saved), encoding="utf-8")
    before = path.read_bytes()
    desktop = host.Desktop()
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), saved,
                          None, None, Mock(), desktop.emit)
    app._pipeline = Mock()
    ack = Mock(side_effect=AssertionError("Manual restart must not write settings"))
    monkeypatch.setattr(runtime, "managed_request", ack)
    with _connected(monkeypatch, tmp_path, desktop, app, exit_code=RESTART_EXIT_CODE) as (peer, _):
        peer.send("main-native-restart", "restart")
        # The native shell can close immediately on this trusted event. It
        # need not wait for the reserved RPC reply or any renderer callback.
        assert peer.read() == {"event": "restart", "data": {}}
    assert path.read_bytes() == before
    ack.assert_not_called()
    app._pipeline.stop.assert_called_once()


def test_runtime_packages_cannot_use_the_model_download_method(tmp_path):
    desktop = host.Desktop()
    desktop.setup = False
    desktop.runtime = Mock(spec=runtime.Runtime)
    package = next(iter(editor.ASSETS["crispasr"]))
    with pytest.raises(ValueError, match="runtime installer"):
        desktop.dispatch("settings", "download", {"group": "crispasr", "key": package, "directory": str(tmp_path)})
    with pytest.raises(ValueError, match="runtime group"):
        desktop.dispatch("settings", "runtimeInstall", {"group": "vad", "key": VAD_DEFAULT})
    desktop.runtime.prepare_runtime_update.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_validation_checks_dll_model_paths_versions_and_api_bypass(monkeypatch, tmp_path):
    settings = setup.Setup().settings()
    folder = tmp_path / "模型 目錄"
    folder.mkdir()
    asr = settings["crispasr_local"]
    local = settings["llama_cpp_local"]
    asr.update(crispasr_path=str(folder), model_path=str(folder))
    local.update(llama_path=str(folder), model_path=str(folder))
    assert all(not status["ready"] for status in editor.validate(settings).values())
    for name in (editor.CRISPASR_EXECUTABLE, editor.LLAMA_EXECUTABLE,
                 editor.LLAMA_SERVER_EXECUTABLE, *native.REQUIRED_DLLS):
        (folder / name).touch()
    for group, key in (("asr", asr["asr_model"]), ("vad", VAD_DEFAULT), ("translation", local["model"])):
        item = editor.ASSETS[group][key]
        assets = item if isinstance(item, tuple) else (item,)
        verified = tuple(replace(asset, sha256=hashlib.sha256(asset.filename.encode()).hexdigest())
                         for asset in assets)
        monkeypatch.setitem(editor.ASSETS[group], key, verified if isinstance(item, tuple) else verified[0])
        for asset in verified:
            (folder / asset.filename).write_bytes(asset.filename.encode())
    versions = {editor.CRISPASR_EXECUTABLE: "version : 0.8.61", editor.LLAMA_EXECUTABLE: "build b13141"}

    def probe(argv, **options):
        assert argv[1:] == ["--version"] and Path(argv[0]).parent == folder
        assert options["timeout"] > 0 and options["cwd"] == folder
        return SimpleNamespace(stdout=versions[Path(argv[0]).name])

    monkeypatch.setattr(editor.subprocess, "run", probe)
    assert all(status["ready"] for status in editor.validate(settings).values())
    assert editor.validate(settings, "crispasr")["crispasr"]["ready"]
    euphon = folder / editor.ASSETS["vad"][VAD_DEFAULT][1].filename
    euphon.write_bytes(b"GGUF" + bytes(48))
    status = editor.validate(settings, "vad")["vad"]
    assert not status["ready"] and "message" not in status
    assert status["messageKey"] == "local_model_invalid"
    assert status["messageValues"]["filename"] == euphon.name
    euphon.unlink()
    status = editor.validate(settings, "vad")["vad"]
    assert not status["ready"] and status["messageKey"] == "local_model_missing"
    assert status["messageValues"]["filename"] == euphon.name
    downloads = editor.Downloads(lambda *_: None)
    transferred = []
    def transfer(asset, directory, *callbacks):
        transferred.append(asset.filename)
        (directory / asset.filename).write_bytes(asset.filename.encode())
    monkeypatch.setattr(editor, "download_model", transfer)
    assert downloads.asset("vad", VAD_DEFAULT, str(folder))
    assert transferred == [asset.filename for asset in editor.ASSETS["vad"][VAD_DEFAULT]]
    assert editor.validate(settings, "vad")["vad"]["ready"]
    package = next(iter(editor.ASSETS["crispasr"]))
    def prepare(asset, directory, cancelled, progress):
        transferred.append(asset.filename)
    monkeypatch.setattr(editor, "prepare_download", prepare)
    publish = Mock()
    monkeypatch.setattr(editor, "install_prepared", publish)
    assert downloads.runtime("crispasr", package, str(folder))
    assert transferred[-1] == package
    assert publish.call_args.args[0][0].filename == package
    versions[editor.CRISPASR_EXECUTABLE] = "version : 0.7.0"
    assert not editor.validate(settings, "crispasr")["crispasr"]["ready"]
    versions[editor.CRISPASR_EXECUTABLE] = "version : 0.8.61"
    (folder / native.REQUIRED_DLLS[0]).unlink()
    assert not editor.validate(settings, "crispasr")["crispasr"]["ready"]
    (folder / editor.LLAMA_SERVER_EXECUTABLE).unlink()
    assert not editor.validate(settings, "llama")["llama"]["ready"]
    settings["translation_backend"] = "openai_compatible"
    assert set(editor.validate(settings)) == {"crispasr", "asr", "vad"}


def test_subtitle_state_uses_periodic_timing_and_only_committed_images(tmp_path):
    settings = setup.Setup().settings()
    settings["crispasr_local"]["periodic_asr"] = True
    image = tmp_path / "caption.png"
    image.write_bytes(b"fixture")
    with pytest.raises(ValueError):
        editor.background(settings, str(image))
    settings["subtitle_mode"]["lines"] = [{"type": "original", "bg_image": str(image)}]
    draft = editor.subtitle_config(settings["subtitle_mode"])
    assert draft["min_display_ms_short"] > 0
    assert "font_size" not in settings["subtitle_mode"]["lines"][0]
    cfg = editor.subtitle_state(settings)
    assert draft["lines"] == cfg["lines"]
    assert cfg["lines"][0]["font_size"] > 0
    assert all(cfg[f"min_display_ms_{key}"] == 0 for key in ("short", "medium", "long"))
    assert settings["subtitle_mode"]["min_display_ms_short"] > 0
    assert editor.background(settings, str(image)).startswith("data:image/png;base64,")


def test_slow_consumer_coalesces_meters_without_losing_messages():
    out = host.Outbox()
    for n in range(500):
        out.put({"event": "monitor", "data": {"rms": n}})
        out.put({"event": "log", "data": {"text": "debug"}})
    out.put({"event": "message", "data": {"id": 9}})
    out.put({"event": "translation", "data": {"id": 9}})
    assert len(out.queue) < 500
    assert [msg["data"]["rms"] for msg in out.queue if msg.get("event") == "monitor"] == [499]
    assert [msg["event"] for msg in list(out.queue)[-2:]] == ["message", "translation"]


def test_disconnected_renderer_stops_writer_with_pending_messages():
    out = host.Outbox()
    out.put({"event": "message", "data": {"id": 1}})
    out.put({"event": "translation", "data": {"id": 1}})
    peer = Mock()
    peer.sendall.side_effect = ConnectionResetError()
    peer.shutdown.side_effect = OSError("already disconnected")
    out.write(peer)
    assert out.closed
    peer.sendall.assert_called_once()
