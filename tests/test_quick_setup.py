"""Quick Setup with isolated directories, simulated version output and tiny HTTP payloads."""
from contextlib import contextmanager
from dataclasses import replace
import hashlib
import io
import json
import os
from pathlib import Path
import threading
from types import SimpleNamespace
from unittest.mock import Mock
import zipfile

import httpx
import pytest

from livetranslate.asr.native import REQUIRED_DLLS
from livetranslate.config import first_run, settings
from livetranslate.desktop import editor, quick_setup, setup


@pytest.fixture
def plan(tmp_path, monkeypatch):
    for name in ("PATH", "CUDA_PATH", "CRISPASR_PATH", "LLAMA_PATH", "LLAMA_CPP_PATH"):
        monkeypatch.delenv(name, raising=False)
    for name in ("CRISPASR_DIR", "LLAMA_DIR", "MODEL_DIR"):
        monkeypatch.setattr(first_run, name, tmp_path / name)
    for module in (settings, setup):
        monkeypatch.setattr(module, "SETTINGS_FILE", tmp_path / "settings.json")

    def version(command, **kwargs):
        path = Path(command[0])
        if path.name == "crispasr.exe":
            return SimpleNamespace(stdout="version : 0.8.61")
        return SimpleNamespace(stdout="build b12976" if path.parent.name == "old" else "build b12977")
    monkeypatch.setattr(editor.subprocess, "run", version)
    return first_run.build_plan(first_run.Hardware((13, 5), 16384), "japanese")


def cuda_files(folder, major=13):
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("cublas", "cublasLt", "cudart"):
        (folder / f"{name}64_{major}.dll").touch()


def engine(folder, crisp=False, major=13, complete=True):
    folder.mkdir(parents=True, exist_ok=True)
    for name in (("crispasr.exe", *REQUIRED_DLLS) if crisp else ("llama.exe", "llama-server.exe")):
        (folder / name).touch()
    if major:
        (folder / "ggml-cuda.dll").write_bytes(f"cudart64_{major}.dll".encode())
        if complete:
            cuda_files(folder, major)
    else:
        (folder / "ggml-vulkan.dll").touch()
    return folder


@pytest.mark.parametrize("crisp,llama", [(True, True), (True, False), (False, True), (False, False)])
def test_independent_reuse(plan, crisp, llama):
    if crisp:
        engine(plan.crisp.directory, crisp=True)
    if llama:
        engine(plan.llama[0].directory, major=12)
    changes = plan.settings_patch()
    items, reused = quick_setup._select(plan, changes, threading.Event(), editor._probe)
    assert len(reused) == int(crisp) + int(llama)
    expected = ([] if crisp else [plan.crisp]) + ([] if llama else list(plan.llama))
    assert items == expected + list(plan.models)
    assert changes == plan.settings_patch()


def test_external_fallback_persists_both_paths(plan, tmp_path, monkeypatch):
    engine(plan.crisp.directory, crisp=True)
    (plan.crisp.directory / "ggml-base.dll").unlink()
    engine(plan.llama[0].directory, complete=False)
    (plan.llama[0].directory / "llama-server.exe").unlink()
    crisp = engine(tmp_path / "custom asr", crisp=True)
    old = engine(tmp_path / "old")
    llama = engine(tmp_path / "custom llama")
    monkeypatch.setenv("CRISPASR_PATH", f'"{crisp / "crispasr.exe"}"')
    monkeypatch.setenv("PATH", os.pathsep.join([".", "", str(old), str(llama)]))
    monkeypatch.setattr(quick_setup, "prepare_download", Mock(side_effect=AssertionError("unexpected ZIP")))
    monkeypatch.setattr(quick_setup, "download_model", Mock())
    wizard = setup.Setup()
    wizard.hardware = first_run.Hardware((13, 5), 16384)
    assert wizard.handle("install", {"mode": "japanese"}, editor.Downloads(Mock()))["restart"]
    saved = json.loads(setup.SETTINGS_FILE.read_text("utf-8"))
    assert saved["crispasr_local"]["crispasr_path"] == str(crisp)
    assert saved["llama_cpp_local"]["llama_path"] == str(llama)
    assert editor.startup_repair(saved) is None
    assert quick_setup.download_model.call_count == 4


