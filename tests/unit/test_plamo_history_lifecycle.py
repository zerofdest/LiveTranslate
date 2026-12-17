"""PLaMo history lifecycle tests without Windows audio or Qt."""

import logging
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate import launcher
from livetranslate.translation.plamo import history
from livetranslate.translation.prompts import (
    HYMT_PROFILE, OPENAI_PROFILE, PLAMO_PROFILE, translation_prompts,
)
from tests.unit.test_source_context_config import load_method


@pytest.mark.parametrize("header", ["0", "3", "20"])
def test_clear_preserves_only_context_count(tmp_path, header):
    path = tmp_path / "plamo_source_history.txt"
    path.write_bytes(f"{header}\r\nfirst\r\nsecond\r\n".encode())
    assert history.clear_history(path)
    assert path.read_bytes() == f"{header}\n".encode()
    assert history.clear_history(path)
    assert path.read_bytes() == f"{header}\n".encode()


def test_clear_does_not_create_missing_history(tmp_path):
    path = tmp_path / "resources" / "plamo_source_history.txt"
    assert not history.clear_history(path)
    assert not path.exists()
    assert not path.parent.exists()


@pytest.mark.parametrize("turns", [0, 3, 20])
def test_activation_creates_missing_history(tmp_path, turns):
    path = tmp_path / "resources" / "plamo_source_history.txt"
    assert history.clear_history(path, context_turns=turns)
    assert path.read_text() == f"{turns}\n"
    assert history.clear_history(path, context_turns=1)
    assert path.read_text() == f"{turns}\n"


def test_clear_with_invalid_history_header(tmp_path):
    path = tmp_path / "plamo_source_history.txt"
    path.write_bytes(b"invalid\nprivate\n")
    assert history.clear_history(path)
    assert path.read_bytes() == b""
    history.record_source("new segment", 2, path)
    assert path.read_text() == "2\nnew segment\n"


def test_model_activation_clears_only_on_entry_or_different_plamo_model(tmp_path):
    path = tmp_path / "plamo_source_history.txt"
    path.write_text("7\nprevious session\n", encoding="utf-8")
    clear = Mock(side_effect=lambda **kw: history.clear_history(path, **kw))
    method = load_method("pipeline/controller.py", "LiveTranslateApp", "_on_model_changed", {
        "Translator": Mock(), "log": logging.getLogger(__name__),
        "OPENAI_PROFILE": OPENAI_PROFILE, "PLAMO_PROFILE": PLAMO_PROFILE,
        "translation_prompts": translation_prompts, "clear_history": clear,
        "target_language_selection": lambda lang, model=None: lang,
    })
    app = SimpleNamespace(
        _overlay=None, _panel=None, _target_language="en",
        _translation_lock=threading.Lock(), _active_translation_model=None,
        _config={"translation": {"max_tokens": 256, "temperature": 0.3}},
    )

    def select(profile, model="test-model", turns=2):
        method(app, {"name": model, "model": model, "api_base": "http://localhost",
                     "api_key": "", "prompt_profile": profile, "context_turns": turns})

    select(OPENAI_PROFILE)
    select(HYMT_PROFILE)
    assert clear.call_count == 0
    assert path.read_text() == "7\nprevious session\n"
    select(PLAMO_PROFILE)
    assert path.read_text() == "7\n"
    history.record_source("current session", 2, path)
    select(PLAMO_PROFILE, turns=4)
    assert clear.call_count == 1
    assert path.read_text() == "2\ncurrent session\n"
    select(HYMT_PROFILE)
    assert path.read_text() == "2\ncurrent session\n"
    select(PLAMO_PROFILE)
    assert path.read_text() == "2\n"
    history.record_source("another model", 2, path)
    select(PLAMO_PROFILE, model="other-model")
    assert path.read_text() == "2\n"
    assert clear.call_count == 3
    path.unlink()
    select(HYMT_PROFILE)
    assert not path.exists()
    select(PLAMO_PROFILE, turns=11)
    assert path.read_text() == "11\n"


def test_launcher_cleans_after_abnormal_exit_even_with_non_plamo_backend(tmp_path, monkeypatch):
    path = tmp_path / "plamo_source_history.txt"
    child = Mock()
    child.wait.return_value = 1
    child.poll.return_value = 1
    path.write_text("6\nprivate\n", encoding="utf-8")
    monkeypatch.setattr(launcher, "_saved_command", lambda: None)
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    monkeypatch.setattr(launcher.subprocess, "Popen", Mock(return_value=child))
    monkeypatch.setattr(launcher, "clear_history", lambda: history.clear_history(path))
    assert launcher._launch(None) == 1
    assert path.read_text() == "6\n"
