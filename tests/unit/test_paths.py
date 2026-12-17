"""Canonical portable path resolution."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from livetranslate import paths
from livetranslate.config import settings
from livetranslate.translation.plamo import gateway, glossary, history
from livetranslate.translation.local import config


@pytest.fixture
def layout(tmp_path, monkeypatch):
    root = tmp_path / "Portable app 字幕"
    root.mkdir()
    # A separate app root keeps test files isolated from the repository.
    data = root / "data"
    resources = root / "livetranslate" / "resources"
    mapping = {
        "APP_DIR": root,
        "DATA_DIR": data,
        "PYCACHE_DIR": root / "__pycache__",
        "TOOLS_DIR": root / "tools",
        "MODEL_DIR": root / "models",
        "SETTINGS_FILE": data / "user_settings.json",
        "LOG_DIR": data / "logs",
        "TRANSCRIPT_DIR": data / "transcripts",
        "ASSET_DIR": data / "assets",
        "GLOSSARY_DIR": data / "glossary",
        "PLAMO_GLOSSARY_FILE": data / "glossary.json",
        "PLAMO_HISTORY_FILE": data / "plamo_source_history.txt",
        "RESOURCE_DIR": resources,
    }
    for name, value in mapping.items():
        monkeypatch.setattr(paths, name, value)
    return root


def test_all_production_modules_share_one_layout():
    assert settings.SETTINGS_FILE == paths.SETTINGS_FILE == gateway.SETTINGS_PATH
    assert glossary.GLOSSARY_JSON_PATH == paths.PLAMO_GLOSSARY_FILE == gateway.GLOSSARY_JSON_PATH
    assert history.HISTORY_PATH == paths.PLAMO_HISTORY_FILE == gateway.HISTORY_PATH
    assert paths.PLAMO_HISTORY_FILE == paths.DATA_DIR / "plamo_source_history.txt"
    assert paths.PLAMO_GLOSSARY_FILE == paths.DATA_DIR / "glossary.json"
    assert paths.PYCACHE_DIR == paths.APP_DIR / "__pycache__"
    assert config.DEFAULT_MODEL_DIR == paths.MODEL_DIR
    assert paths.DEFAULT_CONFIG_FILE.is_file()
    assert (paths.LOCALE_DIR / "zh_TW.yaml").is_file()
    assert (paths.CHANGELOG_DIR / "zh_TW.md").is_file()


def test_paths_ignore_working_directory(layout, tmp_path, monkeypatch):
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    monkeypatch.chdir(foreign)
    assert paths.resolve_user_path("data/assets/example.png") == layout / "data/assets/example.png"
    external = tmp_path / "external model.gguf"
    assert paths.resolve_user_path(external) == external
    cmd = config.server_command({
        "translation_backend": config.LOCAL_BACKEND,
        config.LOCAL_BACKEND: {"llama_path": "legacy llama", "model_path": "models"},
    })
    assert Path(cmd[0]).parent == layout / "legacy llama"
    assert Path(cmd[2]).parent == layout / "models"


def test_initialize_layout_ignores_old_locations(layout):
    root_files = {
        "user_settings.json": '{"models": []}',
        "glossary.json": '[]',
        "plamo_source_history.txt": "3\nprivate\n",
        "config.yaml": "audio: {}",
    }
    for name, content in root_files.items():
        (layout / name).write_text(content, encoding="utf-8")
    for name in ("logs", "transcripts"):
        (layout / name).mkdir()
        (layout / name / "old.txt").write_text("keep", encoding="utf-8")
    old_runtime = layout / "runtime" / "plamo"
    old_runtime.mkdir(parents=True)
    runtime_history = old_runtime / "source_history.txt"
    runtime_history.write_text("7\nold\n", encoding="utf-8")
    old_glossary = old_runtime / "glossary.json"
    old_glossary.write_text("[]", encoding="utf-8")
    old_history = paths.RESOURCE_DIR / "plamo_source_history.txt"
    old_history.parent.mkdir(parents=True)
    old_history.write_text("6\nold source\n", encoding="utf-8")
    paths.initialize_layout()
    assert not paths.SETTINGS_FILE.exists()
    assert not paths.PLAMO_GLOSSARY_FILE.exists()
    assert not paths.PLAMO_HISTORY_FILE.exists()
    assert list(paths.LOG_DIR.iterdir()) == []
    assert list(paths.TRANSCRIPT_DIR.iterdir()) == []
    for name, content in root_files.items():
        assert (layout / name).read_text() == content
    assert runtime_history.read_text() == "7\nold\n"
    assert old_glossary.read_text() == "[]"
    assert old_history.read_text() == "6\nold source\n"
    assert paths.DEFAULT_LLAMA_DIR == paths.LLAMA_DIR


def test_fresh_layout_does_not_create_user_settings_before_first_run(layout):
    paths.initialize_layout()
    assert paths.LOG_DIR.is_dir()
    assert not (layout / "runtime").exists()
    assert not paths.SETTINGS_FILE.exists()
    assert not paths.PLAMO_HISTORY_FILE.exists()


def test_launcher_rebuilds_missing_committed_glossary(layout, monkeypatch):
    from livetranslate import launcher

    paths.initialize_layout()
    source = layout / "data/glossary/terms.txt"
    source.write_text("a,b\n", encoding="utf-8")
    saved = {config.LOCAL_BACKEND: {
        "glossary_path": str(source), "glossary_revision": "old",
        "glossary_prepared_path": str(source), "glossary_enabled": True,
        "context_turns": 2,
    }}
    paths.SETTINGS_FILE.write_text(json.dumps(saved), encoding="utf-8")
    monkeypatch.setattr(launcher, "SETTINGS_FILE", paths.SETTINGS_FILE)
    monkeypatch.setattr(launcher, "PLAMO_GLOSSARY_FILE", paths.PLAMO_GLOSSARY_FILE)
    paths.PLAMO_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    paths.PLAMO_HISTORY_FILE.write_text("5\nold source\n", encoding="utf-8")
    monkeypatch.setattr(launcher, "clear_history", lambda **kw: history.clear_history(paths.PLAMO_HISTORY_FILE, **kw))
    launcher._prepare_committed_plamo()
    after = json.loads(paths.SETTINGS_FILE.read_text())[config.LOCAL_BACKEND]
    assert after["glossary_enabled"]
    assert after["glossary_revision"] != "old"
    assert json.loads(paths.PLAMO_GLOSSARY_FILE.read_text()) == [{"source": "a", "target": "b"}]
    assert paths.PLAMO_HISTORY_FILE.read_text() == "5\n"
    launcher._prepare_committed_plamo()
    assert json.loads(paths.SETTINGS_FILE.read_text())[config.LOCAL_BACKEND] == after



def test_current_history_is_left_to_activation_and_exit(layout):
    paths.PLAMO_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    paths.PLAMO_HISTORY_FILE.write_text("4\ncurrent session\n", encoding="utf-8")
    paths.initialize_layout()
    assert paths.PLAMO_HISTORY_FILE.read_text() == "4\ncurrent session\n"


def test_launcher_creates_history_from_committed_context(layout, monkeypatch):
    from livetranslate import launcher

    paths.initialize_layout()
    paths.SETTINGS_FILE.write_text(json.dumps({config.LOCAL_BACKEND: {
        "context_turns": 6, "glossary_path": "uncommitted.txt",
    }}), encoding="utf-8")
    monkeypatch.setattr(launcher, "SETTINGS_FILE", paths.SETTINGS_FILE)
    monkeypatch.setattr(launcher, "PLAMO_GLOSSARY_FILE", paths.PLAMO_GLOSSARY_FILE)
    monkeypatch.setattr(launcher, "clear_history",
                        lambda **kw: history.clear_history(paths.PLAMO_HISTORY_FILE, **kw))
    launcher._prepare_committed_plamo()
    assert paths.PLAMO_HISTORY_FILE.read_text() == "6\n"
    assert not paths.PLAMO_GLOSSARY_FILE.exists()


def test_launcher_python_processes_use_project_cache():
    from livetranslate import launcher

    prefix = f"pycache_prefix={paths.PYCACHE_DIR}"
    assert launcher._python_module_command("livetranslate.app") == [
        sys.executable, "-X", prefix, "-m", "livetranslate.app",
    ]
    terminal = launcher._terminal_tab("wt.exe", "window", "llama.cpp", "--server-tab", "123", "token")
    assert terminal[-8:] == [
        sys.executable, "-X", prefix, "-m", "livetranslate",
        "--server-tab", "123", "token",
    ]


def test_python_cache_is_generated_under_one_directory(tmp_path):
    prefix = tmp_path / "cache root" / "__pycache__"
    probe = tmp_path / "probe"
    probe.mkdir()
    (probe / "cache_probe.py").write_text("value = 42\n", encoding="utf-8")
    subprocess.run([
        sys.executable, "-X", f"pycache_prefix={prefix}", "-c",
        "import cache_probe; assert cache_probe.value == 42",
    ], cwd=probe, check=True)
    assert not (probe / "__pycache__").exists()
    assert list(prefix.rglob("cache_probe.*.pyc"))
