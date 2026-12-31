"""Exercise onedir process roles and a relocated, writable application root."""
from pathlib import Path
import runpy
import shutil
import sys
from unittest.mock import Mock

import pytest

from livetranslate import launch_entry, launcher, paths


@pytest.fixture
def frozen(monkeypatch, tmp_path):
    root = tmp_path / "字幕 Portable"
    root.mkdir()
    exe = str(root / "LiveTranslate.exe")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", exe)
    monkeypatch.chdir(tmp_path)
    return exe


def test_bundle_data_is_separate_from_resources(frozen):
    root = Path(frozen).parent
    package = root / "_internal" / "livetranslate"
    package.mkdir(parents=True)
    shutil.copyfile(paths.__file__, package / "paths.py")
    shutil.copytree(paths.RESOURCE_DIR, package / "resources")
    layout = runpy.run_path(str(package / "paths.py"))
    layout["initialize_layout"]()
    assert layout["SETTINGS_FILE"] == root / "data" / "user_settings.json"
    assert layout["LOG_DIR"].is_dir() and layout["LOG_DIR"].parent == root / "data"
    assert layout["MODEL_DIR"] == root / "models" and layout["MODEL_DIR"].is_dir()
    assert layout["CRISPASR_DIR"] == root / "CrispASR"
    assert layout["LLAMA_DIR"] == root / "llama.cpp"
    assert layout["resolve_user_path"]("tools") == root / "tools"
    assert (layout["LOCALE_DIR"] / "zh_TW.yaml").is_file()
    assert (layout["CHANGELOG_DIR"] / "zh_TW.md").is_file()
    assert (layout["RESOURCE_DIR"] / "obs" / "caption.mjs").is_file()
    assert not (root / "_internal" / "data").exists()


@pytest.mark.parametrize("args", [("--first-run",), ("--app",), ("--crisp-version", "C:/Engine Folder")])
def test_source_and_frozen_use_the_same_role_flags(monkeypatch, args):
    monkeypatch.setattr(sys, "frozen", False, raising=False)
    command = launch_entry.launch_command(*args)
    assert command == [sys.executable, "-X", f"pycache_prefix={paths.PYCACHE_DIR}", "-m", "livetranslate", *args]
    monkeypatch.setattr(sys, "frozen", True)
    assert launch_entry.launch_command(*args) == [sys.executable, *args]


def test_frozen_setup_and_gui_dispatch_preserve_exit_codes(frozen, monkeypatch):
    from livetranslate import app
    from livetranslate.desktop import setup

    monkeypatch.setattr(setup, "main", lambda: launch_entry.RESTART_EXIT_CODE)
    monkeypatch.setattr(sys, "argv", launch_entry.launch_command("--first-run"))
    assert sys.argv == [frozen, "--first-run"]
    assert launch_entry.main() == launch_entry.RESTART_EXIT_CODE

    monkeypatch.setattr(app, "main", lambda: sys.exit(launch_entry.RESTART_EXIT_CODE))
    monkeypatch.setattr(sys, "argv", launch_entry.launch_command("--app"))
    assert sys.argv == [frozen, "--app"]
    with pytest.raises(SystemExit) as result:
        launch_entry.main()
    assert result.value.code == launch_entry.RESTART_EXIT_CODE


@pytest.mark.parametrize(("mode", "handler"), [
    ("--asr-log-tab", "_run_asr_log_tab"),
    ("--server-tab", "_run_server_tab"),
])
def test_terminal_reuses_frozen_executable(frozen, monkeypatch, mode, handler):
    from livetranslate import terminal_tabs

    args = launcher._terminal_tab("wt.exe", "test", "diagnostics", mode, "1234", "secret")
    command = args[args.index("--suppressApplicationTitle") + 1:]
    assert command == [frozen, mode, "1234", "secret"]
    monkeypatch.setattr(sys, "argv", command)
    receive = Mock(return_value=0)
    monkeypatch.setattr(terminal_tabs, handler, receive)
    assert launch_entry.main() == 0
    receive.assert_called_once_with(1234, "secret")


def test_direct_app_entry_reuses_supervisor_for_restarts(frozen, monkeypatch):
    from livetranslate import app

    monkeypatch.delenv(launch_entry.LAUNCHED_ENV, raising=False)
    bootstrap = {"exists": True, "saved": {"timeout": 10}}
    monkeypatch.setattr(launcher, "_load_bootstrap", lambda path: bootstrap)
    monkeypatch.setattr(app, "initialize_layout", Mock())
    supervisor = Mock(return_value=0)
    monkeypatch.setattr(launcher, "_launch", supervisor)
    with pytest.raises(SystemExit) as result:
        app.main()
    assert result.value.code == 0
    supervisor.assert_called_once_with(None, bootstrap)


def test_release_uses_root_notices_and_keeps_tools_separate(tmp_path):
    """Run the spec's real post-collection file copies without requiring Windows."""
    from types import SimpleNamespace

    source, output = tmp_path / "source", tmp_path / "dist"
    (source / "tools").mkdir(parents=True)
    output.mkdir()
    for name in ("livetranslate-ui.exe", "WebView2Loader.dll"):
        (source / "tools" / name).write_bytes(b"runtime")
    notices = "THIRD-PARTY-NOTICES.txt"
    (source / notices).write_bytes(b"root notices")
    project = Path(__file__).resolve().parents[1]
    runpy.run_path(str(project / "LiveTranslate.spec"), init_globals={
        "SPECPATH": str(source), "Analysis": Mock(), "PYZ": Mock(), "EXE": Mock(),
        "COLLECT": Mock(return_value=SimpleNamespace(name=str(output))),
    })
    assert (output / notices).read_bytes() == b"root notices"
    assert not (output / "tools" / notices).exists()
    assert (output / "tools" / "WebView2Loader.dll").is_file()
