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
    with patch("livetranslate.translation.local.downloads.httpx.stream", return_value=context):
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
    from livetranslate.translation.local.catalog import PLAMO_MODEL, PLAMO_8B_MODEL, HYMT_18B_MODELS, HYMT_7B_MODELS
    from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command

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
            "model": model, "port": 8765, "host": "0.0.0.0", "llama_path": "engine",
            "model_path": "models", "model_options": model_options, "n_predict": 512,
        }}
        command = server_command(settings)
        active = local_model_config(settings)
        assert Path(command[0]) == root / "engine" / "llama-server.exe"
        assert Path(command[2]) == root / "models" / model
        assert command[command.index("--host") + 1] == "127.0.0.1"
        assert command[command.index("--temp") + 1] == str(expected)
        assert active["prompt_profile"] == ("plamo3" if is_plamo else "hymt3")
        assert active["overrides"] == {"temperature": expected, "max_tokens": 512}
        assert active["api_base"] == "http://127.0.0.1:8765/" + ("translate" if is_plamo else "v1")
        assert ("--jinja" in command) == is_plamo
        if not is_plamo:
            assert command[command.index("--override-kv") + 1] == "tokenizer.ggml.add_bos_token=bool:false"

    # PLaMo's public gateway and private llama-server must never share a port.
    settings[LOCAL_BACKEND].update(model=PLAMO_MODEL, port=0)
    command, gateway = launcher._prepare_plamo_gateway(server_command(settings))
    try:
        assert command[command.index("--host") + 1] == "127.0.0.1"
        assert int(command[command.index("--port") + 1]) != gateway.server_port
        assert command[command.index("--alias") + 1] == PLAMO_MODEL
        assert command[command.index("--override-kv") + 1] == "tokenizer.ggml.add_bos_token=bool:false"
    finally:
        gateway.server_close()


def test_launcher_recovers_missing_index_and_clears_stale_history(tmp_path, monkeypatch):
    import json
    from livetranslate import launcher
    from livetranslate.translation import glossary
    from livetranslate.translation.local.catalog import PLAMO_MODEL
    from livetranslate.translation.local.config import LOCAL_BACKEND
    from livetranslate.translation.plamo import history

    source, index = tmp_path / "terms.txt", tmp_path / "glossary_index.json"
    settings, history_path = tmp_path / "settings.json", tmp_path / "plamo_source_history.txt"
    source.write_text("a,b\n", encoding="utf-8")
    local = {"model": PLAMO_MODEL, "glossary_path": str(source)}
    assert glossary.prepare_glossary_settings(local, {}, index) is None
    settings.write_text(json.dumps({LOCAL_BACKEND: local}), encoding="utf-8")
    index.unlink()
    history_path.write_text("3\nprivate\n", encoding="utf-8")
    monkeypatch.setattr(launcher, "SETTINGS_FILE", settings)
    monkeypatch.setattr(launcher, "GLOSSARY_INDEX_FILE", index)
    monkeypatch.setattr(launcher, "clear_history", lambda **kw: history.clear_history(history_path, **kw))
    launcher._prepare_committed_local()
    new = json.loads(settings.read_text(encoding="utf-8"))[LOCAL_BACKEND]
    assert new["glossary_revision"] != local["glossary_revision"]
    assert glossary.GlossaryIndex.load(index, new["glossary_revision"]).match("a") == [{"source": "a", "target": "b"}]
    assert history_path.read_text(encoding="utf-8") == "3\n"
    with patch.object(glossary.GlossaryIndex, "compile", side_effect=AssertionError("unexpected recompile")):
        launcher._prepare_committed_local()
    assert json.loads(settings.read_text(encoding="utf-8"))[LOCAL_BACKEND] == new
