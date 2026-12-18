"""Headless integration tests; no real model, Qt, OpenAI SDK, or GPU required."""
import io
import json
import tempfile
import threading
import unittest
from contextlib import contextmanager, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
from unittest.mock import patch

from livetranslate.translation.plamo import (client as plamo_client, gateway as plamo_gateway,
    glossary as plamo_glossary, history as plamo_history, prompt as plamo_prompt)
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command
from livetranslate.translation.local.catalog import PLAMO_MODELS


@contextmanager
def serving(server):
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        thread.join(3)
        server.server_close()


class FakeLlama(BaseHTTPRequestHandler):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, data))
        response = (self.server.responses.pop(0) if self.server.responses else {
            "choices": [{"text": "Translated", "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 42, "completion_tokens": 3},
        })
        payload = json.dumps(response).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_):
        pass


class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.history = self.root / "history.txt"
        self.glossary = self.root / "terms.txt"
        self.output = self.root / "glossary.json"
        self.settings = self.root / "user_settings.json"
        plamo_history.reset_history(2, self.history)

    def config(self, glossary=True, prompt="custom {source_lang} to {target_lang}", path=None, *, force=False):
        previous = json.loads(self.settings.read_text())["llama_cpp_local"] if self.settings.exists() else {}
        local = {"glossary_path": str(path or self.glossary) if glossary else ""}
        error = plamo_glossary.prepare_glossary_settings(local, previous, self.output, force=force)
        self.settings.write_text(json.dumps({
            "translation_prompts": {"plamo3": prompt},
            "llama_cpp_local": local,
            "timeout": 3,
        }), encoding="utf-8")
        return error

    def backend(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
        server.requests = []
        server.responses = []
        return server

    def gateway(self, backend):
        service = plamo_gateway.PlamoService(backend.server_port, "test-model", settings_path=self.settings,
                                 history_path=self.history, glossary_output=self.output)
        return plamo_gateway.make_server(0, service)

    def request(self, gateway, q="ぶいすぽ", sl="ja", tl="zh-TW"):
        return plamo_client.request_google(f"http://127.0.0.1:{gateway.server_port}/translate", q, sl, tl, 3)

    def test_flusher_url_and_get_response(self):
        from urllib.parse import quote
        from urllib.request import urlopen

        self.assertEqual(plamo_client.flusher_url(9999, "auto", "zh-hant"),
                         "http://127.0.0.1:9999/translate?q=$q&sl=auto&tl=zh-hant")
        self.config(glossary=False)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            url = plamo_client.flusher_url(gateway.server_port, "ja", "zh-hant")
            with urlopen(url.replace("$q", quote("日本 & +", safe="")), timeout=3) as response:
                result = json.load(response)
            self.assertEqual(result["sentences"], [{"trans": "Translated"}])
            self.assertEqual(result["src"], "ja")

    def test_history_last_line_count_duplicate_and_zero(self):
        for text in ["one", "two", "three", "three"]:
            plamo_history.record_source(text, 2, self.history)
        self.assertEqual(self.history.read_text(), "2\none\ntwo\nthree\nthree\n")
        self.assertEqual(plamo_history.read_source_history("three", self.history), "two\nthree")
        self.assertEqual(plamo_history.read_source_history("two", self.history), "")
        plamo_history.record_source("four\r\nfive", 0, self.history)
        self.assertEqual(self.history.read_text(), "0\none\ntwo\nthree\nthree\nfour five\n")
        self.assertEqual(plamo_history.read_source_history("four five", self.history), "")
        plamo_history.record_source("six", 3, self.history)
        self.assertEqual(plamo_history.read_source_history("six", self.history), "three\nthree\nfour five")
        with self.history.open("a", encoding="utf-8") as stream:
            stream.write("partial")
        self.assertEqual(plamo_history.read_source_history("partial", self.history), "")

    def test_request_body_is_exactly_three_fields(self):
        from urllib.parse import parse_qs
        from unittest.mock import Mock
        with patch.object(plamo_client, "_request", Mock(return_value={})) as request:
            plamo_client.request_google("http://localhost:7777/translate", "日本 & +", "JA", "zh-TW", 3)
            host, port, path, body, content_type, timeout = request.call_args.args
            self.assertEqual((host, port, path, content_type, timeout),
                             ("localhost", 7777, "/translate", "application/x-www-form-urlencoded", 3))
            self.assertEqual(parse_qs(body.decode()), {"q": ["日本 & +"], "sl": ["JA"], "tl": ["zh-TW"]})

    def test_full_http_pipeline_exact_pfml_and_glossary(self):
        self.glossary.write_text("# comment\n\nぶいすぽ,VSPO!\n無関係,unrelated\n", encoding="utf-8-sig")
        self.config()
        for item in ("old", "first", "second", "ぶいすぽ"):
            plamo_history.record_source(item, 2, self.history)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            result = self.request(gateway)
            self.assertEqual(result["sentences"], [{"trans": "Translated"}])
            self.assertEqual(result["usage"], {"prompt_tokens": 42, "completion_tokens": 3})
            path, body = backend.requests[-1]
            self.assertEqual(path, "/v1/completions")
            self.assertEqual(set(body), {"model", "prompt", "stop"})
            self.assertEqual(body["prompt"].count(plamo_prompt.BOS), 1)
            self.assertTrue(body["prompt"].startswith(plamo_prompt.BOS + plamo_prompt.TAG))
            self.assertEqual(body["prompt"],
                plamo_prompt.BOS + plamo_prompt.TAG + "dataset" + plamo_prompt.MSG + "translation" +
                plamo_prompt.TAG + "context" + plamo_prompt.MSG + "custom {source_lang} to {target_lang}\nfirst\nsecond" +
                plamo_prompt.TAG + "glossary" + plamo_prompt.INDEX + "ぶいすぽ" + plamo_prompt.ITEM + "VSPO!" +
                plamo_prompt.TAG + "input" + plamo_prompt.KEY + "lang" + plamo_prompt.VAL + "ja" + plamo_prompt.MSG + "ぶいすぽ" +
                plamo_prompt.TAG + "output" + plamo_prompt.KEY + "lang" + plamo_prompt.VAL + "zh-hant" + plamo_prompt.MSG)
            self.assertEqual(json.loads(self.output.read_text()), [
                {"source": "ぶいすぽ", "target": "VSPO!"}, {"source": "無関係", "target": "unrelated"}])
            self.request(gateway, q="different", sl="auto", tl="en")
            raw = backend.requests[-1][1]["prompt"]
            self.assertNotIn("first", raw)
            self.assertNotIn(plamo_prompt.TAG + "glossary", raw)
            self.assertIn(plamo_prompt.TAG + "input" + plamo_prompt.MSG + "different", raw)

    def test_gateway_reads_literal_context_prompt_on_every_request(self):
        self.config(glossary=False, prompt="First context")
        plamo_history.record_source("Previous", 2, self.history)
        plamo_history.record_source("Current", 2, self.history)
        prefix = plamo_prompt.BOS + plamo_prompt.TAG + "dataset" + plamo_prompt.MSG + "translation" + plamo_prompt.TAG + "context" + plamo_prompt.MSG
        suffix = (plamo_prompt.TAG + "input" + plamo_prompt.KEY + "lang" + plamo_prompt.VAL + "ja" + plamo_prompt.MSG + "Current"
                  + plamo_prompt.TAG + "output" + plamo_prompt.KEY + "lang" + plamo_prompt.VAL + "zh-hant" + plamo_prompt.MSG)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            for prompt, expected in (
                ("First context", "First context\nPrevious"),
                ("New {source_lang} {target_lang} {literal}", "New {source_lang} {target_lang} {literal}\nPrevious"),
                ("", "Previous"),
                (None, "Previous"),
                (plamo_prompt.TAG + "Context", "Context\nPrevious"),
            ):
                self.config(glossary=False, prompt=prompt)
                self.request(gateway, q="Current")
                self.assertEqual(backend.requests[-1][1]["prompt"], prefix + expected + suffix)

            # An external request cannot replace the committed description.
            self.config(glossary=False, prompt="Local description")
            from urllib.parse import urlencode
            plamo_client._request("127.0.0.1", gateway.server_port, "/translate",
                       urlencode({"q": "Current", "sl": "ja", "tl": "zh-TW",
                                  "prompt": "External override"}).encode("ascii"),
                       "application/x-www-form-urlencoded", 3)
            self.assertEqual(backend.requests[-1][1]["prompt"],
                             prefix + "Local description\nPrevious" + suffix)

            # No history means no appended newline; both empty keep the context tag.
            plamo_history.reset_history(0, self.history)
            self.request(gateway, q="Current")
            self.assertEqual(backend.requests[-1][1]["prompt"], prefix + "Local description" + suffix)
            self.config(glossary=False, prompt="")
            self.request(gateway, q="Current")
            self.assertEqual(backend.requests[-1][1]["prompt"], prefix + suffix)

    def test_plamo_prompt_hint_is_distinct_in_all_ui_languages(self):
        import yaml
        for code in ("en", "zh", "zh_TW", "ja"):
            strings = yaml.safe_load((RESOURCE_DIR / "locales" / (code + ".yaml")).read_text(encoding="utf-8"))
            self.assertNotIn("{source_lang}", strings["group_plamo_prompt"])
            self.assertNotIn("{target_lang}", strings["group_plamo_prompt"])
            self.assertTrue(strings["plamo_prompt_hint"])
            for key in ("group_system_prompt", "group_hymt_prompt"):
                self.assertIn("{source_lang}", strings[key])
                self.assertIn("{target_lang}", strings[key])

    def test_console_logs_exact_pfml_and_reported_token_usage(self):
        self.glossary.write_text("ぶいすぽ,VSPO!\n", encoding="utf-8")
        self.config()
        for text in ("過去の文", "ぶいすぽ"):
            plamo_history.record_source(text, 2, self.history)
        messages = io.StringIO()
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            backend.responses.append({
                "choices": [{"text": "Translated", "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 42, "completion_tokens": 3, "total_tokens": 45},
            })
            with redirect_stdout(messages):
                self.request(gateway)
                self.request(gateway, q="別の文", sl="auto", tl="en")
            output = messages.getvalue()
            for number, (_, body) in enumerate(backend.requests, 1):
                label = f"[PLaMo #{number}] attempt=1/2"
                self.assertIn(f"{label} BEGIN PFML3\n{body['prompt']}\n{label} END PFML3\n", output)
                self.assertIn(f"{label} prompt_tokens=42 completion_tokens=3 total_tokens=45", output)
            self.assertIn("過去の文", output)
            self.assertIn(plamo_prompt.TAG + "glossary" + plamo_prompt.INDEX + "ぶいすぽ" + plamo_prompt.ITEM + "VSPO!", output)
            self.assertIn(plamo_prompt.TAG + "input" + plamo_prompt.KEY + "lang" + plamo_prompt.VAL + "ja" + plamo_prompt.MSG + "ぶいすぽ", output)
            self.assertIn(plamo_prompt.TAG + "output" + plamo_prompt.KEY + "lang" + plamo_prompt.VAL + "zh-hant" + plamo_prompt.MSG, output)
            self.assertNotIn("request totals", output)  # No extra aggregate for a single attempt.

    def test_console_reports_retry_attempts_and_request_totals(self):
        self.config(glossary=False)
        messages = io.StringIO()
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            backend.responses.extend([
                {"choices": [{"text": "", "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 42, "completion_tokens": 1, "total_tokens": 43}},
                {"choices": [{"text": "Translated", "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 42, "completion_tokens": 3}},
            ])
            with redirect_stdout(messages):
                result = self.request(gateway)
            self.assertEqual(result["usage"], {"prompt_tokens": 84, "completion_tokens": 4})
            self.assertEqual(result["sentences"], [{"trans": "Translated"}])
            output = messages.getvalue()
            for number, (_, body) in enumerate(backend.requests, 1):
                label = f"[PLaMo #1] attempt={number}/2"
                self.assertIn(f"{label} BEGIN PFML3\n{body['prompt']}\n{label} END PFML3\n", output)
            self.assertIn("attempt=1/2 prompt_tokens=42 completion_tokens=1 total_tokens=43", output)
            self.assertIn("attempt=2/2 prompt_tokens=42 completion_tokens=3 total_tokens=45", output)
            self.assertIn("[PLaMo #1] request totals prompt_tokens=84 completion_tokens=4 total_tokens=88", output)

    def test_length_warning_preserves_partial_translation_without_retry(self):
        self.config(glossary=False)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            backend.responses.append({
                "choices": [{"text": "Partial", "finish_reason": "length"}],
                "usage": {"prompt_tokens": 42, "completion_tokens": 64},
            })
            result = self.request(gateway)
            self.assertEqual(result["sentences"], [{"trans": "Partial"}])
            self.assertEqual(result["usage"], {"prompt_tokens": 42, "completion_tokens": 64})
            self.assertEqual(result["warnings"], ["PLaMo: generation length limit (finish_reason=length)"])
            self.assertEqual(len(backend.requests), 1)
            self.assertNotIn("warnings", self.request(gateway))

    def test_empty_retry_failure_warns_and_preserves_original_fallback(self):
        self.config(glossary=False)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            backend.responses.extend([
                {"choices": [{"text": "", "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 10, "completion_tokens": 1}},
                {"choices": [{"text": plamo_prompt.TAG + " ", "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 10, "completion_tokens": 2}},
            ])
            result = self.request(gateway, q="Original")
            self.assertEqual(result["sentences"], [{"trans": "Original"}])
            self.assertEqual(result["usage"], {"prompt_tokens": 20, "completion_tokens": 3})
            self.assertEqual(result["warnings"], ["PLaMo: empty translation after retry"])
            self.assertEqual(len(backend.requests), 2)

    def test_combined_length_and_empty_warnings_are_request_local(self):
        self.config(glossary=False)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            backend.responses.extend([
                {"choices": [{"text": "", "finish_reason": "length"}]},
                {"choices": [{"text": "", "finish_reason": "length"}]},
            ])
            result = self.request(gateway)
            self.assertEqual(result["sentences"], [{"trans": "ぶいすぽ"}])
            self.assertEqual(result["warnings"], [
                "PLaMo: generation length limit (finish_reason=length)",
                "PLaMo: empty translation after retry",
            ])
            self.assertNotIn("warnings", self.request(gateway))

    def test_unknown_finish_reason_preserves_error_with_concise_message(self):
        self.config(glossary=False)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            for reason in ("content_filter", None):
                backend.responses.append({"choices": [{"text": "Ignored", "finish_reason": reason}]})
                with self.assertRaises(RuntimeError) as error:
                    self.request(gateway)
                self.assertEqual(str(error.exception),
                                 f"HTTP 502: Unexpected PLaMo finish_reason: {reason!r}")
            self.assertEqual(len(backend.requests), 2)

    def test_overlay_diagnostics_keep_translation_and_subtitle_unchanged(self):
        import ast
        import importlib.util
        import logging
        import sys
        import time
        from types import SimpleNamespace
        from unittest.mock import Mock

        # Use the real translator and application methods with mock UI objects.
        sdk = SimpleNamespace(OpenAI=Mock(), **{
            name: type(name, (Exception,), {}) for name in (
                "APIConnectionError", "APITimeoutError", "AuthenticationError", "APIStatusError")
        })
        with patch.dict(sys.modules, {"openai": sdk}):
            spec = importlib.util.spec_from_file_location("_test_plamo_translator", PACKAGE_DIR / "translation/translator.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            tree = ast.parse((PACKAGE_DIR / "pipeline/controller.py").read_text(encoding="utf-8"))
            cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                       and node.name == "LiveTranslateApp")
            methods = [node for node in cls.body if isinstance(node, ast.FunctionDef)
                       and node.name in ("_translate_primary", "_translate_extra_langs")]
            ns = dict(time=time, log=logging.getLogger(__name__),
                      RepetitionError=module.RepetitionError, t=lambda key: key)
            exec(compile(ast.Module(body=methods, type_ignores=[]), "pipeline/controller.py", "exec"), ns)
            app = SimpleNamespace(_overlay=Mock(), _subwin=Mock(), _transcript=Mock(),
                                  _translate_count=0, _asr_count=0, _total_prompt_tokens=0,
                                  _total_completion_tokens=0, _compute_cost=lambda: 0)
            app._subwin.isVisible.return_value = True
            app._translate_extra_langs = lambda *args: ns["_translate_extra_langs"](app, *args)
            self.config(glossary=False)
            with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
                translator = module.Translator(f"http://127.0.0.1:{gateway.server_port}/translate",
                                               "", "test", prompt_profile=module.PLAMO_PROFILE,
                                               target_language="zh-hant", thinking_style="off")
                def run(msg, extra=()):
                    ns["_translate_primary"](app, msg, "Original", "ja", translator, "zh-hant", set(extra))

                backend.responses.append({"choices": [{"text": "Partial", "finish_reason": "length"}]})
                run(1)
                self.assertEqual(app._overlay.update_translation.call_args.args[:2], (1, "Partial"))
                app._overlay.update_translation_diagnostics.assert_called_once_with(
                    1, "[error: PLaMo: generation length limit (finish_reason=length)]")
                app._transcript.write_translation.assert_called_once_with(1, "Partial")
                app._subwin.update_text.assert_called_once_with(
                    "Original", {"ja": "Original", "zh-hant": "Partial", "": "Partial"})

                app._overlay.reset_mock()
                app._subwin.reset_mock()
                app._transcript.reset_mock()
                backend.responses.extend([
                    {"choices": [{"text": "", "finish_reason": "stop"}]},
                    {"choices": [{"text": "", "finish_reason": "stop"}]},
                    {"choices": [{"text": "Extra partial", "finish_reason": "length"}]},
                ])
                run(2, ("en",))
                self.assertEqual(app._overlay.update_translation.call_args.args[:2], (2, "Original"))
                self.assertIn("empty translation after retry", app._overlay.update_translation_diagnostics.call_args.args[1])
                self.assertIn("en: PLaMo: generation length limit", app._overlay.update_translation_diagnostics.call_args.args[1])
                app._transcript.write_translation.assert_called_once_with(2, "Original")
                app._subwin.update_text.assert_called_once_with(
                    "Original", {"ja": "Original", "zh-hant": "Original", "": "Original", "en": "Extra partial"})

                app._overlay.reset_mock()
                app._transcript.reset_mock()
                app._subwin.reset_mock()
                run(3)
                app._overlay.update_translation_diagnostics.assert_not_called()
                self.assertEqual(translator.last_plamo_warnings, ())

                backend.responses.append({"choices": [{"text": "Ignored", "finish_reason": "other"}]})
                run(4)
                self.assertEqual(app._overlay.update_translation.call_args.args,
                                 (4, "[error: HTTP 502: Unexpected PLaMo finish_reason: 'other']", 0))
                app._transcript.finalize_no_translation.assert_called_once_with(4)
                self.assertEqual(app._subwin.update_text.call_count, 1)

                app._overlay.reset_mock()
                app._subwin.reset_mock()
                backend.responses.extend([
                    {"choices": [{"text": "Complete", "finish_reason": "stop"}]},
                    {"choices": [{"text": "", "finish_reason": "content_filter"}]},
                ])
                run(5, ("en",))
                self.assertEqual(app._overlay.update_translation.call_args.args[:2], (5, "Complete"))
                app._overlay.update_translation_diagnostics.assert_called_once_with(
                    5, "[error: en: HTTP 502: Unexpected PLaMo finish_reason: 'content_filter']")
                app._subwin.update_text.assert_called_once_with(
                    "Original", {"ja": "Original", "zh-hant": "Complete", "": "Complete"})

    def test_overlay_diagnostic_label_does_not_change_copied_translation(self):
        import ast
        from types import SimpleNamespace
        from unittest.mock import Mock
        tree = ast.parse((PACKAGE_DIR / "ui/widgets/chat_message.py").read_text(encoding="utf-8"))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                   and node.name == "ChatMessage")
        method = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                      and node.name == "set_translation_diagnostics")
        ns = {}
        exec(compile(ast.Module(body=[method], type_ignores=[]), "ui/overlay.py", "exec"), ns)
        msg = SimpleNamespace(_diagnostic_label=Mock(), _translated="Partial")
        ns["set_translation_diagnostics"](msg, "[error: test]")
        msg._diagnostic_label.setText.assert_called_once_with("[error: test]")
        msg._diagnostic_label.setVisible.assert_called_once_with(True)
        self.assertEqual(msg._translated, "Partial")
        ns["set_translation_diagnostics"](msg, "")
        msg._diagnostic_label.setVisible.assert_called_with(False)

    def test_console_does_not_invent_missing_usage(self):
        self.config(glossary=False)
        messages = io.StringIO()
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            backend.responses.extend([
                {"choices": [{"text": "Translated", "finish_reason": "stop"}],
                 "usage": {"total_tokens": 17}},
                {"choices": [{"text": "Translated", "finish_reason": "stop"}]},
            ])
            with redirect_stdout(messages):
                self.request(gateway)
                self.request(gateway)
            output = messages.getvalue()
            self.assertIn("[PLaMo #1] attempt=1/2 prompt_tokens=N/A completion_tokens=N/A total_tokens=17", output)
            self.assertIn("[PLaMo #2] attempt=1/2 prompt_tokens=N/A completion_tokens=N/A total_tokens=N/A", output)

    def test_glossary_only_validated_when_path_changes(self):
        self.glossary.write_text("ぶいすぽ,VSPO!\n", encoding="utf-8")
        self.assertIsNone(self.config())
        plamo_history.record_source("ぶいすぽ", 2, self.history)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            self.request(gateway)
            self.assertIn(plamo_prompt.TAG + "glossary", backend.requests[-1][1]["prompt"])
            self.glossary.write_text("bad", encoding="utf-8")
            # Updating unrelated settings, or translating, must not read the source.
            with patch.object(plamo_glossary, "parse_glossary", side_effect=AssertionError("Unexpected validation")):
                self.assertIsNone(self.config(prompt="new prompt"))
                self.glossary.unlink()
                self.request(gateway)
                self.assertIn(plamo_prompt.TAG + "glossary", backend.requests[-1][1]["prompt"])
            for i, malformed in enumerate(("wrong", "a,b,c", "a,", ",b")):
                path = self.root / f"invalid-{i}.txt"
                path.write_text(f"ぶいすぽ,VSPO!\n{malformed}\n", encoding="utf-8")
                self.assertIn("Glossary line 2", self.config(path=path))
                self.assertEqual(self.request(gateway)["sentences"][0]["trans"], "Translated")
                self.assertNotIn(plamo_prompt.TAG + "glossary", backend.requests[-1][1]["prompt"])
            replacement = self.root / "valid-new.txt"
            replacement.write_text("ぶいすぽ,New term\n", encoding="utf-8")
            self.assertIsNone(self.config(path=replacement))
            self.request(gateway)
            self.assertIn(plamo_prompt.ITEM + "New term", backend.requests[-1][1]["prompt"])
            self.config(glossary=False)
            self.request(gateway)
            self.assertNotIn(plamo_prompt.TAG + "glossary", backend.requests[-1][1]["prompt"])

    def test_update_same_path_refreshes_live_gateway_and_recovers_from_error(self):
        self.glossary.write_text("ぶいすぽ,Old term\n", encoding="utf-8")
        self.assertIsNone(self.config())
        first_revision = json.loads(self.settings.read_text())["llama_cpp_local"]["glossary_revision"]
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            self.request(gateway)
            self.assertIn(plamo_prompt.ITEM + "Old term", backend.requests[-1][1]["prompt"])
            self.glossary.write_text("ぶいすぽ,New term\n", encoding="utf-8")
            self.assertIsNone(self.config(force=True))
            updated = json.loads(self.settings.read_text())["llama_cpp_local"]
            self.assertNotEqual(updated["glossary_revision"], first_revision)
            self.assertTrue(updated["glossary_enabled"])
            self.assertEqual(json.loads(self.output.read_text()), [{"source": "ぶいすぽ", "target": "New term"}])
            # Update runs synchronously before the request, so the gateway must
            # only load the compiled result, never validate the source.
            with patch.object(plamo_glossary, "parse_glossary", side_effect=AssertionError("Unexpected validation")):
                self.request(gateway)
            raw = backend.requests[-1][1]["prompt"]
            self.assertIn(plamo_prompt.ITEM + "New term", raw)
            self.assertNotIn(plamo_prompt.ITEM + "Old term", raw)

            self.glossary.write_text("bad", encoding="utf-8")
            self.assertIn("Glossary line 1", self.config(force=True))
            self.request(gateway)
            self.assertNotIn(plamo_prompt.TAG + "glossary", backend.requests[-1][1]["prompt"])
            self.glossary.write_text("ぶいすぽ,Recovered\n", encoding="utf-8")
            self.assertIsNone(self.config(force=True))
            self.request(gateway)
            self.assertIn(plamo_prompt.ITEM + "Recovered", backend.requests[-1][1]["prompt"])

            self.assertIsNone(self.config(glossary=False, force=True))
            self.request(gateway)
            self.assertNotIn(plamo_prompt.TAG + "glossary", backend.requests[-1][1]["prompt"])

    def test_glossary_cache_does_not_reload_unchanged_json(self):
        self.glossary.write_text("ぶいすぽ,VSPO!\n", encoding="utf-8")
        self.config()
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            self.request(gateway)
            # The source and generated JSON are not accessed during steady-state requests.
            self.output.unlink()
            self.glossary.unlink()
            self.request(gateway)
            self.assertIn(plamo_prompt.ITEM + "VSPO!", backend.requests[-1][1]["prompt"])

    def test_fifo_records_one_preprocessed_source_before_all_targets(self):
        import ast
        from types import SimpleNamespace
        from unittest.mock import Mock
        path = PACKAGE_DIR / "pipeline/controller.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                   and node.name == "LiveTranslateApp")
        method = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                      and node.name == "_translate_segment")
        namespace = {}
        exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), namespace)
        calls = []
        def record(text):
            calls.append(("record", text))
            return plamo_history.record_source(text, 2, self.history)
        def primary(msg_id, text, source, translator, target, extra):
            calls.append(("request", text, source, target))
            self.assertEqual(self.history.read_text().splitlines()[-1], text)
            calls.extend(("extra", text, source, lang) for lang in sorted(extra))
        translator = SimpleNamespace(uses_plamo_gateway=True, record_plamo_source=record)
        app = SimpleNamespace(_translator=translator, _target_language="ja",
                              _translation_lock=threading.Lock(),
                              _subwin=Mock(), _translate_primary=primary)
        app._subwin.isVisible.return_value = True
        app._subwin.get_target_languages.return_value = {"ja", "en", "zh-hant"}
        namespace["_translate_segment"](app, 1, "first\nline", "ja")
        namespace["_translate_segment"](app, 2, "second", "ja")
        self.assertEqual(self.history.read_text(), "2\nfirst line\nsecond\n")
        self.assertEqual(calls, [
            ("record", "first\nline"), ("request", "first line", "ja", "ja"),
            ("extra", "first line", "ja", "en"), ("extra", "first line", "ja", "zh-hant"),
            ("record", "second"), ("request", "second", "ja", "ja"),
            ("extra", "second", "ja", "en"), ("extra", "second", "ja", "zh-hant"),
        ])

    def test_hymt_raw_completion_disables_automatic_bos(self):
        from livetranslate.translation.local.catalog import HYMT_18B_MODELS, HYMT_7B_MODELS
        for model in (*HYMT_18B_MODELS, *HYMT_7B_MODELS):
            settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {"model": model}}
            command = server_command(settings)
            self.assertEqual(command[command.index("--override-kv") + 1],
                             "tokenizer.ggml.add_bos_token=bool:false")

    def test_all_models_public_port_and_private_backend(self):
        from livetranslate.launcher import _prepare_plamo_gateway
        for model in PLAMO_MODELS:
            settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {
                "model": model, "port": 0, "host": "0.0.0.0",
            }}
            self.assertEqual(local_model_config(settings)["prompt_profile"], "plamo3")
            self.assertEqual(local_model_config(settings)["api_base"], "http://127.0.0.1:0/translate")
            argv, gateway = _prepare_plamo_gateway(server_command(settings))
            try:
                self.assertEqual(argv[argv.index("--host") + 1], "127.0.0.1")
                self.assertNotEqual(int(argv[argv.index("--port") + 1]), gateway.server_port)
                self.assertEqual(argv[argv.index("--alias") + 1], model)
                self.assertEqual(argv.count("--override-kv"), 1)
                self.assertEqual(argv[argv.index("--override-kv") + 1],
                                 "tokenizer.ggml.add_bos_token=bool:false")
            finally:
                gateway.server_close()


if __name__ == "__main__":
    unittest.main()
