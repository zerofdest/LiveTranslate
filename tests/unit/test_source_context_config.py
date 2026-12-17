"""Headless regression tests for the actual API settings save/apply paths."""

import ast
import logging
import threading
import unittest
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
from types import SimpleNamespace
from unittest.mock import Mock

ROOT = PACKAGE_DIR


def load_method(filename, class_name, method_name, namespace=None):
    """Load the real method without requiring Windows audio or Qt."""
    path = ROOT / filename
    tree = ast.parse(path.read_text(encoding="utf-8"))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
    method = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == method_name)
    ns = dict(namespace or {})
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), ns)
    return ns[method_name]


class SourceContextConfigTests(unittest.TestCase):
    def test_model_dialog_persists_zero_explicitly(self):
        get_data = load_method("ui/dialogs.py", "ModelEditDialog", "get_data")
        dialog = Mock()
        dialog._proxy_mode.currentIndex.return_value = 0
        dialog._name.text.return_value = "test"
        dialog._api_base.text.return_value = "http://localhost/v1"
        dialog._api_key.text.return_value = ""
        dialog._model.text.return_value = "test-model"
        dialog._no_system_role.isChecked.return_value = True
        dialog._thinking_style.currentData.return_value = "auto"
        dialog._json_response.isChecked.return_value = False
        dialog._input_price.value.return_value = 0
        dialog._output_price.value.return_value = 0
        dialog._adv_rows = {}
        dialog._parse_extra_body.return_value = (True, {})
        for turns in (0, 1, 20):
            dialog._context_turns.value.return_value = turns
            data = get_data(dialog)
            self.assertEqual(data["context_turns"], turns)
            self.assertTrue(data["no_system_role"])
            self.assertNotIn("streaming", data)

    def test_active_model_context_and_role_routing(self):
        from livetranslate.translation.prompts import OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE, translation_prompts
        for profile in (OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE):
            for turns in (None, 0, 5):
                with self.subTest(profile=profile, turns=turns):
                    factory = Mock()
                    method = load_method("pipeline/controller.py", "LiveTranslateApp", "_on_model_changed", {
                        "Translator": factory, "log": logging.getLogger(__name__),
                        "OPENAI_PROFILE": OPENAI_PROFILE, "PLAMO_PROFILE": PLAMO_PROFILE,
                        "clear_history": Mock(), "translation_prompts": translation_prompts,
                        "target_language_selection": lambda lang, model=None: lang,
                    })
                    app = SimpleNamespace(_overlay=None, _panel=None, _target_language="en",
                                          _translation_lock=threading.Lock(), _active_translation_model=None,
                                          _config={"translation": {"context_turns": 10, "max_tokens": 256,
                                                                   "temperature": 0.3}})
                    model = {"name": "test", "model": "test", "api_base": "http://localhost/v1",
                             "api_key": "", "prompt_profile": profile, "no_system_role": True, "streaming": True}
                    if turns is not None:
                        model["context_turns"] = turns
                    method(app, model)
                    factory.return_value.set_context_turns.assert_called_once_with(turns or 0)
                    self.assertNotIn("streaming", factory.call_args.kwargs)
                    if profile == OPENAI_PROFILE:
                        self.assertTrue(factory.call_args.kwargs["no_system_role"])
                    else:
                        self.assertNotIn("no_system_role", factory.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
