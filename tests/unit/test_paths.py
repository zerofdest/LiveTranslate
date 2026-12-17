"""Portable path resolution and backwards-compatible layout migration."""

import json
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
    # A separate app root keeps migrated files isolated from the repository.
    data = root / "data"
    runtime = root / "runtime" / "plamo"
    mapping = {
        "APP_DIR": root,
        "DATA_DIR": data,
        "RUNTIME_DIR": runtime.parent,
        "TOOLS_DIR": root / "tools",
        "MODEL_DIR": root / "models",
        "SETTINGS_FILE": data / "user_settings.json",
        "LOG_DIR": data / "logs",
        "TRANSCRIPT_DIR": data / "transcripts",
        "ASSET_DIR": data / "assets",
        "GLOSSARY_DIR": data / "glossary",
        "PLAMO_RUNTIME_DIR": runtime,
        "PLAMO_GLOSSARY_FILE": runtime / "glossary.json",
        "PLAMO_HISTORY_FILE": runtime / "source_history.txt",
    }
    for name, value in mapping.items():
        monkeypatch.setattr(paths, name, value)
    return root


def test_all_production_modules_share_one_layout():
    assert settings.SETTINGS_FILE == paths.SETTINGS_FILE == gateway.SETTINGS_PATH
    assert glossary.GLOSSARY_JSON_PATH == paths.PLAMO_GLOSSARY_FILE == gateway.GLOSSARY_JSON_PATH
    assert history.HISTORY_PATH == paths.PLAMO_HISTORY_FILE == gateway.HISTORY_PATH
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


def test_migrate_legacy_settings_and_glossary_once(layout):
    old_settings = {"models": [{"name": "custom"}],
                    "llama_cpp_local": {"glossary_path": "terms.txt",
                        "glossary_enabled": True, "glossary_revision": "old"}}
    (layout / "user_settings.json").write_text(json.dumps(old_settings), encoding="utf-8")
    (layout / "glossary.json").write_text('[{"source":"a","target":"b"}]', encoding="utf-8")
    (layout / "plamo_source_history.txt").write_text("3\nprivate\n", encoding="utf-8")
    for name in ("logs", "transcripts"):
        (layout / name).mkdir()
        (layout / name / "old.txt").write_text("keep", encoding="utf-8")

    paths.initialize_layout()
    assert json.loads(paths.SETTINGS_FILE.read_text()) == old_settings
    assert json.loads(paths.PLAMO_GLOSSARY_FILE.read_text()) == [{"source": "a", "target": "b"}]
    assert not paths.PLAMO_HISTORY_FILE.exists()
    assert (paths.LOG_DIR / "old.txt").read_text() == "keep"
    assert (paths.TRANSCRIPT_DIR / "old.txt").read_text() == "keep"
    assert (layout / "user_settings.json").exists()

    paths.SETTINGS_FILE.write_text('{"updated": true}', encoding="utf-8")
    paths.PLAMO_GLOSSARY_FILE.write_text("[]", encoding="utf-8")
    paths.initialize_layout()
    assert json.loads(paths.SETTINGS_FILE.read_text()) == {"updated": True}
    assert paths.PLAMO_GLOSSARY_FILE.read_text() == "[]"


def test_fresh_layout_does_not_create_user_settings_before_first_run(layout):
    paths.initialize_layout()
    assert paths.LOG_DIR.is_dir()
    assert paths.PLAMO_RUNTIME_DIR.is_dir()
    assert not paths.SETTINGS_FILE.exists()


def test_legacy_config_remains_optional_override(layout):
    assert paths.config_file() == paths.DEFAULT_CONFIG_FILE
    legacy = layout / "config.yaml"
    legacy.write_text("audio: {}\n", encoding="utf-8")
    assert paths.config_file() == legacy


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
    monkeypatch.setattr(launcher, "reset_history", lambda turns: history.reset_history(turns, paths.PLAMO_HISTORY_FILE))
    launcher._prepare_committed_plamo()
    after = json.loads(paths.SETTINGS_FILE.read_text())[config.LOCAL_BACKEND]
    assert after["glossary_enabled"]
    assert after["glossary_revision"] != "old"
    assert json.loads(paths.PLAMO_GLOSSARY_FILE.read_text()) == [{"source": "a", "target": "b"}]
    assert paths.PLAMO_HISTORY_FILE.read_text() == "2\n"
    launcher._prepare_committed_plamo()
    assert json.loads(paths.SETTINGS_FILE.read_text())[config.LOCAL_BACKEND] == after