def test_complete_system_dependencies_only_help_existing_runtime(plan, tmp_path, monkeypatch):
    cuda_files(tmp_path / "toolkit/bin/x64")
    monkeypatch.setenv("CUDA_PATH", str(tmp_path / "toolkit"))
    resolve = Mock(wraps=editor.resolve_cuda)
    monkeypatch.setattr(editor, "resolve_cuda", resolve)
    def select():
        return quick_setup._select(plan, plan.settings_patch(), threading.Event(), editor._probe)[0]
    assert select() == list(plan.targets)
    resolve.assert_not_called()
    llama = engine(tmp_path / "llama", complete=False)
    monkeypatch.setenv("LLAMA_CPP_PATH", str(llama / "llama-server.exe"))
    assert select() == [plan.crisp, *plan.models]
    (tmp_path / "toolkit/bin/x64/cudart64_13.dll").unlink()
    assert select() == list(plan.targets)


def test_vulkan_and_cuda_major_compatibility(plan):
    engine(plan.crisp.directory, crisp=True, major=None)
    engine(plan.llama[0].directory)
    for cuda in (None, (12, 8)):
        selected = first_run.build_plan(first_run.Hardware(cuda, 8192), "multilingual")
        items, _ = quick_setup._select(selected, selected.settings_patch(), threading.Event(), editor._probe)
        assert items == (list(selected.targets) if cuda else [*selected.llama, *selected.models])


@pytest.mark.parametrize("parallel", [0, 8, "4", True, 2.5, None])
def test_reject_invalid_parallel(plan, parallel):
    wizard = setup.Setup()
    wizard.hardware = first_run.Hardware((13, 5), 8192)
    downloads = Mock()
    with pytest.raises(ValueError, match="parallel"):
        wizard.handle("install", {"mode": "japanese", "parallel": parallel}, downloads)
    downloads.quick_install.assert_not_called()


@pytest.mark.parametrize("parallel", [1, 2, 4, 7])
def test_real_staging_parallelism_and_publish_order(plan, parallel, monkeypatch):
    payloads = {}
    def tiny(target):
        asset = target.asset
        data = asset.filename.encode()
        if asset.runtime_executable:
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as archive:
                archive.writestr(asset.runtime_executable, data)
                if asset == plan.llama[0].asset:
                    archive.writestr("cublas64_13.dll", b"old")
                elif asset == plan.llama[1].asset:
                    archive.writestr("cublas64_13.dll", b"new")
                    archive.writestr("cublasLt64_13.dll", b"new")
            data = buf.getvalue()
        payloads[asset.url] = data
        return replace(target, asset=replace(asset, sha256=hashlib.sha256(data).hexdigest()))
    plan = replace(plan, crisp=tiny(plan.crisp), llama=tuple(map(tiny, plan.llama)),
                   models=tuple(map(tiny, plan.models)))
    barrier = threading.Barrier(parallel, timeout=5)
    lock = threading.Lock()
    requests = []
    active = peak = 0

    @contextmanager
    def stream(method, url, **kwargs):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
            requests.append(url)
            first = len(requests) <= parallel
        try:
            if first:
                barrier.wait()
            yield httpx.Response(200, content=payloads[url], request=httpx.Request(method, url))
        finally:
            with lock:
                active -= 1

    monkeypatch.setattr(httpx, "stream", stream)
    messages = []
    downloads = editor.Downloads(lambda event, data: messages.append(data))
    assert downloads.quick_install(plan, plan.settings_patch(), parallel)
    assert peak == parallel and len(requests) == 7
    assert set(requests[:parallel]) == {item.asset.url for item in plan.targets[:parallel]}
    assert (plan.llama[0].directory / "cublas64_13.dll").read_bytes() == b"new"
    assert [row["title"] for row in messages[-1]["items"]] == [item.asset.filename for item in plan.targets]
    assert all(row["phase"] == "done" for row in messages[-1]["items"])
    assert downloads.quick_install(plan, plan.settings_patch(), parallel)
    assert len(requests) == 7  # No additional HTTP requests on retry.


