"""Regression tests for the smaller PLaMo 3 local model."""

import unittest
from pathlib import Path

from livetranslate.translation.local.config import (
    HY_MT_OPTIONS, LOCAL_BACKEND, PLAMO_OPTIONS, SERVER_DEFAULTS,
    local_model_config, sampling_options, selected_model, server_command,
)
from livetranslate.translation.local.catalog import MODEL_ASSETS, PLAMO_08B_MODEL, PLAMO_MODEL


def settings(model, **options):
    return {"translation_backend": LOCAL_BACKEND,
            LOCAL_BACKEND: {"model": model, **options}}


class Plamo08BTests(unittest.TestCase):
    def test_local_host_fixed_for_every_model_and_legacy_value(self):
        for model in MODEL_ASSETS:
            baseline = server_command(settings(model, port=8765))
            for legacy_host in ("0.0.0.0", "::", "192.168.1.20", "localhost", None):
                with self.subTest(model=model, legacy_host=legacy_host):
                    config = settings(model, port=8765, host=legacy_host)
                    argv = server_command(config)
                    self.assertEqual(argv, baseline)
                    self.assertEqual(argv.count("--host"), 1)
                    self.assertEqual(argv[argv.index("--host") + 1], "127.0.0.1")
                    endpoint = local_model_config(config)["api_base"]
                    self.assertTrue(endpoint.startswith("http://127.0.0.1:8765/"))

    def test_download_registration_and_default_selection(self):
        asset = MODEL_ASSETS[PLAMO_08B_MODEL]
        self.assertEqual(asset.filename, "plamo-3-translate-0.8b-Q4_K_M.gguf")
        self.assertEqual(asset.url,
            "https://huggingface.co/pfnet/plamo-3-translate-0.8b-GGUF/resolve/main/"
            "plamo-3-translate-0.8b-Q4_K_M.gguf?download=true")
        self.assertEqual(selected_model({"model": PLAMO_08B_MODEL}), PLAMO_08B_MODEL)
        self.assertEqual(selected_model({}), PLAMO_MODEL)

    def test_plamo_defaults_match(self):
        small = settings(PLAMO_08B_MODEL)
        large = settings(PLAMO_MODEL)
        self.assertEqual(sampling_options(PLAMO_08B_MODEL, {}), PLAMO_OPTIONS)
        self.assertEqual(sampling_options(PLAMO_MODEL, {}), PLAMO_OPTIONS)
        a, b = local_model_config(small), local_model_config(large)
        self.assertEqual(a["prompt_profile"], "plamo3")
        self.assertNotIn("no_system_role", a)
        self.assertEqual(a["context_turns"], 3)
        self.assertEqual(a["overrides"]["temperature"], 0.0)
        self.assertEqual(a["overrides"]["max_tokens"], 64)
        for key in ("name", "model"):
            a.pop(key)
            b.pop(key)
        self.assertEqual(a, b)
        cmd_small, cmd_large = server_command(small), server_command(large)
        self.assertEqual(Path(cmd_small[2]).name, PLAMO_08B_MODEL)
        self.assertEqual(cmd_small[3:], cmd_large[3:])
        for key, value in SERVER_DEFAULTS.items():
            flag = "--" + key.replace("_", "-")
            self.assertEqual(cmd_small[cmd_small.index(flag) + 1], str(value))
        self.assertIn("--jinja", cmd_small)
        self.assertIn("--no-prefill-assistant", cmd_small)
        for flag in ("--top-p", "--top-k", "--min-p", "--repeat-penalty"):
            self.assertNotIn(flag, cmd_small)

    def test_custom_settings_and_independent_overrides(self):
        overrides = {PLAMO_MODEL: {"temperature": 0.3},
                     PLAMO_08B_MODEL: {"temperature": 0.2, "top_k": 10,
                                      "no_prefill_assistant": False}}
        config = settings(PLAMO_08B_MODEL, model_options=overrides,
                          parallel=4, ctx_size=2048, n_predict=512, context_turns=7)
        cmd = server_command(config)
        for flag, value in (("--parallel", "4"), ("--ctx-size", "2048"),
                            ("--n-predict", "512"), ("--temp", "0.2"), ("--top-k", "10")):
            self.assertEqual(cmd[cmd.index(flag) + 1], value)
        self.assertNotIn("--no-prefill-assistant", cmd)
        active = local_model_config(config)
        self.assertEqual(active["context_turns"], 7)
        self.assertEqual(active["overrides"], {"temperature": 0.2, "max_tokens": 512})
        self.assertEqual(sampling_options(PLAMO_MODEL, overrides)["temperature"], 0.3)

    def test_hymt_defaults_unchanged(self):
        for model in MODEL_ASSETS:
            if model.startswith("Hy-MT3"):
                with self.subTest(model=model):
                    self.assertEqual(sampling_options(model, {}), HY_MT_OPTIONS)
                    active = local_model_config(settings(model))
                    self.assertEqual(active["prompt_profile"], "hymt3")
                    self.assertNotIn("no_system_role", active)
                    self.assertEqual(active["context_turns"], 3)
                    cmd = server_command(settings(model))
                    self.assertNotIn("--jinja", cmd)
                    self.assertNotIn("--no-prefill-assistant", cmd)


if __name__ == "__main__":
    unittest.main()
