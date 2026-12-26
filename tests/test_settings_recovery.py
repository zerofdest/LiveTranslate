"""A broken settings file must never be mistaken for a successful empty load."""
from pathlib import Path
from unittest.mock import Mock

import pytest

from livetranslate import launcher
from livetranslate.config import settings as store
from livetranslate.config.service import SettingsService


@pytest.fixture
def target(tmp_path, monkeypatch):
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher, "DATA_DIR", tmp_path)
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    monkeypatch.setattr(launcher.subprocess, "call", Mock(side_effect=AssertionError("Unexpected setup")))
    monkeypatch.setattr(launcher.subprocess, "Popen", Mock(side_effect=AssertionError("Unexpected GUI")))
    return path


def test_absent_and_valid_empty_settings_are_distinct(target):
    assert launcher._load_bootstrap() == {"saved": {}, "exists": False}
    target.write_bytes(b"\xef\xbb\xbf{}")
    assert launcher._load_bootstrap() == {"saved": {}, "exists": True}


@pytest.mark.parametrize("broken", [b"", b"\xff", b'{"private":"private-value"', b"[]", b'{"timeout":NaN}'])
def test_declining_recovery_prevents_all_startup_writes(target, monkeypatch, broken):
    target.write_bytes(broken)
    dialog = Mock(return_value=False)
    monkeypatch.setattr(launcher, "_settings_dialog", dialog)
    assert launcher._launch(None) == 1
    assert dialog.call_count == 1 and dialog.call_args.kwargs["confirm"]
    assert str(target) in dialog.call_args.args[0]
    assert "private-value" not in dialog.call_args.args[0]
    assert target.read_bytes() == broken
    assert list(target.parent.iterdir()) == [target]
    with pytest.raises(store.SettingsReadError):
        SettingsService(path=target)


def test_confirmed_recovery_backs_up_exact_bytes_before_setup_even_if_setup_cancelled(target, monkeypatch):
    raw = b'\xff\x00{"broken"'
    target.write_bytes(raw)
    dialog = Mock(return_value=True)
    monkeypatch.setattr(launcher, "_settings_dialog", dialog)

    def setup(argv, **kwargs):
        assert argv[-1] == "livetranslate.first_run"
        assert not target.exists()
        backup, = target.parent.glob(target.name + ".*.bak")
        assert backup.read_bytes() == raw and str(backup) in dialog.call_args.args[0]
        return 0

    monkeypatch.setattr(launcher.subprocess, "call", setup)
    assert launcher._launch(None) == 0
    assert not target.exists()
    backup, = target.parent.glob("*.bak")
    assert backup.read_bytes() == raw


def test_unreadable_files_are_never_reset_even_with_confirmation(target, monkeypatch):
    target.write_bytes(b"{}")
    dialog = Mock(return_value=True)
    monkeypatch.setattr(launcher, "_settings_dialog", dialog)
    read = Path.read_bytes

    def denied(path):
        if path == target:
            raise PermissionError("permission denied")
        return read(path)

    monkeypatch.setattr(Path, "read_bytes", denied)
    assert launcher._launch(None) == 1
    assert dialog.call_count == 1 and not dialog.call_args.kwargs.get("confirm")
    with pytest.raises(store.SettingsReadError):
        store._save_settings({"overlay_x": 5}, target)
    assert read(target) == b"{}"
    assert list(target.parent.iterdir()) == [target]


@pytest.mark.parametrize("changed", [False, True])
def test_failed_or_stale_backup_never_enters_setup(target, monkeypatch, changed):
    target.write_bytes(b"{")

    def dialog(message, *, confirm=False):
        if confirm and changed:
            target.write_bytes(b'{"timeout": 6}')
        return True

    def fail_rename(*args):
        raise PermissionError("backup unavailable")

    monkeypatch.setattr(launcher, "_settings_dialog", dialog)
    if not changed:
        monkeypatch.setattr(Path, "rename", fail_rename)
    assert launcher._launch(None) == 1
    assert target.read_bytes() == (b'{"timeout": 6}' if changed else b"{")
    assert list(target.parent.iterdir()) == [target]


def test_corruption_after_startup_prevents_position_autosaves_and_notifications(target):
    target.write_bytes(b'{"overlay_x": 4}')
    service = SettingsService(path=target)
    persisted = Mock()
    service.persisted_changed.connect(persisted)
    target.write_bytes(b'{"external":')
    assert not service.commit_changes({"overlay_x": 99}, origin="geometry")
    assert target.read_bytes() == b'{"external":'
    assert not list(target.parent.glob("*.tmp"))
    assert service.get("overlay_x") == 4 and service.revision == 0
    persisted.assert_not_called()
    target.write_bytes(b'{"overlay_x": 4}')
    assert service.commit_changes({"overlay_x": 5}, origin="geometry")
    assert store._load_saved_settings(target)["overlay_x"] == 5


def test_direct_gui_launch_stops_before_model_initialization(target, monkeypatch):
    from livetranslate import app

    target.write_bytes(b"not JSON")
    monkeypatch.delenv(app.LAUNCHED_ENV, raising=False)
    monkeypatch.setattr(app, "SETTINGS_FILE", target)
    monkeypatch.setattr(app, "_run_app", Mock(side_effect=AssertionError("Unexpected runtime")))
    dialog = Mock(return_value=False)
    monkeypatch.setattr(launcher, "_settings_dialog", dialog)
    with pytest.raises(SystemExit) as exc:
        app.main()
    assert exc.value.code == 1 and dialog.call_count == 1
    assert target.read_bytes() == b"not JSON"


def test_corrupt_settings_after_first_run_do_not_start_normal_gui(target, monkeypatch):
    def setup(*args, **kwargs):
        target.write_bytes(b'{"timeout":')
        return launcher.RESTART_EXIT_CODE

    monkeypatch.setattr(launcher.subprocess, "call", setup)
    dialog = Mock(return_value=False)
    monkeypatch.setattr(launcher, "_settings_dialog", dialog)
    assert launcher._launch(None) == 1
    assert dialog.call_count == 1
    assert target.read_bytes() == b'{"timeout":'
