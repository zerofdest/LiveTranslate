"""Startup diagnostics with no Qt or native DLLs."""
import contextlib
import json
import tempfile
import io
import os
import subprocess
import sys
from pathlib import Path
import threading
import time
import unittest
from unittest.mock import patch

from livetranslate import startup
from livetranslate.config.ipc import SettingsChannel


class StartupCriticalPathTests(unittest.TestCase):
    def test_bootstrap_and_local_translator_leave_heavy_imports_for_their_callers(self):
        code = """
import sys
from livetranslate import app
assert not {"numpy", "PyQt6", "livetranslate.gui", "livetranslate.launcher"} & sys.modules.keys()
from livetranslate.translation.translator import Translator, PLAMO_PROFILE, HYMT_PROFILE
for profile in (PLAMO_PROFILE, HYMT_PROFILE):
    translator = Translator("http://127.0.0.1/v1/chat/completions", "none", "test", prompt_profile=profile)
    assert translator._client is None
assert not {"openai", "httpx"} & sys.modules.keys()
"""
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_gui_progress_continues_while_supervisor_ack_is_blocked(self):
        trace = startup.StartupTrace(time.perf_counter_ns(), local_model=True)
        received, release = threading.Event(), threading.Event()
        requests = []

        def dispatch(message):
            requests.append(message["action"])
            received.set()
            if not release.wait(2):
                raise OSError("test did not release supervisor")
            trace.mark_many(message["events"])
            return {}

        output = io.StringIO()
        with SettingsChannel(dispatch) as channel, contextlib.redirect_stdout(output):
            env = {**channel.environment(), startup.ORIGIN_ENV: str(trace.origin)}
            with patch.dict(os.environ, env), startup.collect_gui_startup() as publish:
                try:
                    for event in startup.REQUIRED:
                        startup.mark(event)
                    startup.gui_step("Pipeline start returned")
                    self.assertEqual(requests, [])
                    publish()
                    self.assertTrue(received.wait(1))
                    self.assertFalse(trace.ready.is_set())
                    self.assertEqual(requests, ["startup_events"])
                finally:
                    release.set()
            # GUI trace delivery cannot make a local model ready.
            self.assertFalse(trace.ready.is_set())
            trace.mark("llama.cpp model ready")

        self.assertTrue(trace.ready.is_set())
        self.assertIn("Pipeline start returned", output.getvalue())
        self.assertEqual(output.getvalue().count("Total startup duration"), 1)

    def test_removed_recording_settings_and_directories(self):
        from livetranslate import paths
        from livetranslate.config.normalize import startup_values
        from livetranslate.config.settings import _load_saved_settings, _save_settings

        retired = {"auto_save_transcript": True, "save_asr_audio": True}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "settings.json"
            original = {**retired, "timeout": 9}
            path.write_text(json.dumps(original), encoding="utf-8")
            self.assertEqual(_load_saved_settings(path), {"timeout": 9})
            effective = startup_values(original)
            self.assertFalse(retired.keys() & effective.keys())
            self.assertEqual(json.loads(path.read_text()), original)
            self.assertTrue(_save_settings(original, path))
            self.assertEqual(json.loads(path.read_text()), {"timeout": 9})
            self.assertEqual(original, {**retired, "timeout": 9})

            directories = {key: root / key.lower() for key in (
                "DATA_DIR", "MODEL_DIR", "GLOSSARY_DIR", "ASSET_DIR", "LOG_DIR")}
            with patch.multiple(paths, **directories):
                paths.initialize_layout()
            self.assertTrue(all(p.is_dir() for p in directories.values()))
            self.assertFalse((directories["DATA_DIR"] / "asr_audio").exists())
            self.assertFalse((directories["DATA_DIR"] / "transcripts").exists())

    def test_startup_failure_flushes_partial_gui_timeline(self):
        trace = startup.StartupTrace(time.perf_counter_ns())
        with contextlib.redirect_stdout(io.StringIO()), patch.dict(os.environ), patch.object(startup, "_local_trace", trace):
            os.environ.pop(startup.ORIGIN_ENV, None)
            with self.assertRaisesRegex(RuntimeError, "simulated GUI error"):
                with startup.collect_gui_startup():
                    startup.mark("GUI initialization started")
                    startup.mark("FAILED: GUI: simulated GUI error")
                    raise RuntimeError("simulated GUI error")
        self.assertIn("GUI initialization started", trace.events)
        self.assertTrue(trace.failed.is_set())
        self.assertFalse(trace.ready.is_set())


if __name__ == "__main__":
    unittest.main()
