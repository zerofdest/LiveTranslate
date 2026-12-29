"""Runtime updates must verify all bytes before approval and install only after exit."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path
from threading import Event
from unittest.mock import Mock
import zipfile

import pytest

from livetranslate import assets, launcher
from livetranslate.config import settings as store
from livetranslate.config.defaults import STARTUP_CONFIG
from livetranslate.config.ipc import request, PORT_ENV, TOKEN_ENV
from livetranslate.desktop import editor, host, runtime
from livetranslate.translation.local import downloads


def package(monkeypatch, group, contents):
    original = next(iter(editor.ASSETS[group].values()))
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, content in contents.items():
            archive.writestr("runtime/" + name, content)
    payload = data.getvalue()
    asset = replace(original, sha256=hashlib.sha256(payload).hexdigest())
    monkeypatch.setitem(editor.ASSETS[group], asset.filename, asset)
    return asset, payload


@pytest.mark.parametrize("group", ["crispasr","llama"])
def test_local_archive_shared_prepare_and_install(tmp_path, monkeypatch, group):
    exe = "crispasr.exe" if group == "crispasr" else "llama.exe"
    asset, payload = package(monkeypatch, group, {exe:b"new", "ggml.dll":b"new dll"})
    folder = tmp_path / "engine"
    folder.mkdir()
    (folder / exe).write_bytes(b"old")
    source = tmp_path / "renamed.zip"
    source.write_bytes(payload)
    dl = editor.Downloads(Mock())
    def handoff(plan):
        assert (folder / exe).read_bytes() == b"old"
        assert downloads.partial_path(asset, folder).read_bytes() == payload
        return {"prepared": True, "plan": plan}
    result = dl.runtime(group, None, str(folder), files=[str(source)], handoff=handoff)
    assert result["prepared"]
    assert dl.resume_runtime(result["plan"])
    assert (folder / exe).read_bytes() == b"new"
    assert (folder / "ggml.dll").read_bytes() == b"new dll"
    assert source.read_bytes() == payload
    assert not list(folder.glob(".livetranslate-*"))


def test_multi_dll_verifies_every_file_before_handoff(tmp_path, monkeypatch):
    actual = tuple(replace(a, sha256=hashlib.sha256(a.filename.encode()).hexdigest())
                   for a in assets.CRISPASR_CUDA[:3])
    monkeypatch.setitem(editor.ASSETS["crispasr_cuda"], "CUDA 13", actual)
    folder = tmp_path / "engine"
    folder.mkdir()
    files = []
    for asset in actual:
        source = tmp_path / asset.filename
        source.write_bytes(asset.filename.encode())
        files.append(str(source))
        (folder / asset.filename).write_bytes(b"old")
    Path(files[-1]).write_bytes(b"bad")
    dl = editor.Downloads(Mock())
    handoff = Mock()
    with pytest.raises(ValueError, match="SHA-256"):
        dl.runtime("crispasr_cuda", None, str(folder), files=files, handoff=handoff)
    handoff.assert_not_called()
    assert all((folder / a.filename).read_bytes() == b"old" for a in actual)
    Path(files[-1]).write_bytes(actual[-1].filename.encode())
    assert dl.runtime("crispasr_cuda", None, str(folder), files=files)
    assert all((folder / a.filename).read_bytes() == a.filename.encode() for a in actual)
    assert all(Path(f).is_file() for f in files)


def test_download_all_before_publish(tmp_path, monkeypatch):
    actual = tuple(replace(a, sha256=hashlib.sha256(a.filename.encode()).hexdigest())
                   for a in assets.CRISPASR_CUDA[:3])
    monkeypatch.setitem(editor.ASSETS["crispasr_cuda"], "CUDA 13", actual)
    seen = []
    def prepare(asset, folder, cancelled, progress):
        folder.mkdir(exist_ok=True)
        downloads.partial_path(asset, folder).write_bytes(asset.filename.encode())
        seen.append(asset.filename)
        assert not (folder / asset.filename).exists()
    monkeypatch.setattr(editor, "prepare_download", prepare)
    def handoff(plan):
        assert seen == plan["filenames"]
        assert all(downloads.partial_path(a, tmp_path).is_file() for a in actual)
        assert not list(tmp_path.glob("*.dll"))
        return {"prepared": True}
    assert editor.Downloads(Mock()).runtime("crispasr_cuda","CUDA 13",str(tmp_path),handoff=handoff)["prepared"]


def test_direct_extraction_rolls_back_after_failed_second_entry(tmp_path, monkeypatch):
    asset, payload = package(monkeypatch, "llama", {"a.dll":b"new", "llama.exe":b"new exe"})
    (tmp_path / "a.dll").write_bytes(b"old")
    (tmp_path / "llama.exe").write_bytes(b"old exe")
    downloads.partial_path(asset, tmp_path).write_bytes(payload)
    real_copy = downloads._copy
    calls = []
    def fail_second(src, dst, cancel):
        calls.append(Path(dst.name))
        assert Path(dst.name).parent == tmp_path  # direct, no extraction directory
        if len(calls) == 2:
            dst.write(b"partial")
            raise OSError("simulated write error")
        return real_copy(src, dst, cancel)
    monkeypatch.setattr(downloads, "_copy", fail_second)
    with pytest.raises(OSError, match="simulated"):
        downloads.install_prepared((asset,), tmp_path, Event(), Mock())
    assert (tmp_path / "a.dll").read_bytes() == b"old"
    assert (tmp_path / "llama.exe").read_bytes() == b"old exe"
    assert downloads.partial_path(asset, tmp_path).is_file()
    assert not list(tmp_path.glob(".livetranslate-backup-*"))


def test_approve_saves_unchanged_path_and_commits_update_once(tmp_path, monkeypatch):
    setting_file = tmp_path / "settings.json"
    monkeypatch.setattr(store, "SETTINGS_FILE", setting_file)
    saved = {"translation_backend":"openai_compatible", "timeout":17}
    coordinator = launcher.SettingsCoordinator({"exists":True,"saved":saved})
    ack = Mock(side_effect=lambda action, **fields: coordinator.dispatch({"action":action, **fields}))
    monkeypatch.setattr(runtime,"managed_request",ack)
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG),saved,True,None,None,Mock(),Mock())
    asset = assets.CRISPASR_PACKAGES[0]
    plan = {"group":"crispasr","directory":str(tmp_path),"filenames":[asset.filename]}
    baseline = app.settings()
    try:
        assert app.prepare_runtime_update(plan) == {"prepared":True}
        assert not setting_file.exists()
        assert not app._restart
        app.handle("cancelRuntimeUpdate", {})
        assert coordinator.update is None
        ack.assert_not_called()
        with pytest.raises(ValueError, match="No verified"):
            app.handle("confirmRuntimeUpdate", {"settings":baseline,"baseline":baseline})
        app.prepare_runtime_update(plan)
        reply = app.handle("confirmRuntimeUpdate", {"settings":baseline,"baseline":baseline})
        assert reply["restart"]
        assert coordinator.update == plan
        assert json.loads(setting_file.read_text())["timeout"] == 17
        assert ack.call_count == 1
        # Retrying an identical acknowledged revision is safe.
        assert coordinator.dispatch({"action":"commit",**ack.call_args.kwargs}) == {"revision":1}
        assert app.close() == launcher.RESTART_EXIT_CODE
    finally:
        app.close()


def test_launcher_waits_for_gui_and_owned_server_before_install(tmp_path, monkeypatch):
    asset, payload = package(monkeypatch,"llama",{"llama.exe":b"new","llama-server.exe":b"server"})
    downloads.partial_path(asset,tmp_path).write_bytes(payload)
    (tmp_path / "llama.exe").write_bytes(b"old")
    plan = {"group":"llama","directory":str(tmp_path),"filenames":[asset.filename]}
    saved = {"translation_backend":"openai_compatible", "timeout":17}
    monkeypatch.setattr(launcher.shutil,"which",lambda _:None)
    monkeypatch.setattr(editor,"startup_repair",lambda _:None)
    monkeypatch.setattr(editor,"validate",lambda _: {"llama":{"ready":True}})
    order = []
    def spawn(*args, **kwargs):
        env = kwargs["env"]
        def ipc(action, **fields):
            return request(env[PORT_ENV],env[TOKEN_ENV],action,**fields)
        app = Mock()
        if not order:
            ipc("commit", saved={**saved,"timeout":18}, restart=True,revision=1,update=plan)
            def wait():
                assert (tmp_path / "llama.exe").read_bytes() == b"old"
                order.append("gui exited")
                return launcher.RESTART_EXIT_CODE
        else:
            assert order == ["gui exited","server exited"]
            assert (tmp_path / "llama.exe").read_bytes() == b"new"
            assert ipc("bootstrap")["saved"]["timeout"] == 18
            def wait():
                order.append("new gui")
                return 0
        app.wait.side_effect = wait
        return app
    def stop(_):
        if order == ["gui exited"]:
            assert (tmp_path / "llama.exe").read_bytes() == b"old"
            order.append("server exited")
        return True
    monkeypatch.setattr(launcher.subprocess,"Popen",spawn)
    monkeypatch.setattr(launcher,"_stop_server_tab",stop)
    assert launcher._launch(None,{"exists":True,"saved":saved}) == 0
    assert order == ["gui exited","server exited","new gui"]
