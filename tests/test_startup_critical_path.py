"""Startup diagnostics and transcript behavior with no Qt or native DLLs."""
import contextlib
import io
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from livetranslate import startup
from livetranslate.config.ipc import SettingsChannel
from livetranslate.storage.transcripts import TranscriptWriter


class StartupCriticalPathTests(unittest.TestCase):
    def test_bootstrap_and_local_translator_leave_heavy_imports_for_their_callers(self):
        code = """
import sys
from livetranslate import app
assert not {"numpy", "PyQt6", "livetranslate.gui", "livetranslate.launcher"} & sys.modules.keys()
from livetranslate.translation.translator import Translator, PLAMO_PROFILE, HYMT_PROFILE
for profile in (PLAMO_PROFILE, HYMT_PROFILE):
    translator = Translator("http://127.0.0.1/translate", "none", "test", prompt_profile=profile)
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

    def test_transcript_files_begin_with_first_data(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "transcripts"
            writer = TranscriptWriter(folder)
            try:
                writer.set_enabled(True)
                writer.finalize_no_translation(0)
                self.assertFalse(folder.exists())
                writer.set_enabled(False)
                writer.write_original(1, "12:00:00", "discarded")
                self.assertFalse(folder.exists())
                writer.set_enabled(True)
                writer.write_original(2, "12:00:01", "original")
                writer.write_translation(2, "translation")
            finally:
                writer.close()

            paths = writer.session_paths()
            self.assertEqual(set(paths), {"original", "translation", "all"})
            self.assertIn("[12:00:01] original\n  -> translation", Path(paths["all"]).read_text(encoding="utf-8"))
            self.assertNotIn("discarded", Path(paths["original"]).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
