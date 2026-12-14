import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import dependency_mode as modes


@pytest.fixture
def environment(tmp_path, monkeypatch):
    ready = tmp_path / ".venv" / ".livetranslate-ready"
    ready.parent.mkdir()
    settings = tmp_path / "user_settings.json"
    (tmp_path / "config.yaml").write_text("asr:\n  asr_engine: funasr\n")
    monkeypatch.setattr(modes, "ROOT", tmp_path)
    monkeypatch.setattr(modes, "READY", ready)
    monkeypatch.setattr(modes, "SETTINGS", settings)
    return ready, settings


def test_crispasr_install_overrides_old_local_engine(environment):
    ready, settings = environment
    ready.write_text("crispasr\n")
    assert modes.startup_engine() == "crispasr"
    settings.write_text('{"asr_engine": "funasr"}')
    assert modes.startup_engine() == "crispasr"


def test_legacy_markers_respect_saved_engine(environment):
    ready, settings = environment
    for marker in ("normal", "2026-12-01T12:00:00"):
        ready.write_text(marker)
        assert not modes.is_crispasr_install()
        assert modes.startup_engine() == "funasr"
    settings.write_text('{"asr_engine": "crispasr"}')
    assert modes.startup_engine() == "crispasr"


def test_install_success_commits_crispasr_after_installer(environment, monkeypatch):
    ready, settings = environment
    ready.write_text("normal")
    settings.write_text(json.dumps({"asr_engine": "funasr", "models": [{"name": "keep"}]}))
    calls = []

    def run(args, **kwargs):
        calls.append("install")
        assert json.loads(settings.read_text())["asr_engine"] == "funasr"
        assert args[args.index("-Mode") + 1] == "crispasr"
        ready.write_text("crispasr")
        return SimpleNamespace(returncode=0)

    def launch(args, **kwargs):
        calls.append("launch")
        assert json.loads(settings.read_text()) == {"asr_engine": "crispasr", "models": [{"name": "keep"}]}
        return 0

    monkeypatch.setattr(modes.subprocess, "run", run)
    monkeypatch.setattr(modes.subprocess, "call", launch)
    assert modes.install_crispasr_and_restart() == 0
    assert calls == ["install", "launch"]


@pytest.mark.parametrize("returncode,marker", [(1, None), (0, None), (0, "normal")])
def test_install_failure_does_not_commit_or_restart(environment, monkeypatch, returncode, marker):
    ready, settings = environment
    settings.write_text('{"asr_engine": "funasr"}')
    if marker:
        ready.write_text(marker)
    monkeypatch.setattr(modes.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=returncode))
    monkeypatch.setattr(modes.subprocess, "call", lambda *a, **k: pytest.fail("Unexpected restart"))
    with pytest.raises(RuntimeError):
        modes.install_crispasr_and_restart()
    assert json.loads(settings.read_text())["asr_engine"] == "funasr"


def test_crispasr_requirements_are_only_client_dependencies():
    requirements = Path("requirements-crispasr.txt").read_text().splitlines()
    names = {line.split(">=")[0].lower() for line in requirements if line and not line.startswith("#")}
    assert names == {"numpy", "pyyaml", "httpx", "websockets", "openai", "psutil", "pyaudiowpatch", "pyqt6"}


def test_vad_state_can_be_constructed_without_torch(monkeypatch):
    import builtins
    import importlib
    real_import = builtins.__import__

    def no_torch(name, *args, **kwargs):
        if name == "torch" or name.startswith("torch."):
            raise AssertionError("Unexpected torch import")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_torch)
    import vad_processor
    importlib.reload(vad_processor)
    assert vad_processor.VADProcessor()._model is None


@pytest.mark.parametrize("old,new,accept,expected", [
    ("funasr", "whisper", True, ["autosave"]),
    ("whisper", "crispasr", False, ["confirm"]),
    ("whisper", "crispasr", True, ["confirm", "save", "install"]),
])
def test_engine_selection_confirmation_without_qt(old, new, accept, expected):
    # Exercise the real slot without a Windows-only Qt/audio environment.
    import ast
    from types import SimpleNamespace
    module = ast.parse(Path("control_panel.py").read_text(encoding="utf-8"))
    cls = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == "ControlPanel")
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_on_engine_selected")
    events = []
    combo = SimpleNamespace(current=new, blocked=False)
    combo.currentData = lambda: combo.current
    combo.findData = lambda engine: engine
    combo.setCurrentIndex = lambda index: setattr(combo, "current", index)
    def block(value):
        previous = combo.blocked
        combo.blocked = value
        return previous
    combo.blockSignals = block
    def question(*args):
        assert combo.current == old
        events.append("confirm")
        return 1 if accept else 2
    message_box = SimpleNamespace(StandardButton=SimpleNamespace(Yes=1, No=2), question=question)
    scope = {"QMessageBox": message_box, "t": lambda x: x,
             "_save_settings": lambda settings: events.append("save")}
    exec(compile(ast.Module(body=[method], type_ignores=[]), "control_panel.py", "exec"), scope)
    panel = SimpleNamespace(_current_settings={"asr_engine": old}, _asr_engine=combo,
                            _save_timer=SimpleNamespace(isActive=lambda: False),
                            _auto_save=lambda: events.append("autosave"),
                            crispasr_install_requested=SimpleNamespace(emit=lambda: events.append("install")))
    scope["_on_engine_selected"](panel)
    assert events == expected
    assert panel._current_settings["asr_engine"] == old
    assert combo.current == (old if new == "crispasr" else new)
