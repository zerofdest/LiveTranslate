"""Engine version policy, dependency recovery and Windows archive layouts."""
import hashlib
import io
import tarfile
from types import SimpleNamespace
import zipfile
from dataclasses import replace
from threading import Event
from unittest.mock import Mock

import pytest

from livetranslate import assets, cuda, launcher
from livetranslate.asr.native import REQUIRED_DLLS
from livetranslate.desktop import editor, host, setup
from livetranslate.translation.local import downloads


@pytest.mark.parametrize("build,ready,update", [
    (12976, False, False), (12977, True, True), (13367, True, True),
    (13368, True, False), (14000, True, False),
])
def test_build_limits(tmp_path, monkeypatch, build, ready, update):
    for name in ("llama.exe", "llama-server.exe"):
        (tmp_path / name).touch()
    monkeypatch.setattr(editor.subprocess, "run", Mock(return_value=SimpleNamespace(stdout=f"build b{build}")))
    status = editor._probe("llama", tmp_path)
    assert status["ready"] is ready and status["update"] is update
    assert "cuda" not in status


def test_asr_limits():
    assert not editor._crisp_version((0, 8, 60))["ready"]
    assert editor._crisp_version((0, 8, 61))["messageKey"] == "crispasr_version_ok"
    assert editor._crisp_version((0, 10, 0))["ready"]
    assert assets.version_level((0, 8, 61), (0, 8, 61), (0, 8, 62)) == "update"


@pytest.mark.parametrize("group", ["llama", "crispasr"])
def test_cuda_resolution(tmp_path, monkeypatch, group):
    local = tmp_path / "runtime"
    toolkit = tmp_path / "CUDA" / "bin" / "x64"
    other = tmp_path / "other"
    for folder in (local, toolkit, other):
        folder.mkdir(parents=True)
    monkeypatch.setenv("CUDA_PATH", str(tmp_path / "CUDA"))
    monkeypatch.setenv("PATH", str(other))
    monkeypatch.setattr(editor, "_engine", lambda *_: {"ready": True, "messageKey": "local_version_ok"})
    monkeypatch.setattr(editor, "dll_version", lambda p: {local:"13.0.0", toolkit:"13.1.0", other:"13.2.51"}[p.parent])
    (local / "ggml-cuda.dll").write_bytes(b"cublas64_13.dll")
    for folder in (local, toolkit):
        (folder / "cublas64_13.dll").touch()
    (toolkit / "cublasLt64_13.dll").touch()
    (other / "cudart64_12.dll").touch()
    result = editor._probe(group, local)
    assert not result["ready"] and result["repair"] == group + "_cuda"
    assert result["cuda"]["messageValues"]["filename"] == "cudart"
    (other / "cudart64_13.dll").touch()
    result = editor._probe(group, local)
    assert result["ready"]
    assert result["cuda"]["versions"] == {"cublas":"13.0.0","cublasLt":"13.1.0","cudart":"13.2.51"}
    assert cuda.runtime_env(local)["PATH"].startswith(str(toolkit))
    assert cuda.description_version("NVIDIA CUDA Runtime, Version 13.2.51") == "13.2.51"


def install_bytes(folder, asset, payload):
    asset = replace(asset, sha256=hashlib.sha256(payload).hexdigest())
    downloads.partial_path(asset, folder).write_bytes(payload)
    downloads.download_asset(asset, folder, Event(), Mock(), Mock())


def test_library_tar_layout_and_version(tmp_path):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for name in [*("lib/bin/" + f for f in REQUIRED_DLLS), "lib/ggml/bin/ggml.dll", "lib/include/test.h"]:
            info = tarfile.TarInfo(name)
            info.size = len(name)
            tar.addfile(info, io.BytesIO(name.encode()))
    install_bytes(tmp_path, assets.CRISPASR_PACKAGES[1], buffer.getvalue())
    assert (tmp_path / "ggml.dll").read_bytes() == b"lib/bin/ggml.dll"
    assert not (tmp_path / "test.h").exists()
    assert editor._probe("crispasr", tmp_path)["ready"]
    (tmp_path / "crispasr.dll").write_bytes(b"changed")
    assert downloads.library_receipt(tmp_path) is None


def test_runtime_only_zip(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name in ("cudart64_12.dll", "cublas64_12.dll", "cublasLt64_12.dll", "llama.exe"):
            z.writestr("bin/" + name, b"data")
    install_bytes(tmp_path, assets.LLAMA_CUDA[1], buf.getvalue())
    assert len(list(tmp_path.glob("*.dll"))) == 3
    assert not (tmp_path / "llama.exe").exists()


def test_launcher_repair_cancel_precedes_workers(monkeypatch, tmp_path):
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    monkeypatch.setattr(launcher.subprocess, "Popen", Mock(side_effect=AssertionError("worker started")))
    seen = []
    def show(self, runtime, setup):
        assert setup and runtime.repair == "crispasr"
        seen.append(runtime.settings()["timeout"])
        return runtime.close()
    monkeypatch.setattr(host.Desktop, "run", show)
    saved = {"crispasr_local": {"crispasr_path": str(tmp_path)}, "timeout": 17}
    assert launcher._launch(None, {"exists": True, "saved": saved}) == 0
    assert seen == [17]


def test_api_bypass_and_yellow_startup(monkeypatch):
    settings = setup.Setup().settings()
    probe = Mock(return_value={"ready": True, "update": True})
    monkeypatch.setattr(editor, "_probe", probe)
    assert editor.startup_repair(settings) is None
    assert probe.call_count == 2
    settings["translation_backend"] = "openai_compatible"
    probe.reset_mock()
    assert editor.startup_repair(settings) is None
    assert probe.call_count == 1


def test_repair_commit_preserves_saved_settings(tmp_path, monkeypatch):
    import json
    from livetranslate.config import settings as store
    path = tmp_path / "settings.json"
    saved = {"timeout": 23, "translation_backend": "llama_cpp_local",
             "crispasr_local": {"crispasr_path": "before"}}
    path.write_text(json.dumps(saved))
    for module in (setup, store):
        monkeypatch.setattr(module, "SETTINGS_FILE", path)
    wizard = setup.Setup(saved, "crispasr")
    draft = wizard.settings()
    draft["crispasr_local"]["crispasr_path"] = "after"
    result = wizard.handle("commit", {"settings":draft, "baseline":wizard.settings()}, None)
    assert result["restart"] and wizard.saved
    data = json.loads(path.read_text("utf8"))
    assert data["timeout"] == 23
    assert data["crispasr_local"]["crispasr_path"] == "after"
    assert wizard.service.persisted_snapshot()["timeout"] == 23


def test_switch_to_cpu_preserves_old_backend_without_cuda_gate(tmp_path):
    (tmp_path / "ggml-cuda.dll").write_bytes(b"cudart64_13.dll")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name in ("llama.exe", "llama-server.exe", "ggml.dll"):
            z.writestr(name, b"CPU")
    install_bytes(tmp_path, assets.LLAMA_PACKAGES[3], buf.getvalue())
    assert cuda.required_major(tmp_path) is None
    assert next(tmp_path.glob("ggml-cuda.dll.*.disabled")).read_bytes() == b"cudart64_13.dll"
