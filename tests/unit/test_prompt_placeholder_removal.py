from livetranslate.translation import prompts
"""Regression tests for language placeholders and source-only history."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import livetranslate.translation.translator as translator

class SourceHistoryTests(unittest.TestCase):
    def make_translator(self, profile, **kwargs):
        with patch.object(translator, "make_openai_client", return_value=object()):
            client = translator.Translator(
                "http://localhost:9999/v1", "", "local",
                prompt_profile=profile, thinking_style="off", target_language="zh-hant", **kwargs,
            )
        client.set_context_turns(2)
        for source in ("old", "previous", "recent"):
            client._append_history(source)
        return client

    def test_shared_language_catalogs(self):
        from livetranslate.i18n import SOURCE_LANGUAGES, TARGET_LANGUAGES

        for source_code, source_name in SOURCE_LANGUAGES:
            if source_code == "auto":
                continue
            for target_code, target_name in TARGET_LANGUAGES:
                with self.subTest(source=source_code, target=target_code):
                    self.assertEqual(
                        prompts.format_translation_prompt(
                            "Translate {source_lang} into {target_lang}.",
                            source_code, target_code,
                        ),
                        f"Translate {source_name} into {target_name}.",
                    )

    def test_auto_removes_source_placeholder_and_preceding_space(self):
        for profile in (translator.OPENAI_PROFILE, translator.HYMT_PROFILE):
            with self.subTest(profile=profile):
                client = self.make_translator(profile)
                expected = prompts.PROMPT_DEFAULTS[profile].replace(
                    " {source_lang}", ""
                ).format(target_lang="繁體中文")
                self.assertEqual(client._build_system_prompt("auto"), expected)
                self.assertIn("following text into 繁體中文", expected)

                client = self.make_translator(
                    profile, system_prompt="Translate {source_lang} into {target_lang}."
                )
                self.assertEqual(
                    client._build_system_prompt("auto"), "Translate into 繁體中文."
                )
                self.assertEqual(
                    client._build_system_prompt("ja"), "Translate 日本語 into 繁體中文."
                )

                client = self.make_translator(profile, system_prompt="Invalid {unknown}")
                with self.assertLogs("LiveTranslate.TL", level="WARNING"):
                    self.assertEqual(client._build_system_prompt("auto"), expected)

    def test_source_placeholder_at_start_and_unknown_codes(self):
        self.assertEqual(
            prompts.format_translation_prompt("{source_lang} -> {target_lang}", "auto", "en"),
            " -> English",
        )
        self.assertEqual(
            prompts.format_translation_prompt("{source_lang} -> {target_lang}", "xx", "yy"),
            "xx -> yy",
        )

    def test_openai_history_with_or_without_system_role(self):
        for no_system in (False, True):
            with self.subTest(no_system=no_system):
                client = self.make_translator(translator.OPENAI_PROFILE,
                                              no_system_role=no_system, system_prompt="Custom")
                prompt = client._build_system_prompt("ja")
                content = ("Previous ASR text (reference only; do not translate):\n"
                           "previous\nrecent\n\n"
                           "Current ASR text (translate only this):\ncurrent")
                request = client._build_request_kwargs(prompt, "current")
                expected = ([{"role": "user", "content": "Custom\n" + content}] if no_system else [
                    {"role": "system", "content": "Custom"}, {"role": "user", "content": content}
                ])
                self.assertEqual(request["messages"], expected)
                self.assertIs(request["stream"], False)
                client.set_context_turns(0)
                self.assertEqual(client._history, [])
                expected = ([{"role": "user", "content": "Custom\ncurrent"}] if no_system else [
                    {"role": "system", "content": "Custom"}, {"role": "user", "content": "current"}
                ])
                self.assertEqual(client._build_messages(prompt, "current"), expected)

    def test_plamo_source_history_is_not_kept_in_chat_messages(self):
        client = self.make_translator(translator.PLAMO_PROFILE, no_system_role=True)
        self.assertEqual(client._history, [])
        self.assertIsNone(client._client)
        with self.assertRaises(RuntimeError):
            client._build_request_kwargs("", "current", source_language="ja")
        with patch.object(translator, "record_source", return_value="current") as record:
            self.assertEqual(client.record_plamo_source("current"), "current")
            record.assert_called_once_with("current", 2)

    def test_legacy_placeholder_falls_back_to_existing_default(self):
        for profile, src, tgt in (
            (translator.OPENAI_PROFILE, "日本語", "繁體中文"),
            (translator.HYMT_PROFILE, "日本語", "繁體中文"),
        ):
            with self.subTest(profile=profile):
                client = self.make_translator(profile, system_prompt="Legacy {context}")
                with self.assertLogs("LiveTranslate.TL", level="WARNING"):
                    prompt = client._build_system_prompt("ja")
                self.assertEqual(prompt, translator.PROMPT_DEFAULTS[profile].format(source_lang=src, target_lang=tgt))
                req = client._build_request_kwargs(prompt, "current")
                if profile == translator.OPENAI_PROFILE:
                    self.assertEqual(req["messages"][-1]["role"], "user")
                    self.assertIn("previous\nrecent", req["messages"][-1]["content"])
                else:
                    self.assertNotIn("messages", req)
                    self.assertIn("[Background Information]\nprevious\nrecent", req["prompt"])

    def test_hymt_source_only_history_regardless_of_role_flag(self):
        for flag in (False, True):
            client = self.make_translator(translator.HYMT_PROFILE, no_system_role=flag)
            self.assertEqual(client._context_turns, 2)
            prompt = client._build_system_prompt("ja")
            self.assertEqual(prompt, prompts.HYMT_PROMPT.format(source_lang="日本語", target_lang="繁體中文"))
            request = client._build_request_kwargs(prompt, "current")
            self.assertNotIn("messages", request)
            self.assertEqual(request["prompt"],
                "<｜hy_begin▁of▁sentence｜><｜hy_User｜>[Background Information]\nprevious\nrecent\n\n"
                + prompt + "\n\n[Source Text]\ncurrent<｜hy_Assistant｜>")
            client.set_context_turns(0)
            self.assertNotIn("[Background Information]", client._build_request_kwargs(prompt, "current")["prompt"])

    def test_raw_only_history_from_translation(self):
        client = self.make_translator(translator.OPENAI_PROFILE)
        client.clear_history()
        resp = SimpleNamespace(usage=None, choices=[SimpleNamespace(message=SimpleNamespace(content="TRANSLATED"))])
        with patch.object(client, "_client", SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kw: resp)))):
            self.assertEqual(client.translate("raw ASR", "ja"), "TRANSLATED")
        self.assertEqual(client._history, ["raw ASR"])
        self.assertNotIn("TRANSLATED", str(client._build_messages("prompt", "next")))

    def test_sliding_window_and_extra_language_clone(self):
        client = self.make_translator(translator.OPENAI_PROFILE)
        for text in ("four", "five", "six", "seven"):
            client._append_history(text)
        self.assertEqual(client._recent_source_context(), "six\nseven")
        self.assertTrue(all(isinstance(x, str) for x in client._history))
        clone = client.with_target_language("en")
        self.assertEqual(clone._history, [])
        self.assertEqual(clone._context_turns, 0)


if __name__ == "__main__":
    unittest.main()
