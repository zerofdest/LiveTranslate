"""Headless integration tests; no real model, Qt, OpenAI SDK, or GPU required."""
import io
import json
import tempfile
import threading
import unittest
from contextlib import contextmanager, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import plamo_bridge as p
from llama_config import LOCAL_BACKEND, local_model_config, server_command
from llama_downloads import PLAMO_MODELS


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
        p.reset_history(2, self.history)

    def config(self, glossary=True, prompt="custom {source_lang} to {target_lang}", path=None, *, force=False):
        previous = json.loads(self.settings.read_text())["llama_cpp_local"] if self.settings.exists() else {}
        local = {"glossary_path": str(path or self.glossary) if glossary else ""}
        error = p.prepare_glossary_settings(local, previous, self.output, force=force)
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
        service = p.PlamoService(backend.server_port, "test-model", settings_path=self.settings,
                                 history_path=self.history, glossary_output=self.output)
        return p.make_server(0, service)

    def request(self, gateway, q="ぶいすぽ", sl="ja", tl="zh-TW"):
        return p.request_google(f"http://127.0.0.1:{gateway.server_port}/translate", q, sl, tl, 3)

    def test_history_last_line_count_duplicate_and_zero(self):
        for text in ["one", "two", "three", "three"]:
            p.record_source(text, 2, self.history)
        self.assertEqual(self.history.read_text(), "2\none\ntwo\nthree\nthree\n")
        self.assertEqual(p.read_source_history("three", self.history), "two\nthree")
        self.assertEqual(p.read_source_history("two", self.history), "")
        p.record_source("four\r\nfive", 0, self.history)
        self.assertEqual(self.history.read_text(), "0\none\ntwo\nthree\nthree\nfour five\n")
        self.assertEqual(p.read_source_history("four five", self.history), "")
        p.record_source("six", 3, self.history)
        self.assertEqual(p.read_source_history("six", self.history), "three\nthree\nfour five")
        with self.history.open("a", encoding="utf-8") as stream:
            stream.write("partial")
        self.assertEqual(p.read_source_history("partial", self.history), "")

    def test_request_body_is_exactly_three_fields(self):
        from urllib.parse import parse_qs
        from unittest.mock import Mock
        with patch.object(p, "_request", Mock(return_value={})) as request:
            p.request_google("http://localhost:7777/translate", "日本 & +", "JA", "zh-TW", 3)
            host, port, path, body, content_type, timeout = request.call_args.args
            self.assertEqual((host, port, path, content_type, timeout),
                             ("localhost", 7777, "/translate", "application/x-www-form-urlencoded", 3))
            self.assertEqual(parse_qs(body.decode()), {"q": ["日本 & +"], "sl": ["JA"], "tl": ["zh-TW"]})

    def test_full_http_pipeline_exact_pfml_and_glossary(self):
        self.glossary.write_text("# comment\n\nぶいすぽ,VSPO!\n無関係,unrelated\n", encoding="utf-8-sig")
        self.config()
        for item in ("old", "first", "second", "ぶいすぽ"):
            p.record_source(item, 2, self.history)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            result = self.request(gateway)
            self.assertEqual(result["sentences"], [{"trans": "Translated"}])
            self.assertEqual(result["usage"], {"prompt_tokens": 42, "completion_tokens": 3})
            path, body = backend.requests[-1]
            self.assertEqual(path, "/v1/completions")
            self.assertEqual(set(body), {"model", "prompt", "stop"})
            self.assertEqual(body["prompt"].count(p.BOS), 1)
            self.assertTrue(body["prompt"].startswith(p.BOS + p.TAG))
            self.assertEqual(body["prompt"],
                p.BOS + p.TAG + "dataset" + p.MSG + "translation" +
                p.TAG + "context" + p.MSG + "custom ja to zh-hant\nfirst\nsecond" +
                p.TAG + "glossary" + p.INDEX + "ぶいすぽ" + p.ITEM + "VSPO!" +
                p.TAG + "input" + p.KEY + "lang" + p.VAL + "ja" + p.MSG + "ぶいすぽ" +
                p.TAG + "output" + p.KEY + "lang" + p.VAL + "zh-hant" + p.MSG)
            self.assertEqual(json.loads(self.output.read_text()), [
                {"source": "ぶいすぽ", "target": "VSPO!"}, {"source": "無関係", "target": "unrelated"}])
            self.request(gateway, q="different", sl="auto", tl="en")
            raw = backend.requests[-1][1]["prompt"]
            self.assertNotIn("first", raw)
            self.assertNotIn(p.TAG + "glossary", raw)
            self.assertIn(p.TAG + "input" + p.MSG + "different", raw)

    def test_console_logs_exact_pfml_and_reported_token_usage(self):
        self.glossary.write_text("ぶいすぽ,VSPO!\n", encoding="utf-8")
        self.config()
        for text in ("過去の文", "ぶいすぽ"):
            p.record_source(text, 2, self.history)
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
            self.assertIn(p.TAG + "glossary" + p.INDEX + "ぶいすぽ" + p.ITEM + "VSPO!", output)
            self.assertIn(p.TAG + "input" + p.KEY + "lang" + p.VAL + "ja" + p.MSG + "ぶいすぽ", output)
            self.assertIn(p.TAG + "output" + p.KEY + "lang" + p.VAL + "zh-hant" + p.MSG, output)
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
        p.record_source("ぶいすぽ", 2, self.history)
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            self.request(gateway)
            self.assertIn(p.TAG + "glossary", backend.requests[-1][1]["prompt"])
            self.glossary.write_text("bad", encoding="utf-8")
            # Updating unrelated settings, or translating, must not read the source.
            with patch.object(p, "parse_glossary", side_effect=AssertionError("Unexpected validation")):
                self.assertIsNone(self.config(prompt="new prompt"))
                self.glossary.unlink()
                self.request(gateway)
                self.assertIn(p.TAG + "glossary", backend.requests[-1][1]["prompt"])
            for i, malformed in enumerate(("wrong", "a,b,c", "a,", ",b")):
                path = self.root / f"invalid-{i}.txt"
                path.write_text(f"ぶいすぽ,VSPO!\n{malformed}\n", encoding="utf-8")
                self.assertIn("Glossary line 2", self.config(path=path))
                self.assertEqual(self.request(gateway)["sentences"][0]["trans"], "Translated")
                self.assertNotIn(p.TAG + "glossary", backend.requests[-1][1]["prompt"])
            replacement = self.root / "valid-new.txt"
            replacement.write_text("ぶいすぽ,New term\n", encoding="utf-8")
            self.assertIsNone(self.config(path=replacement))
            self.request(gateway)
            self.assertIn(p.ITEM + "New term", backend.requests[-1][1]["prompt"])
            self.config(glossary=False)
            self.request(gateway)
            self.assertNotIn(p.TAG + "glossary", backend.requests[-1][1]["prompt"])

    def test_update_same_path_refreshes_live_gateway_and_recovers_from_error(self):
        self.glossary.write_text("ぶいすぽ,Old term\n", encoding="utf-8")
        self.assertIsNone(self.config())
        first_revision = json.loads(self.settings.read_text())["llama_cpp_local"]["glossary_revision"]
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            self.request(gateway)
            self.assertIn(p.ITEM + "Old term", backend.requests[-1][1]["prompt"])
            self.glossary.write_text("ぶいすぽ,New term\n", encoding="utf-8")
            self.assertIsNone(self.config(force=True))
            updated = json.loads(self.settings.read_text())["llama_cpp_local"]
            self.assertNotEqual(updated["glossary_revision"], first_revision)
            self.assertTrue(updated["glossary_enabled"])
            self.assertEqual(json.loads(self.output.read_text()), [{"source": "ぶいすぽ", "target": "New term"}])
            # Update runs synchronously before the request, so the gateway must
            # only load the compiled result, never validate the source.
            with patch.object(p, "parse_glossary", side_effect=AssertionError("Unexpected validation")):
                self.request(gateway)
            raw = backend.requests[-1][1]["prompt"]
            self.assertIn(p.ITEM + "New term", raw)
            self.assertNotIn(p.ITEM + "Old term", raw)

            self.glossary.write_text("bad", encoding="utf-8")
            self.assertIn("Glossary line 1", self.config(force=True))
            self.request(gateway)
            self.assertNotIn(p.TAG + "glossary", backend.requests[-1][1]["prompt"])
            self.glossary.write_text("ぶいすぽ,Recovered\n", encoding="utf-8")
            self.assertIsNone(self.config(force=True))
            self.request(gateway)
            self.assertIn(p.ITEM + "Recovered", backend.requests[-1][1]["prompt"])

            self.assertIsNone(self.config(glossary=False, force=True))
            self.request(gateway)
            self.assertNotIn(p.TAG + "glossary", backend.requests[-1][1]["prompt"])

    def test_glossary_cache_does_not_reload_unchanged_json(self):
        self.glossary.write_text("ぶいすぽ,VSPO!\n", encoding="utf-8")
        self.config()
        with serving(self.backend()) as backend, serving(self.gateway(backend)) as gateway:
            self.request(gateway)
            # The source and generated JSON are not accessed during steady-state requests.
            self.output.unlink()
            self.glossary.unlink()
            self.request(gateway)
            self.assertIn(p.ITEM + "VSPO!", backend.requests[-1][1]["prompt"])

    def test_fifo_records_one_preprocessed_source_before_all_targets(self):
        import ast
        from types import SimpleNamespace
        from unittest.mock import Mock
        path = p.APP_DIR / "main.py"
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
            return p.record_source(text, 2, self.history)
        def primary(msg_id, text, source, translator, target, extra):
            calls.append(("request", text, source, target))
            self.assertEqual(self.history.read_text().splitlines()[-1], text)
            calls.extend(("extra", text, source, lang) for lang in sorted(extra))
        translator = SimpleNamespace(uses_plamo_gateway=True, record_plamo_source=record)
        app = SimpleNamespace(_translator=translator, _target_language="ja",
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

    def test_bos_override_not_applied_to_hymt(self):
        from llama_downloads import HYMT_18B_MODELS, HYMT_7B_MODELS
        for model in (*HYMT_18B_MODELS, *HYMT_7B_MODELS):
            settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {"model": model}}
            self.assertNotIn("--override-kv", server_command(settings))

    def test_all_models_public_port_and_private_backend(self):
        from launch_livetranslate import _prepare_plamo_gateway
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
