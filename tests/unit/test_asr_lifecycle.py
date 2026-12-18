"""Headless checks for actual startup scheduling and ASR startup settings."""
import ast
from pathlib import Path
import unittest

from livetranslate.asr.local_settings import (
    CRISPASR_SETTINGS, asr_restart_key, parse_crispasr_version, version_status,
    DEFAULTS, ASR_DEFAULT, VAD_DEFAULT,
)
from livetranslate.paths import APP_DIR, PACKAGE_DIR


class ASRLifecycleTest(unittest.TestCase):
    def test_start_bat_managed_launcher_and_ordered_initialization(self):
        self.assertIn("-m livetranslate", (APP_DIR / "_start.bat").read_text())
        source = PACKAGE_DIR / "app.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        callback = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                        and n.name == "_initialize_and_start")
        calls = []
        namespace = {"_deferred_init": lambda: calls.append("settings"),
                     "on_start": lambda: calls.append("models")}
        exec(compile(ast.Module(body=[callback], type_ignores=[]), str(source), "exec"), namespace)
        namespace["_initialize_and_start"]()
        self.assertEqual(calls, ["settings", "models"])
        scheduled = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                     and isinstance(n.func, ast.Attribute) and n.func.attr == "singleShot"
                     and any(isinstance(a, ast.Name) and a.id == "_initialize_and_start" for a in n.args)]
        self.assertEqual(len(scheduled), 1)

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

    def test_original_cli_release_version_check(self):
        for value, expected in (("0.8.59", "crispasr_version_old"),
                                ("0.8.60", "crispasr_version_ok"),
                                ("0.8.61", "crispasr_version_unsupported"),
                                ("invalid", "crispasr_version_failed")):
            with self.subTest(version=value):
                self.assertEqual(version_status(parse_crispasr_version(f" version : {value}\n")), expected)


if __name__ == "__main__":
    unittest.main()
