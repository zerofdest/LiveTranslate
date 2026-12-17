"""Regression tests for Hy-MT3 quantization-independent sampling groups."""

import unittest
from pathlib import Path

from livetranslate.translation.local.config import (
    HY_MT_OPTIONS, LOCAL_BACKEND, PLAMO_OPTIONS, local_model_config,
    sampling_key, sampling_options, server_command,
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
                self.assertEqual(active["context_turns"], 3)
                self.assertEqual(active["overrides"], {"temperature": 0.7, "max_tokens": 64})
                cmd = server_command(config(model))
                self.assertEqual(Path(cmd[2]).name, model)
                self.assertEqual(cmd[3:-1], original[3:-1])
                self.assertEqual(cmd[-2:], ["--alias", model])
                self.assertIn("tokenizer.ggml.add_bos_token=bool:false", cmd)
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

    def test_quantization_keys_are_not_used_as_size_overrides(self):
        settings = {Q8_18: {"temperature": 0.3}, Q4_18: {"temperature": 0.5}}
        for model in HYMT_18B_MODELS:
            self.assertEqual(sampling_options(model, settings), HY_MT_OPTIONS)
        settings["Hy-MT3-1.8B"] = {"temperature": 0.1}
        self.assertEqual(sampling_options(Q4_18, settings)["temperature"], 0.1)

    def test_plamo_overrides_remain_independent(self):
        overrides = {PLAMO_MODEL: {"temperature": 0.2}, PLAMO_08B_MODEL: {"temperature": 0.4}}
        for model, value in ((PLAMO_MODEL, 0.2), (PLAMO_08B_MODEL, 0.4)):
            self.assertEqual(sampling_key(model), model)
            self.assertEqual(sampling_options(model, overrides), {**PLAMO_OPTIONS, "temperature": value})
            self.assertEqual(local_model_config(config(model, overrides))["prompt_profile"], "plamo3")


if __name__ == "__main__":
    unittest.main()
