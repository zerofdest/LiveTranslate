"""Regression tests for Hy-MT3 quantization-independent sampling groups."""

import unittest
from pathlib import Path

from livetranslate.translation.local.config import (
    HY_MT_OPTIONS, LOCAL_BACKEND, PLAMO_OPTIONS, local_model_config,
    normalize_model_options, sampling_key, sampling_options, server_command,
)
from livetranslate.translation.local.catalog import HYMT_18B_MODELS, HYMT_7B_MODELS, MODEL_ASSETS, PLAMO_MODEL, PLAMO_08B_MODEL

Q8_18, Q4_18 = HYMT_18B_MODELS
Q8_7, Q4_7 = HYMT_7B_MODELS


def config(model, overrides=None, **kwargs):
    return {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {
        "model": model, "model_options": overrides or {}, **kwargs,
    }}


class HyMTSamplingGroupsTests(unittest.TestCase):
    def test_all_downloads_use_direct_gguf_urls(self):
        for size, models in (("1.8B", HYMT_18B_MODELS), ("7B", HYMT_7B_MODELS)):
            for quant, filename in zip(("Q8_0", "Q4_K_M"), models):
                with self.subTest(model=filename):
                    self.assertEqual(filename, f"Hy-MT3-{size}-{quant}.gguf")
                    self.assertEqual(MODEL_ASSETS[filename].url,
                        f"https://huggingface.co/tencent/Hy-MT3-{size}-GGUF/resolve/main/{filename}?download=true")
                    self.assertEqual(MODEL_ASSETS[filename].filename, filename)

    def test_all_four_match_original_hymt_defaults(self):
        original = server_command(config(Q8_18))
        for model in (*HYMT_18B_MODELS, *HYMT_7B_MODELS):
            with self.subTest(model=model):
                self.assertEqual(sampling_options(model, {}), HY_MT_OPTIONS)
                active = local_model_config(config(model))
                self.assertEqual(active["model"], model)
                self.assertEqual(active["prompt_profile"], "hymt3")
                self.assertNotIn("no_system_role", active)
                self.assertEqual(active["context_turns"], 0)
                self.assertEqual(active["overrides"], {"temperature": 0.7, "max_tokens": 64})
                cmd = server_command(config(model))
                self.assertEqual(Path(cmd[2]).name, model)
                self.assertEqual(cmd[3:], original[3:])
                self.assertNotIn("--jinja", cmd)
                self.assertNotIn("--no-prefill-assistant", cmd)

    def test_same_size_shares_overrides_and_other_size_is_independent(self):
        opts = {
            "Hy-MT3-1.8B": {"temperature": 0.2, "top_p": 0.8, "top_k": None},
            "Hy-MT3-7B": {"temperature": 0.9, "top_k": 40, "no_prefill_assistant": True},
        }
        for models, key in ((HYMT_18B_MODELS, "Hy-MT3-1.8B"), (HYMT_7B_MODELS, "Hy-MT3-7B")):
            for model in models:
                with self.subTest(model=model):
                    self.assertEqual(sampling_key(model), key)
                    wanted = {**HY_MT_OPTIONS, **opts[key]}
                    self.assertEqual(sampling_options(model, opts), wanted)
                    cfg = config(model, opts, parallel=4, ctx_size=2048, n_predict=512)
                    cmd = server_command(cfg)
                    self.assertEqual(cmd[cmd.index("--parallel") + 1], "4")
                    self.assertEqual(cmd[cmd.index("--temp") + 1], str(wanted["temperature"]))
                    self.assertEqual(cmd[cmd.index("--top-p") + 1], str(wanted["top_p"]))
                    self.assertEqual("--top-k" in cmd, wanted["top_k"] is not None)
                    self.assertEqual("--no-prefill-assistant" in cmd, wanted["no_prefill_assistant"])
                    self.assertEqual(local_model_config(cfg)["overrides"], {
                        "temperature": wanted["temperature"], "max_tokens": 512})

    def test_legacy_migration_q8_precedes_q4(self):
        q8 = {"temperature": 0.3, "top_k": 19}
        q4 = {"temperature": 0.5}
        old = {Q8_18: q8, Q4_18: q4, PLAMO_MODEL: {"temperature": 0.1}}
        expected = {"Hy-MT3-1.8B": q8, PLAMO_MODEL: {"temperature": 0.1}}
        self.assertEqual(normalize_model_options(old), expected)
        self.assertEqual(normalize_model_options(expected), expected)
        self.assertEqual(old[Q4_18], q4)
        for model in HYMT_18B_MODELS:
            self.assertEqual(sampling_options(model, old), {**HY_MT_OPTIONS, **q8})
        self.assertEqual(sampling_options(Q8_7, old), HY_MT_OPTIONS)

    def test_legacy_q4_only_and_current_size_key_precedence(self):
        old = {Q4_18: {"temperature": 0.5}}
        self.assertEqual(sampling_options(Q8_18, old)["temperature"], 0.5)
        old["Hy-MT3-1.8B"] = {"temperature": 0.1}
        old[Q8_18] = {"temperature": 0.9}
        self.assertEqual(sampling_options(Q4_18, old)["temperature"], 0.1)

    def test_plamo_overrides_remain_independent(self):
        overrides = {PLAMO_MODEL: {"temperature": 0.2}, PLAMO_08B_MODEL: {"temperature": 0.4}}
        for model, value in ((PLAMO_MODEL, 0.2), (PLAMO_08B_MODEL, 0.4)):
            self.assertEqual(sampling_key(model), model)
            self.assertEqual(sampling_options(model, overrides), {**PLAMO_OPTIONS, "temperature": value})
            self.assertEqual(local_model_config(config(model, overrides))["prompt_profile"], "plamo3")
        self.assertEqual(normalize_model_options(overrides), overrides)


if __name__ == "__main__":
    unittest.main()
