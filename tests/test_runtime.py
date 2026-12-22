"""Managed startup, local backend routing, assets and recovery."""
import hashlib
import io
import zipfile
from dataclasses import replace
from threading import Event
from unittest.mock import Mock, patch

import pytest

from livetranslate.asr.local_settings import CRISPASR_PACKAGES
from livetranslate.translation.local.catalog import LLAMA_PACKAGES
from livetranslate.translation.local.downloads import download_asset


def download(payload, asset, directory):
    response = Mock(status_code=200, headers={"Content-Length": str(len(payload))})
    response.iter_bytes.return_value = iter([payload])
    context = Mock()
    context.__enter__ = Mock(return_value=response)
    context.__exit__ = Mock(return_value=False)
    with patch("httpx.stream", return_value=context):
        download_asset(asset, directory, Event(), Mock(), Mock())


@pytest.mark.parametrize("asset", [CRISPASR_PACKAGES[0], LLAMA_PACKAGES[0]])
def test_verified_zip_installs_engine_and_dll(tmp_path, asset):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as z:
        z.writestr("runtime/" + asset.runtime_executable, b"new executable")
        z.writestr("runtime/ggml.dll", b"new dll")
    payload = data.getvalue()
    asset = replace(asset, sha256=hashlib.sha256(payload).hexdigest())
    (tmp_path / asset.runtime_executable).write_bytes(b"old executable")
    download(payload, asset, tmp_path)
    assert (tmp_path / asset.runtime_executable).read_bytes() == b"new executable"
    assert (tmp_path / "ggml.dll").read_bytes() == b"new dll"
    assert not (tmp_path / asset.filename).exists()


def test_invalid_archive_checksum_preserves_existing_runtime(tmp_path):
    asset = CRISPASR_PACKAGES[0]
    exe = tmp_path / asset.runtime_executable
    exe.write_bytes(b"existing executable")
    with pytest.raises(ValueError, match="checksum mismatch"):
        download(b"tampered", asset, tmp_path)
    assert exe.read_bytes() == b"existing executable"
    assert not (tmp_path / asset.filename).exists()


def test_local_backends_launch_and_route_requests_from_any_working_directory(tmp_path, monkeypatch):
    from pathlib import Path
    from livetranslate import launcher, paths
    from livetranslate.config.snapshot import GatewaySettings
    from livetranslate.config.defaults import PLAMO_PROFILE, HYMT_PROFILE
    from livetranslate.translation.local.catalog import PLAMO_MODEL, PLAMO_8B_MODEL, HYMT_18B_MODELS, HYMT_7B_MODELS
    from livetranslate.translation.local.config import LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV, local_model_config, server_command

    monkeypatch.setenv(HYMT_GATEWAY_PORT_ENV, "8766")
    root = tmp_path / "Portable app 字幕"
    root.mkdir()
    monkeypatch.setattr(paths, "APP_DIR", root)
    monkeypatch.chdir(tmp_path)
    # One representative per independent sampling group, not every quantization.
    model_options = {PLAMO_MODEL: {"temperature": .2}, PLAMO_8B_MODEL: {"temperature": .3},
                     "Hy-MT3-1.8B": {"temperature": .4}, "Hy-MT3-7B": {"temperature": .5}}
    for model, expected in [(PLAMO_MODEL, .2), (PLAMO_8B_MODEL, .3),
                            (HYMT_18B_MODELS[0], .4), (HYMT_7B_MODELS[0], .5)]:
        is_plamo = model in (PLAMO_MODEL, PLAMO_8B_MODEL)
        settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {
            "model": model, "context_turns": 7, "port": 8765, "host": "0.0.0.0", "llama_path": "engine",
            "model_path": "models", "model_options": model_options, "n_predict": 512,
        }}
        command = server_command(settings)
        active = local_model_config(settings)
        assert Path(command[0]) == root / "engine" / "llama-server.exe"
        assert Path(command[2]) == root / "models" / model
        assert command[command.index("--host") + 1] == "127.0.0.1"
        assert command[command.index("--temp") + 1] == str(expected)
        assert active["shared_source_history"] is True and active["context_turns"] == 7
        assert active["prompt_profile"] == ("plamo3" if is_plamo else "hymt3")
        assert active["overrides"] == {"temperature": expected, "max_tokens": 512}
        assert active["api_base"] == f"http://127.0.0.1:{8765 if is_plamo else 8766}/translate"
        assert ("--jinja" in command) == is_plamo
        if not is_plamo:
            assert command[command.index("--override-kv") + 1] == "tokenizer.ggml.add_bos_token=bool:false"

    # Hy-MT3 keeps its configured raw llama-server endpoint; only the GUI
    # receives the separately reserved translation gateway address.
    original = server_command(settings)
    hymt_gateway = launcher._prepare_hymt_gateway(original, GatewaySettings.from_settings(settings, HYMT_PROFILE))
    try:
        assert hymt_gateway.service.backend_port == 8765
        assert hymt_gateway.server_port != 8765
        assert original == server_command(settings)
        assert hymt_gateway.service.temperature == .5
        assert hymt_gateway.service.max_tokens == 512
        monkeypatch.setenv(HYMT_GATEWAY_PORT_ENV, str(hymt_gateway.server_port))
        assert local_model_config(settings)["api_base"] == f"http://127.0.0.1:{hymt_gateway.server_port}/translate"
    finally:
        hymt_gateway.server_close()

    # PLaMo's public gateway and private llama-server must never share a port.
    settings[LOCAL_BACKEND].update(model=PLAMO_MODEL, port=0)
    command, gateway = launcher._prepare_plamo_gateway(server_command(settings), GatewaySettings.from_settings(settings, PLAMO_PROFILE))
    try:
        assert command[command.index("--host") + 1] == "127.0.0.1"
        assert int(command[command.index("--port") + 1]) != gateway.server_port
        assert command[command.index("--alias") + 1] == PLAMO_MODEL
        assert command[command.index("--override-kv") + 1] == "tokenizer.ggml.add_bos_token=bool:false"
    finally:
        gateway.server_close()


