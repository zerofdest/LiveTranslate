"""Headless checks for actual startup scheduling and ASR startup settings."""
import unittest

from livetranslate.asr.local_settings import (
    CRISPASR_SETTINGS, asr_restart_key,
    DEFAULTS, ASR_DEFAULT, VAD_DEFAULT,
)
from livetranslate.paths import APP_DIR


class ASRLifecycleTest(unittest.TestCase):
    def test_start_bat_uses_managed_module_entrypoint(self):
        self.assertIn("-m livetranslate", (APP_DIR / "_start.bat").read_text())

    def test_only_model_and_runtime_changes_in_restart_key(self):
        baseline = asr_restart_key({})
        changes = {"crispasr_path": "other_runtime", "asr_model": "haas-ja-v1.0",
                   "model_path": "other_asr", "vad_model_path": "other_vad"}
        for key, value in changes.items():
            with self.subTest(key=key):
                self.assertNotEqual(asr_restart_key({CRISPASR_SETTINGS: {key: value}}), baseline)
        self.assertEqual(asr_restart_key({"asr_language": "ja"}), baseline)
        for key, value in {"vad_threshold": .7, "neg_threshold": .3,
                           "vad_min_silence_duration_ms": 250, "max_speech": 6.5}.items():
            self.assertEqual(asr_restart_key({CRISPASR_SETTINGS: {key: value}}), baseline)
        from livetranslate.paths import CRISPASR_DIR, MODEL_DIR
        self.assertEqual(asr_restart_key({CRISPASR_SETTINGS: {
            "crispasr_path": str(CRISPASR_DIR), "model_path": "models",
            "vad_model_path": str(MODEL_DIR / ".." / "models"),
        }}), baseline)
        self.assertEqual(asr_restart_key({CRISPASR_SETTINGS: {
            **DEFAULTS, "asr_model": ASR_DEFAULT, "vad_model": VAD_DEFAULT, "port": 1234,
        }, "asr_language": "auto", "timeout": 40}), baseline)


def test_settings_initialized_before_startup():
    import ast
    from livetranslate.paths import PACKAGE_DIR

    tree = ast.parse((PACKAGE_DIR / "app.py").read_text(encoding="utf-8"))
    callback = next(node for node in ast.walk(tree)
                    if isinstance(node, ast.FunctionDef) and node.name == "_initialize_and_start")
    calls = [node.value.func.id for node in callback.body
             if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
             and isinstance(node.value.func, ast.Name)]
    assert calls.index("_deferred_init") < calls.index("on_start")
    scheduled = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Attribute) and node.func.attr == "singleShot"
                 and any(isinstance(arg, ast.Name) and arg.id == "_initialize_and_start"
                         for arg in node.args)]
    assert len(scheduled) == 1
