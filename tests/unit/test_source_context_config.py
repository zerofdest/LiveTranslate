"""Model activation routes committed context and role flags to Translator."""
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from livetranslate.pipeline import controller
from livetranslate.translation.prompts import OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE
from livetranslate.config.defaults import API_MODEL_DEFAULTS


@pytest.mark.parametrize("profile", [OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE])
@pytest.mark.parametrize("turns", [None, 0, 5])
def test_active_model_context_and_role_routing(monkeypatch, profile, turns):
    factory = Mock()
    monkeypatch.setattr(controller, "Translator", factory)
    monkeypatch.setattr(controller, "clear_history", Mock())
    app = SimpleNamespace(
        _overlay=None, _panel=None, _target_language="en",
        _translation_lock=threading.Lock(), _active_translation_model=None,
        _config={"translation": {"max_tokens": 256, "temperature": 0.3}},
    )
    model = {"name": "test", "model": "test", "api_base": "http://localhost/v1",
             "api_key": "", "prompt_profile": profile, "no_system_role": True,
             "streaming": True}
    if turns is not None:
        model["context_turns"] = turns
    controller.LiveTranslateApp._on_model_changed(app, model)
    factory.return_value.set_context_turns.assert_called_once_with(
        API_MODEL_DEFAULTS["context_turns"] if turns is None else turns)
    assert "streaming" not in factory.call_args.kwargs
    assert ("no_system_role" in factory.call_args.kwargs) == (profile == OPENAI_PROFILE)
    if profile == OPENAI_PROFILE:
        assert factory.call_args.kwargs["no_system_role"] is True