def test_launcher_recovers_missing_glossary_index(tmp_path, monkeypatch):
    import json
    from livetranslate import launcher
    from livetranslate.translation import glossary
    from livetranslate.translation.local.catalog import PLAMO_MODEL
    from livetranslate.translation.local.config import LOCAL_BACKEND

    source, index = tmp_path / "terms.txt", tmp_path / "glossary_index.json"
    settings = tmp_path / "settings.json"
    source.write_text("a,b\n", encoding="utf-8")
    local = {"model": PLAMO_MODEL, "glossary_path": str(source)}
    assert glossary.prepare_glossary_settings(local, {}, index) is None
    settings.write_text(json.dumps({LOCAL_BACKEND: local}), encoding="utf-8")
    index.unlink()
    monkeypatch.setattr(launcher, "SETTINGS_FILE", settings)
    monkeypatch.setattr(launcher, "GLOSSARY_INDEX_FILE", index)
    recovered = launcher._prepare_committed_local({LOCAL_BACKEND: local})
    new = json.loads(settings.read_text(encoding="utf-8"))[LOCAL_BACKEND]
    assert recovered[LOCAL_BACKEND] == new
    assert new["glossary_revision"] != local["glossary_revision"]
    assert glossary.GlossaryIndex.load(index, new["glossary_revision"]).match("a") == [{"source": "a", "target": "b"}]
    with patch.object(glossary.GlossaryIndex, "compile", side_effect=AssertionError("unexpected recompile")):
        launcher._prepare_committed_local(recovered)
    assert json.loads(settings.read_text(encoding="utf-8"))[LOCAL_BACKEND] == new

    # Hy-MT3 uses the same glossary recovery logic.
    from livetranslate.translation.local.catalog import HYMT_18B_MODELS
    new.update(model=HYMT_18B_MODELS[0], context_turns=6)
    settings.write_text(json.dumps({LOCAL_BACKEND: new}), encoding="utf-8")
    launcher._prepare_committed_local({LOCAL_BACKEND: new})


