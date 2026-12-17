"""Raw Hy-MT3 completions, common glossary, and source-only context regressions."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from livetranslate.translation import translator as tm
from livetranslate.translation.hymt.prompt import BOS, USER, ASSISTANT, EOS, build_prompt
from livetranslate.translation.local.catalog import HYMT_18B_MODELS, PLAMO_MODEL
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config
from livetranslate.translation.plamo.glossary import (
    prepare_glossary_settings, read_hymt_glossary, glossary_needs_update,
)


class HyMTRawTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.original = self.root / "glossary.txt"
        self.compiled = self.root / "Hy-MT3_glossary.txt"
        self.plamo = self.root / "glossary.json"
        self.original.write_text(
            "# Header\n\nぶい,Short\nぶいすぽ,VSPO!\nｶﾞ,Voiced\nＡＢＣ,ABC translated\nunused,Not sent\n",
            encoding="utf-8-sig")
        self.client = Mock()
        self.client.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(text="translated" + EOS)],
            usage=SimpleNamespace(prompt_tokens=29, completion_tokens=5),
        )

    def compile_hymt(self):
        local = {"model": HYMT_18B_MODELS[0], "glossary_path": str(self.original)}
        self.assertIsNone(prepare_glossary_settings(local, {}, self.compiled))
        self.assertTrue(local["glossary_enabled"])
        return local

    def make_translator(self, **kwargs):
        with patch.object(tm, "make_openai_client", return_value=self.client):
            translator = tm.Translator("http://127.0.0.1:9999/v1", "", "test",
                            prompt_profile=tm.HYMT_PROFILE, thinking_style="off",
                            target_language="zh-hant", glossary_file=self.compiled, **kwargs)
        return translator

    def test_bat_format_and_model_switch(self):
        local = self.compile_hymt()
        self.assertEqual(self.compiled.read_text(encoding="utf-8"),
            "ぶい translates to Short\nぶいすぽ translates to VSPO!\n"
            "ｶﾞ translates to Voiced\nＡＢＣ translates to ABC translated\nunused translates to Not sent\n")
        self.assertEqual(read_hymt_glossary(self.compiled)[1],
                         {"source": "ぶいすぽ", "target": "VSPO!"})
        self.assertEqual(local["glossary_format"], "hymt3")
        active = local_model_config({LOCAL_BACKEND: local})
        self.assertTrue(active["glossary_file"].endswith("Hy-MT3_glossary.txt"))
        # A different model family must regenerate even with the identical path.
        switched = dict(local, model=PLAMO_MODEL)
        self.assertTrue(glossary_needs_update(switched, local))
        self.assertIsNone(prepare_glossary_settings(switched, local, self.plamo))
        self.assertEqual(switched["glossary_format"], "plamo3")
        self.assertNotEqual(switched["glossary_revision"], local["glossary_revision"])
        self.assertEqual(json.loads(self.plamo.read_text(encoding="utf-8"))[1],
                         {"source": "ぶいすぽ", "target": "VSPO!"})
        # Switching back recompiles the latest original, not the previous cache.
        self.original.write_text("new,新\n", encoding="utf-8")
        again = dict(switched, model=HYMT_18B_MODELS[1])
        self.assertIsNone(prepare_glossary_settings(again, switched, self.compiled))
        self.assertEqual(self.compiled.read_text(encoding="utf-8"), "new translates to 新\n")
        self.assertFalse(glossary_needs_update(again, again))
        self.assertTrue(glossary_needs_update(again, again, force=True))

    def test_exact_payload_source_only_context_and_normalized_long_match(self):
        self.compile_hymt()
        t = self.make_translator(system_prompt="Translate {source_lang} into {target_lang}.")
        t.set_context_turns(2)
        for previous in ("too old", "old source 1", "old source 2"):
            t._append_history(previous)
        self.assertEqual(t.translate("ブイスぽ ガ abc ブイスぽ", "ja"), "translated")
        expected = (BOS + USER + "[Background Information]\nold source 1\nold source 2\n\n"
                    "Reference the following translations:\n"
                    "ブイスぽ translates to VSPO!\nガ translates to Voiced\nabc translates to ABC translated\n\n"
                    "Translate 日本語 into 繁體中文.\n\n"
                    "[Source Text]\nブイスぽ ガ abc ブイスぽ" + ASSISTANT)
        sent = self.client.completions.create.call_args.kwargs
        self.assertEqual(sent["prompt"], expected)
        self.assertNotIn("messages", sent)
        self.assertNotIn("source_lang", sent)
        self.assertNotIn("target_lang", sent)
        self.assertNotIn("extra_body", sent)
        self.assertIs(sent["stream"], False)
        self.assertEqual(t.last_usage, (29, 5))
        self.client.chat.completions.create.assert_not_called()
        self.assertNotIn("translated", t._recent_source_context())
        self.assertEqual(t._recent_source_context(), "old source 2\nブイスぽ ガ abc ブイスぽ")

    def test_context_off_no_match_and_no_empty_headers(self):
        self.compile_hymt()
        t = self.make_translator(system_prompt="Translate {target_lang}.")
        t.set_context_turns(2)
        t._append_history("unused")
        t.set_context_turns(0)
        t.translate("no matching term", "auto")
        sent = self.client.completions.create.call_args.kwargs["prompt"]
        self.assertEqual(sent, BOS + USER + "Translate 繁體中文.\n\n[Source Text]\nno matching term" + ASSISTANT)
        self.assertEqual(t._history, [])

    def test_glossary_read_locally_and_current_source_only(self):
        self.compile_hymt()
        t = self.make_translator(system_prompt="Translate.")
        t.set_context_turns(1)
        t._append_history("unused")
        t.translate("new", "en")
        self.assertNotIn("Reference the following translations", self.client.completions.create.call_args.kwargs["prompt"])
        self.compiled.write_text("new translates to 新\n", encoding="utf-8")
        t.translate("new", "en")
        self.assertIn("new translates to 新", self.client.completions.create.call_args.kwargs["prompt"])

    def test_invalid_glossary_disables_stale_output_and_missing_file_falls_back(self):
        previous = self.compile_hymt()
        self.original.write_text("bad line", encoding="utf-8")
        local = dict(previous)
        self.assertIsNotNone(prepare_glossary_settings(local, previous, self.compiled, force=True))
        self.assertFalse(local["glossary_enabled"])
        self.assertIsNone(local_model_config({LOCAL_BACKEND: local})["glossary_file"])
        self.compiled.unlink()
        with self.assertLogs("LiveTranslate.TL", level="WARNING"):
            result = build_prompt("new", "Translate.", glossary_file=self.compiled)
        self.assertEqual(result, BOS + USER + "Translate.\n\n[Source Text]\nnew" + ASSISTANT)

    def test_same_segment_extra_target_uses_snapshot(self):
        self.compile_hymt()
        t = self.make_translator(system_prompt="Translate {target_lang}.")
        t.set_context_turns(2)
        t._append_history("previous")
        snapshot = t.source_history_snapshot()
        t.translate("current", "ja")
        extra = t.with_target_language("en", source_history=snapshot)
        self.assertEqual(extra.translate("current", "ja"), "translated")
        self.assertEqual(self.client.completions.create.call_args.kwargs["prompt"],
            BOS + USER + "[Background Information]\nprevious\n\nTranslate English.\n\n[Source Text]\ncurrent" + ASSISTANT)
        self.assertEqual(t.source_history_snapshot(), ("previous", "current"))


if __name__ == "__main__":
    unittest.main()