def test_failed_worker_stops_peers_and_keeps_settings_uncommitted(plan, monkeypatch):
    barrier = threading.Barrier(4, timeout=5)
    def fetch(asset, folder, cancelled, *args):
        barrier.wait()
        if asset == plan.llama[0].asset:
            raise OSError("transfer failed")
        assert cancelled.wait(5)
        raise editor.DownloadCancelled
    for name in ("prepare_download", "download_model"):
        monkeypatch.setattr(quick_setup, name, fetch)
    wizard = setup.Setup()
    wizard.hardware = first_run.Hardware((13, 5), 16384)
    with pytest.raises(OSError, match="transfer failed"):
        wizard.handle("install", {"mode": "japanese"}, editor.Downloads(Mock()))
    assert not wizard.saved and not setup.SETTINGS_FILE.exists()


def test_missing_mode_cannot_start_downloads(plan):
    wizard = setup.Setup()
    wizard.hardware = first_run.Hardware((13, 2), 4096)
    downloads = Mock()
    with pytest.raises(ValueError):
        wizard.handle("install", {}, downloads)
    downloads.quick_install.assert_not_called()


def test_locale_fallback_is_limited_to_lookup_errors(monkeypatch):
    from livetranslate import i18n
    lookup = Mock(side_effect=[ValueError("Unknown locale"), RuntimeError("Unexpected error")])
    monkeypatch.setattr(i18n.locale, "getdefaultlocale", lookup, raising=False)
    assert i18n._detect_system_lang() == "en"
    with pytest.raises(RuntimeError, match="Unexpected error"):
        i18n._detect_system_lang()


# Locale detection precedes setup. Cover each spelling once across all save paths.
@pytest.mark.parametrize("system,ui,target,mode,memory,model", [
    ("zh_TW", "zh_TW", "zh-hant", "japanese", 4096, "haas-ja-v1.5"),
    ("zh-Hant-HK", "zh_TW", "zh-hant", "multilingual", 4096, "cohere-transcribe-2-nano"),
    ("zh_CN", "zh", "zh-hans", "custom", None, None),
    ("ja_JP", "ja", "ja", "multilingual", 16384, "cohere-transcribe-2"),
    ("en_US", "en", "en", "japanese", 16384, "haas-ja-v1.5"),
    ("fr_FR", "en", "en", "custom", None, None),
])
def test_detected_ui_seeds_saved_target(plan, monkeypatch, system, ui, target, mode, memory, model):
    from livetranslate import i18n
    from livetranslate.config.snapshot import GatewaySettings
    from livetranslate.config.defaults import PLAMO_PROFILE

    monkeypatch.setattr(i18n.locale, "getdefaultlocale", lambda: (system, None), raising=False)
    monkeypatch.setattr(i18n, "_lang", i18n._detect_system_lang())
    wizard = setup.Setup()
    initial = wizard.settings()
    assert initial["ui_lang"] == ui and initial["target_language"] == target
    if mode == "custom":
        wizard.handle("commit", {"settings": initial, "baseline": initial}, Mock())
    else:
        wizard.hardware = first_run.Hardware((13, 2), memory)
        downloads = Mock()
        assert wizard.handle("install", {"mode": mode}, downloads)["restart"]
        assert downloads.quick_install.call_args.args[-1] == 4
    saved = json.loads(settings.SETTINGS_FILE.read_text(encoding="utf8"))
    assert saved["ui_lang"] == ui and saved["target_language"] == target
    assert GatewaySettings.from_settings(saved, PLAMO_PROFILE).target_lang == target
    if model:
        assert saved["crispasr_local"]["asr_model"] == model
        assert saved["asr_language"] == ("ja" if mode == "japanese" else "auto")
        if mode == "multilingual":
            assert saved["asr_language_models"]["other"] == model


def test_existing_target_survives_ui_change(plan, monkeypatch):
    from livetranslate import i18n
    monkeypatch.setattr(i18n, "_lang", "zh_TW")
    wizard = setup.Setup({"target_language": "ko"})
    assert wizard.settings()["target_language"] == "ko"
    assert wizard.service.commit_changes({"ui_lang": "ja"})
    assert wizard.settings()["target_language"] == "ko"
    assert setup.Setup({"ui_lang": "zh"}).settings()["target_language"] == "zh-hans"