def test_hymt_gateway_lifecycle_is_managed_across_restart(monkeypatch, tmp_path):
    from livetranslate import launcher
    from livetranslate.config.ipc import request, PORT_ENV, TOKEN_ENV
    from livetranslate.translation.local.catalog import HYMT_18B_MODELS
    from livetranslate.translation.local.config import LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV
    import json

    saved = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {
        "model": HYMT_18B_MODELS[0], "port": 8765, "context_turns": 2}}
    path = tmp_path / "settings.json"
    path.write_text(json.dumps(saved))
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    loader = Mock(wraps=launcher._load_saved_settings)
    monkeypatch.setattr(launcher, "_load_saved_settings", loader)
    monkeypatch.setattr(launcher, "DATA_DIR", tmp_path)
    legacy = tmp_path / "source_history.txt"
    legacy.write_text("old private source")
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    real_prepare = launcher._prepare_hymt_gateway
    gateways = []

    def prepare(*args):
        server = real_prepare(*args)
        gateways.append(server)
        return server

    monkeypatch.setattr(launcher, "_prepare_hymt_gateway", prepare)
    boots = []

    def spawn(*args, **kwargs):
        env = kwargs["env"]
        def call(action, **fields):
            return request(env[PORT_ENV], env[TOKEN_ENV], action, **fields)
        boot = call("bootstrap")
        boots.append(boot["saved"])
        gateway = gateways[-1]
        assert gateway.server_port == int(env[HYMT_GATEWAY_PORT_ENV])
        app = Mock()
        store = gateway.service.history_store
        assert store.snapshot() == ()
        if len(boots) == 1:
            assert not legacy.exists()
            from livetranslate.translation.translator import Translator, HYMT_PROFILE
            monkeypatch.setenv(PORT_ENV, env[PORT_ENV])
            monkeypatch.setenv(TOKEN_ENV, env[TOKEN_ENV])
            translator = Translator("http://localhost/translate", "", "test", prompt_profile=HYMT_PROFILE)
            assert translator.record_source("one", 1) == "one"
            # Simulate losing the acknowledgement after the real IPC server records.
            from livetranslate.translation import translator as translator_module
            original_request = translator_module.managed_request
            tries = []
            def lose_first_ack(action, **fields):
                reply = original_request(action, **fields)
                tries.append(fields.copy())
                if len(tries) == 1:
                    raise OSError("lost ACK")
                return reply
            with patch.object(translator_module, "managed_request", lose_first_ack):
                assert translator.record_source("two", 2) == "two"
            assert tries == [{"segment_id": 2, "text": "two"}] * 2
            assert call("history_record", segment_id=2, text="two")["segment_id"] == 2
            assert store.get_context("two", 2) == "one"
            with pytest.raises(OSError):
                request(env[PORT_ENV], "wrong-token", "history_record", segment_id=3, text="bad")
            assert store.snapshot() == ("one", "two")
            translator.clear_shared_history()
            assert store.snapshot() == ()
            translator.record_source("three", 3)
            assert store.snapshot() == ("three",)

            # Prove restart and runtime updates don't reread the file.
            path.unlink()
            hot = {**saved, "timeout": 7, LOCAL_BACKEND: {**saved[LOCAL_BACKEND], "context_turns": 0}}
            assert call("commit", saved=hot, restart=False, revision=1)["revision"] == 1
            assert gateway.service._settings.get().context_turns == 0
            assert gateway.service._settings.get().timeout == 7
            # Repeated ACK after a lost reply is idempotent.
            assert call("commit", saved=hot, restart=False, revision=1)["revision"] == 1
            next_saved = {**hot, LOCAL_BACKEND: {**hot[LOCAL_BACKEND], "port": 8766, "context_turns": 5}}
            call("commit", saved=next_saved, restart=True, revision=2)
            assert gateway.service._settings.get().context_turns == 0
            app.wait.return_value = launcher.RESTART_EXIT_CODE
        else:
            assert boot["saved"][LOCAL_BACKEND]["port"] == 8766
            assert gateway.service._settings.get().context_turns == 5
            app.wait.return_value = 0
        return app

    monkeypatch.setattr(launcher.subprocess, "Popen", spawn)
    assert launcher._launch(None) == 0
    loader.assert_called_once_with(path)
    assert not legacy.exists()
    assert len(gateways) == len(boots) == 2
    assert all(server.socket.fileno() == -1 for server in gateways)


