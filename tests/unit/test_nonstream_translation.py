"""Complete-response translation, migration, and benchmark regressions."""
import ast
import json
import threading
import unittest
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
from types import SimpleNamespace
from unittest.mock import Mock, patch

import livetranslate.translation.benchmark as benchmark

import livetranslate.translation.translator as translator

from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config
from livetranslate.translation.local.catalog import MODEL_ASSETS
from tests.unit.test_source_context_config import load_method


def response(text, prompt_tokens=12, completion_tokens=4):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=text))],
        usage=SimpleNamespace(prompt_tokens=prompt_tokens, completion_tokens=completion_tokens),
    )


class CompleteTranslationTests(unittest.TestCase):
    def make_translator(self, profile=translator.OPENAI_PROFILE, **kwargs):
        client = Mock()
        with patch.object(translator, "make_openai_client", return_value=client):
            t = translator.Translator("http://127.0.0.1:9/v1", "", "test",
                                      prompt_profile=profile, thinking_style="off", **kwargs)
        return t, client.chat.completions.create

    def test_every_profile_uses_one_complete_response(self):
        for profile in (translator.OPENAI_PROFILE, translator.HYMT_PROFILE):
            with self.subTest(profile=profile):
                advanced = {"stream": True, "stream_options": {"include_usage": True}, "seed": 123}
                t, create = self.make_translator(profile, extra_body=advanced)
                create.return_value = response("譯文")
                t.set_context_turns(2)
                self.assertEqual(t.translate("原文", "ja"), "譯文")
                create.assert_called_once()
                kwargs = create.call_args.kwargs
                self.assertIs(kwargs["stream"], False)
                self.assertNotIn("stream_options", kwargs)
                self.assertNotIn("stream", kwargs["extra_body"])
                self.assertNotIn("stream_options", kwargs["extra_body"])
                self.assertEqual(kwargs["extra_body"]["seed"], 123)
                self.assertTrue(advanced["stream"])  # Caller settings not mutated.
                self.assertEqual(t.last_usage, (12, 4))
                self.assertEqual(t._history, [] if profile == translator.HYMT_PROFILE else ["原文"])

                clone = t.with_target_language("en")
                self.assertEqual(clone.translate("次の文", "ja"), "譯文")
                self.assertIs(create.call_args.kwargs["stream"], False)
                self.assertEqual(create.call_count, 2)
                self.assertEqual(clone._history, [])

    def test_plamo_uses_google_reply_and_preserves_usage(self):
        t, create = self.make_translator(translator.PLAMO_PROFILE)
        with patch.object(translator, "request_google", return_value={
            "sentences": [{"trans": "譯文"}], "usage": {"prompt_tokens": 12, "completion_tokens": 4},
        }) as request:
            self.assertEqual(t.translate("原文", "ja"), "譯文")
            self.assertEqual(t.last_usage, (12, 4))
            self.assertEqual(t._history, [])
            self.assertEqual(t.with_target_language("en").translate("原文", "ja"), "譯文")
            self.assertEqual(request.call_args.args[3], "en")
            create.assert_not_called()

    def test_json_response_still_extracts_full_translation(self):
        t, create = self.make_translator(json_response=True)
        create.return_value = response('{"t":"譯文"}')
        t.set_context_turns(3)
        self.assertEqual(t.translate("原文", "ja"), "譯文")
        self.assertEqual(t._history, ["原文"])
        self.assertEqual(t.last_usage, (12, 4))
        self.assertEqual(create.call_args.kwargs["response_format"]["type"], "json_schema")

    def test_api_error_is_not_retried_or_added_to_history(self):
        t, create = self.make_translator()
        t.set_context_turns(3)
        create.side_effect = TimeoutError("test")
        with self.assertRaises(TimeoutError):
            t.translate("原文", "ja")
        create.assert_called_once()
        self.assertEqual(t._history, [])

    def test_repetitive_response_not_added_to_history(self):
        t, create = self.make_translator()
        t.set_context_turns(3)
        create.return_value = response("1234567890" * 6)
        with self.assertRaises(translator.RepetitionError):
            t.translate("原文", "ja")
        self.assertEqual(t._history, [])

    def test_local_configs_have_no_output_mode(self):
        for model in MODEL_ASSETS:
            self.assertNotIn("streaming", local_model_config({
                LOCAL_BACKEND: {"model": model, "streaming": True}
            }))


class SettingsMigrationTests(unittest.TestCase):
    def test_legacy_model_config_is_cleaned(self):
        path = PACKAGE_DIR / "config/migrations.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                    and n.name == "_remove_legacy_stream_options")
        ns = {"translation_extra_body": translator.translation_extra_body}
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), ns)
        settings = {"models": [
            {"name": "one", "streaming": True, "extra_body": {
                "stream": True, "stream_options": {"include_usage": True}, "seed": 4}},
            {"name": "two", "streaming": False, "extra_body": {"stream": False}},
            {"name": "three", "context_turns": 5},
        ]}
        ns["_remove_legacy_stream_options"](settings)
        self.assertEqual(settings["models"], [
            {"name": "one", "extra_body": {"seed": 4}},
            {"name": "two"},
            {"name": "three", "context_turns": 5},
        ])

    def test_advanced_json_cannot_restore_removed_output_mode(self):
        parse = load_method("ui/dialogs.py", "ModelEditDialog", "_parse_extra_body",
                            {"json": json, "translation_extra_body": translator.translation_extra_body})
        dialog = Mock()
        dialog._adv_extra_body.toPlainText.return_value = '{"stream":true,"stream_options":{},"seed":42}'
        self.assertEqual(parse(dialog), (True, {"seed": 42}))


class CompleteResponseBenchmarkTests(unittest.TestCase):
    def test_benchmark_requests_complete_results_and_ranks_total_latency(self):
        api = Mock()
        api.chat.completions.create.return_value = response("translated")
        models = [{"name": n, "api_base": "http://127.0.0.1/v1", "api_key": "", "model": n}
                  for n in ("slow", "fast")]
        lines = []
        done = threading.Event()

        def receive(line):
            lines.append(line)
            if line == "__DONE__":
                done.set()

        clock = Mock(side_effect=[0, 0.020, 0.030, 0.040])
        with patch.object(benchmark, "make_openai_client", return_value=api), \
             patch.object(benchmark, "BENCH_SENTENCES", {"en": ["hello"]}), \
             patch.object(benchmark, "time", SimpleNamespace(perf_counter=clock)):
            benchmark.run_benchmark(models, "en", "ja", 2, "translate", receive)
            self.assertTrue(done.wait(2))

        calls = api.chat.completions.create.call_args_list
        self.assertEqual(len(calls), 2)
        self.assertTrue(all(c.kwargs["stream"] is False for c in calls))
        ranks = [line for line in lines if line.startswith("  #")]
        self.assertIn("fast", ranks[0])
        self.assertIn("slow", ranks[1])
        self.assertIn("Ranking by Avg Total Latency:", lines)
        self.assertNotIn("TTFT", "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
