"""Managed startup, local backend routing, assets and recovery."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import re
import zipfile
from dataclasses import replace
from threading import Event
from unittest.mock import Mock, patch

import pytest

from livetranslate.assets import ASR_MODELS, CRISPASR_PACKAGES, VAD_MODELS, LLAMA_PACKAGES, MODEL_ASSETS
from livetranslate.translation.local.downloads import DownloadCancelled, download_model, verify_model, prepare_download, install_prepared

MODELS = (*ASR_MODELS.values(), *(part for pair in VAD_MODELS.values() for part in pair),
          *MODEL_ASSETS.values())


def download(payload, asset, directory, *, cancelled=None, progress=None, length=None):
    response = Mock(status_code=200, headers={"Content-Length": str(length or len(payload))})
    response.iter_bytes.return_value = iter([payload[:24], payload[24:]])
    context = Mock()
    context.__enter__ = Mock(return_value=response)
    context.__exit__ = Mock(return_value=False)
    with patch("httpx.stream", return_value=context):
        cancel = cancelled or Event()
        if asset.runtime_executable:
            prepare_download(asset, directory, cancel, progress or Mock())
            install_prepared((asset,), directory, cancel, Mock())
        else:
            download_model(asset, directory, cancel, progress or Mock())


def test_every_model_is_pinned_to_a_revision_and_file_digest():
    assert MODELS and len(MODELS) == len({item.sha256 for item in MODELS})
    for item in MODELS:
        assert re.fullmatch(r"[a-f0-9]{64}", item.sha256)
        assert re.search(r"/resolve/[a-f0-9]{40}/" + re.escape(item.filename) + r"\?download=true$", item.url)
        assert item.runtime_executable is None


@pytest.mark.parametrize("digest", ["", "0" * 63, "g" * 64])
def test_missing_or_invalid_checksum_is_rejected(digest):
    with pytest.raises(ValueError, match="SHA-256"):
        replace(MODELS[0], sha256=digest)


@pytest.mark.parametrize("asset", [
    next(item for item in MODELS if item.filename.endswith(suffix))
    for suffix in (".gguf", ".bin")
], ids=lambda item: item.filename)
def test_correct_header_cannot_replace_a_model_without_the_full_checksum(tmp_path, asset):
    header = (b"lmgg" if asset.filename.endswith(".bin") else b"GGUF") + bytes(20)
    payload = header + b"model data"
    asset = replace(asset, sha256=hashlib.sha256(payload).hexdigest())
    target = tmp_path / asset.filename
    target.write_bytes(b"old model")
    for invalid in (header, header + b"model datX"):
        with pytest.raises(ValueError, match="SHA-256 checksum mismatch"):
            download(invalid, asset, tmp_path)
        assert target.read_bytes() == b"old model"
        assert list(tmp_path.iterdir()) == [target]
    download(payload, asset, tmp_path)
    assert target.read_bytes() == payload
    assert list(tmp_path.iterdir()) == [target]


def test_installed_model_cache_invalidates_on_replacement_and_cancellation(tmp_path):
    asset = replace(MODELS[0], sha256=hashlib.sha256(b"valid").hexdigest())
    path = tmp_path / asset.filename
    path.write_bytes(b"valid")
    assert not verify_model(asset, path, cancelled=lambda: True)
    assert verify_model(asset, path)
    with patch.object(type(path), "open", side_effect=AssertionError("duplicate read")):
        assert verify_model(asset, path)
    other = tmp_path / "other"
    other.write_bytes(b"wrong")
    other.replace(path)
    assert not verify_model(asset, path)


def test_simultaneous_settings_probes_read_model_once(tmp_path, monkeypatch):
    asset = replace(MODELS[0], sha256=hashlib.sha256(b"valid").hexdigest())
    path = tmp_path / asset.filename
    path.write_bytes(b"valid")
    opened = Mock(wraps=path.open)
    monkeypatch.setattr(type(path), "open", opened)
    with ThreadPoolExecutor(3) as pool:
        probes = [pool.submit(verify_model, asset, path) for _ in range(3)]
        assert all(probe.result(timeout=3) for probe in probes)
    opened.assert_called_once_with("rb")


def test_cancelled_or_incomplete_download_never_publishes(tmp_path):
    payload = b"GGUF" + bytes(48)
    asset = replace(MODELS[0], sha256=hashlib.sha256(payload).hexdigest())
    target = tmp_path / asset.filename
    target.write_bytes(b"old")
    cancelled = Event()
    with pytest.raises(DownloadCancelled):
        download(payload, asset, tmp_path, cancelled=cancelled,
                 progress=lambda percent: cancelled.set() if percent == 100 else None)
    assert target.read_bytes() == b"old"
    part, = tmp_path.glob("*.part")
    assert part.read_bytes() == payload
    part.unlink()
    with pytest.raises(ValueError, match="Incomplete download"):
        download(payload, asset, tmp_path, length=len(payload) + 1)
    assert target.read_bytes() == b"old"
    assert part.read_bytes() == payload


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
    from livetranslate.assets import PLAMO_MODEL, PLAMO_8B_MODEL, HYMT_18B_MODELS, HYMT_7B_MODELS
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
        assert active["context_turns"] == 7
        assert active["prompt_profile"] == ("plamo3" if is_plamo else "hymt3")
        assert active["overrides"] == {"temperature": expected, "max_tokens": 512}
        assert active["api_base"] == f"http://127.0.0.1:{8765 if is_plamo else 8766}/v1/chat/completions"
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
        assert local_model_config(settings)["api_base"] == f"http://127.0.0.1:{hymt_gateway.server_port}/v1/chat/completions"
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
    from livetranslate.assets import PLAMO_MODEL
    from livetranslate.translation.local.config import LOCAL_BACKEND

    source, index = tmp_path / "terms.txt", tmp_path / "glossary_index.json"
    settings = tmp_path / "settings.json"
    source.write_text("a,b\n", encoding="utf-8")
    local = {"model": PLAMO_MODEL, "glossary_path": str(source)}
    glossary.publish_glossary(local, index)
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
    from livetranslate.assets import HYMT_18B_MODELS
    new.update(model=HYMT_18B_MODELS[0], context_turns=6)
    settings.write_text(json.dumps({LOCAL_BACKEND: new}), encoding="utf-8")
    launcher._prepare_committed_local({LOCAL_BACKEND: new})

    # A changed source path requires a refresh even if the previous index is valid.
    other = tmp_path / "other.txt"
    other.write_text("a,c\n", encoding="utf-8")
    new["glossary_path"] = str(other)
    settings.write_text(json.dumps({LOCAL_BACKEND: new}), encoding="utf-8")
    updated = launcher._prepare_committed_local({LOCAL_BACKEND: new})[LOCAL_BACKEND]
    assert updated["glossary_prepared_path"] == str(other)
    assert glossary.GlossaryIndex.load(index, updated["glossary_revision"]).match("a") == [
        {"source": "a", "target": "c"}]


def test_hymt_gateway_lifecycle_is_managed_across_restart(monkeypatch, tmp_path):
    from livetranslate import launcher
    from livetranslate.config.ipc import request, PORT_ENV, TOKEN_ENV
    from livetranslate.asr.local_settings import CRISPASR_SETTINGS
    from livetranslate.assets import HYMT_18B_MODELS
    from livetranslate.translation.local.config import LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV
    import json

    saved = {"translation_backend": LOCAL_BACKEND, "asr_language": "ja", "target_language": "zh-hant",
             LOCAL_BACKEND: {"model": HYMT_18B_MODELS[0], "port": 8765, "context_turns": 2}}
    path = tmp_path / "settings.json"
    path.write_text(json.dumps(saved))
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    loader = Mock(wraps=launcher._load_saved_settings)
    monkeypatch.setattr(launcher, "_load_saved_settings", loader)
    monkeypatch.setattr("livetranslate.paths.DATA_DIR", tmp_path)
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
            assert legacy.read_text() == "old private source"
            config = gateway.service._settings.get()
            assert (config.source_lang, config.target_lang) == ("ja", "zh-hant")
            from livetranslate.translation.translator import Translator, HYMT_PROFILE
            monkeypatch.setenv(PORT_ENV, env[PORT_ENV])
            monkeypatch.setenv(TOKEN_ENV, env[TOKEN_ENV])
            translator = Translator("http://localhost/v1/chat/completions", "", "test", prompt_profile=HYMT_PROFILE)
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
            assert store.get_context(2) == "one\ntwo"
            assert translator.record_source("final", 3) == "final"
            with pytest.raises(OSError):
                request(env[PORT_ENV], "wrong-token", "history_record", segment_id=4, text="bad")
            assert store.snapshot() == ("one", "two", "final")
            translator.clear_shared_history()
            assert store.snapshot() == ()
            translator.record_source("three", 4)
            assert store.snapshot() == ("three",)

            # Prove restart and runtime updates don't reread the file.
            path.unlink()
            hot = {**saved, "timeout": 7, "asr_language": "en", "target_language": "ja",
                   LOCAL_BACKEND: {**saved[LOCAL_BACKEND], "context_turns": 0}}
            assert call("commit", saved=hot, restart=False, revision=1)["revision"] == 1
            config = gateway.service._settings.get()
            assert config.context_turns == 0
            assert config.timeout == 7
            assert (config.source_lang, config.target_lang) == ("en", "ja")
            # Repeated ACK after a lost reply is idempotent.
            assert call("commit", saved=hot, restart=False, revision=1)["revision"] == 1
            next_saved = {**hot, "target_language": "zh-hans",
                          CRISPASR_SETTINGS: {"asr_model": "haas-ja-v1.5"},
                          LOCAL_BACKEND: {**hot[LOCAL_BACKEND], "port": 8766, "context_turns": 5}}
            call("commit", saved=next_saved, restart=True, revision=2)
            assert gateway.service._settings.get() is config
            app.wait.return_value = launcher.RESTART_EXIT_CODE
        else:
            assert boot["saved"][LOCAL_BACKEND]["port"] == 8766
            config = gateway.service._settings.get()
            assert config.context_turns == 5
            assert (config.source_lang, config.target_lang) == ("en", "zh-hans")
            app.wait.return_value = 0
        return app

    monkeypatch.setattr("livetranslate.desktop.editor.startup_repair", lambda settings: None)
    monkeypatch.setattr(launcher.subprocess, "Popen", spawn)
    assert launcher._launch(None) == 0
    loader.assert_called_once_with(path)
    assert legacy.read_text() == "old private source"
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


def test_restart_joins_both_terminal_workers_and_keeps_their_routes_separate(monkeypatch):
    from livetranslate import launcher
    from livetranslate.launch_entry import RESTART_EXIT_CODE

    app, trace, asr, llama = Mock(), Mock(), Mock(), Mock()
    released = Event()
    connection = object()
    payload = {"command": ["llama-server.exe"]}

    def open_tab(terminal, window, child, title, mode, data):
        assert released.wait(2)
        if title == "ASR & VAD":
            raise OSError("Simulated tab failure")
        assert data is payload
        return connection

    def restart():
        released.set()
        return RESTART_EXIT_CODE

    monkeypatch.setattr(launcher, "_open_log_tab", open_tab)
    app.wait.side_effect = restart
    tabs = [("ASR & VAD", "--asr-log-tab", asr), ("llama.cpp", "--server-tab", llama, payload)]
    connections = {}
    assert launcher._wait_for_gui(app, "wt.exe", "test", trace, tabs, connections) == RESTART_EXIT_CODE
    asr.fallback.assert_called_once_with()
    asr.start.assert_not_called()
    llama.start.assert_called_once_with(connection)
    llama.fallback.assert_not_called()
    assert connections == {"llama.cpp": connection}
    trace.finish.assert_called_once_with()


def test_llama_health_loading_then_ready_and_exit():
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from ._http import serving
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
    with serving(ThreadingHTTPServer(("127.0.0.1", 0), Health)) as server:
        process = Mock()
        process.poll.return_value = None
        events = []
        _wait_server_ready(process, server.server_port, Event(), events.append, timeout=2)
        assert len(calls) == 2 and events == ["llama.cpp model ready"]
        process.poll.return_value = 1
        _wait_server_ready(process, server.server_port, Event(), events.append, timeout=2)
        assert events[-1].startswith("FAILED: llama.cpp")