def test_terminal_handoff_reads_once_and_authenticates_bootstrap(tmp_path, monkeypatch):
    from livetranslate import launcher
    from livetranslate.config.ipc import request
    from livetranslate.translation.local.config import LOCAL_BACKEND
    from threading import Thread
    import json

    path = tmp_path / "settings.json"
    saved = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {"context_turns": 4}}
    path.write_text(json.dumps(saved))
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    loader = Mock(wraps=launcher._load_saved_settings)
    monkeypatch.setattr(launcher, "_load_saved_settings", loader)
    monkeypatch.setattr(launcher.shutil, "which", lambda _: "wt.exe")
    results = []

    def terminal_call(argv):
        port = int(argv[argv.index("--bootstrap-port") + 1])
        token = argv[argv.index("--bootstrap-token") + 1]
        path.unlink()
        def child():
            with pytest.raises(OSError):
                request(port, "wrong-token", "bootstrap")
            results.append(request(port, token, "bootstrap")["saved"])
        worker = Thread(target=child)
        worker.start()
        threads.append(worker)
        return 0

    threads = []
    monkeypatch.setattr(launcher.subprocess, "call", terminal_call)
    assert launcher._launch(None) == 0
    threads[0].join(5)
    assert results == [saved]
    loader.assert_called_once_with(path)


def test_startup_trace_across_processes_and_failure(tmp_path, monkeypatch, capsys):
    import os
    import subprocess
    import sys
    import time
    from livetranslate.startup import StartupTrace, REQUIRED, ORIGIN_ENV
    from livetranslate.launcher import SettingsCoordinator
    from livetranslate.config.ipc import SettingsChannel, request

    origin = time.perf_counter_ns()
    trace = StartupTrace(origin, local_model=True)
    coordinator = SettingsCoordinator({"saved": {}, "exists": True}, trace=trace)
    with SettingsChannel(coordinator.dispatch) as channel:
        env = {**os.environ, **channel.environment(), ORIGIN_ENV: str(origin)}
        subprocess.run([sys.executable, "-c",
                        'from livetranslate.startup import mark; mark("GUI ready")'],
                       env=env, check=True, timeout=10)
        assert trace.events["GUI ready"] >= origin
        first_timestamp = trace.events["GUI ready"] - 1
        request(channel.port, channel.token, "startup_events", events=[
            ("GUI ready", first_timestamp),
            ("Pipeline start returned", time.perf_counter_ns()),
        ])
        assert trace.events["GUI ready"] == first_timestamp
        for name in REQUIRED:
            if name != "GUI ready":
                trace.mark(name)
        assert not trace.ready.is_set()
        assert not request(channel.port, channel.token, "startup_status")["translation_ready"]
        request(channel.port, channel.token, "startup_event",
                event="llama.cpp model ready", at_ns=time.perf_counter_ns())
        assert trace.ready.is_set()
        assert trace.translation_ready.is_set()
        report = capsys.readouterr().out
        assert "Full pipeline ready" in report
        assert "Pipeline start returned" in report
        trace.finish()
        assert not capsys.readouterr().out

    failed = StartupTrace(time.perf_counter_ns(), local_model=True)
    failed.mark("FAILED: llama.cpp model missing")
    for name in REQUIRED:
        failed.mark(name)
    failed.finish()
    assert failed.translation_failed.is_set() and not failed.ready.is_set()
    assert "Full pipeline not ready" in capsys.readouterr().out


def test_llama_health_loading_then_ready_and_exit():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread
    from livetranslate.terminal_tabs import _wait_server_ready

    calls = []
    class Health(BaseHTTPRequestHandler):
        def do_GET(self):
            assert self.path == "/health"
            calls.append(self.path)
            self.send_response(503 if len(calls) == 1 else 200)
            self.end_headers()
            self.wfile.write(b'{"status":"loading model"}' if len(calls) == 1 else b'{"status":"ok"}')
        def log_message(self, *_):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Health)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        process = Mock()
        process.poll.return_value = None
        events = []
        _wait_server_ready(process, server.server_port, Event(), events.append, timeout=2)
        assert len(calls) == 2 and events == ["llama.cpp model ready"]
        process.poll.return_value = 1
        _wait_server_ready(process, server.server_port, Event(), events.append, timeout=2)
        assert events[-1].startswith("FAILED: llama.cpp")
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def test_translation_readiness_mirrors_supervisor_event(monkeypatch):
    from livetranslate.startup import TranslationReadiness
    status = {"translation_ready": False, "translation_failed": False}
    monkeypatch.setattr("livetranslate.startup.managed_request", lambda *_: dict(status))
    readiness = TranslationReadiness(required=True)
    try:
        assert not readiness.ready.is_set()
        status["translation_ready"] = True
        assert readiness.ready.wait(2)
        assert readiness.wait()
    finally:
        readiness.close()
    status.update(translation_ready=False, translation_failed=True)
    failure = TranslationReadiness(required=True)
    assert failure.failed.wait(2)
    assert not failure.wait()
    failure.close()
