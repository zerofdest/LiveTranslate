"""Validate the exact prompt and token diagnostics without a model or Terminal."""

import json
import os
import socket
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from livetranslate.translation.hymt import diagnostics
from livetranslate.translation import translator as tm


class HyMTDiagnosticsTests(unittest.TestCase):
    def test_console_relay_transmits_complete_unicode_blocks(self):
        relay = diagnostics.ConsoleRelay()
        self.addCleanup(relay.close)
        control, terminal = socket.socketpair()
        self.addCleanup(control.close)
        self.addCleanup(terminal.close)
        relay.start(control)
        terminal.settimeout(2)
        prompt = "<｜hy_User｜>[Source Text]\n日本語\n" + "字" * 24000 + "<｜hy_Assistant｜>"
        # Read concurrently because this block may exceed the socket buffer.
        import threading
        received = []
        def receive():
            with terminal.makefile("rb") as stream:
                received.append(json.loads(stream.readline()))
                received.append(json.loads(stream.readline()))
        reader = threading.Thread(target=receive)
        reader.start()
        with patch.dict(os.environ, relay.environment()):
            label = diagnostics.begin(prompt)
            diagnostics.report_usage(label, SimpleNamespace(prompt_tokens=31, completion_tokens=9, total_tokens=40))
        reader.join(3)
        self.assertFalse(reader.is_alive())
        self.assertEqual(received, [
            f"{label} BEGIN PROMPT\n{prompt}\n{label} END PROMPT",
            f"{label} prompt_tokens=31 completion_tokens=9 total_tokens=40",
        ])

    def test_managed_server_tab_prints_relayed_blocks_and_stops(self):
        import contextlib
        import io
        import sys
        import tempfile
        import threading
        from pathlib import Path
        from livetranslate.launcher import _run_server_tab

        with tempfile.TemporaryDirectory() as root, \
             socket.create_server(("127.0.0.1", 0)) as listener:
            script = Path(root) / "fake_server.py"
            script.write_text("import time; time.sleep(60)", encoding="utf-8")
            listener.settimeout(3)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                worker = threading.Thread(
                    target=_run_server_tab, args=(listener.getsockname()[1], "test-token"),
                    daemon=True)
                worker.start()
                control, _ = listener.accept()
                with control:
                    control.settimeout(3)
                    with control.makefile("rb") as stream:
                        self.assertEqual(stream.readline(), b"test-token\n")
                        control.sendall((json.dumps([sys.executable, "-u", str(script)]) + "\n").encode())
                        self.assertTrue(stream.readline().startswith(b"started "))
                        relay = diagnostics.ConsoleRelay()
                        try:
                            relay.start(control)
                            with patch.dict(os.environ, relay.environment()):
                                label = diagnostics.begin("完整\n<｜hy_Assistant｜>")
                                diagnostics.report_usage(label, SimpleNamespace(
                                    prompt_tokens=25, completion_tokens=5, total_tokens=30))
                        finally:
                            relay.close()
                        control.shutdown(socket.SHUT_WR)
                        self.assertEqual(stream.readline(), b"stopped\n")
                worker.join(3)
                self.assertFalse(worker.is_alive())
            self.assertIn(f"{label} BEGIN PROMPT\n完整\n<｜hy_Assistant｜>\n{label} END PROMPT", output.getvalue())
            self.assertIn(f"{label} prompt_tokens=25 completion_tokens=5 total_tokens=30", output.getvalue())

    def test_usage_fallback_and_missing_counts(self):
        with patch.object(diagnostics, "console") as console:
            diagnostics.report_usage("A", SimpleNamespace(prompt_tokens=12, completion_tokens=2))
            console.assert_called_once_with("A prompt_tokens=12 completion_tokens=2 total_tokens=14")
            console.reset_mock()
            diagnostics.report_usage("B", None)
            console.assert_called_once_with("B prompt_tokens=N/A completion_tokens=N/A total_tokens=N/A")
            console.reset_mock()
            diagnostics.report_usage("C", SimpleNamespace(prompt_tokens=0, completion_tokens=0, total_tokens=0))
            console.assert_called_once_with("C prompt_tokens=0 completion_tokens=0 total_tokens=0")

    def test_translation_reports_actual_prompt_and_server_usage(self):
        client = Mock()
        usage = SimpleNamespace(prompt_tokens=19, completion_tokens=3, total_tokens=22)
        client.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(text="translation")], usage=usage)
        with patch.object(tm, "make_openai_client", return_value=client):
            t = tm.Translator("http://127.0.0.1:9999/v1", "", "test",
                              prompt_profile=tm.HYMT_PROFILE, thinking_style="off")
        with patch.object(diagnostics, "begin", return_value="label") as begin, \
             patch.object(diagnostics, "report_usage") as report:
            self.assertEqual(t.translate("元の文", "ja"), "translation")
            begin.assert_called_once_with(client.completions.create.call_args.kwargs["prompt"])
            report.assert_called_once_with("label", usage)
            client.chat.completions.create.assert_not_called()

    def test_unavailable_console_does_not_raise(self):
        with patch.dict(os.environ, {diagnostics.ENV_PORT: "bad", diagnostics.ENV_TOKEN: "test"}):
            diagnostics.console("diagnostic")


if __name__ == "__main__":
    unittest.main()
