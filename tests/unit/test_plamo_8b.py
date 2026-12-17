"""Regression tests for the 8B PLaMo 3 model."""

import json
import unittest
from pathlib import Path

from livetranslate.translation.local.config import (
    LOCAL_BACKEND, PLAMO_OPTIONS, SERVER_DEFAULTS, local_model_config,
    normalize_model_options, sampling_key, sampling_options, selected_model, server_command,
)
from livetranslate.translation.local.catalog import MODEL_ASSETS, PLAMO_08B_MODEL, PLAMO_MODEL, PLAMO_8B_MODEL, PLAMO_MODELS


def config(model, **options):
    return {"translation_backend": LOCAL_BACKEND,
            LOCAL_BACKEND: {"model": model, **options}}


class Plamo8BTests(unittest.TestCase):
    def test_download_registration(self):
        asset = MODEL_ASSETS[PLAMO_8B_MODEL]
        self.assertEqual(asset.filename, "plamo-3-translate-8b-Q4_K_M.gguf")
        self.assertEqual(asset.url,
            "https://huggingface.co/pfnet/plamo-3-translate-8b-GGUF/resolve/main/"
            "plamo-3-translate-8b-Q4_K_M.gguf?download=true")
        self.assertIn(PLAMO_8B_MODEL, PLAMO_MODELS)
        self.assertEqual(selected_model({"model": PLAMO_8B_MODEL}), PLAMO_8B_MODEL)
        self.assertEqual(selected_model({}), PLAMO_MODEL)

    def test_same_defaults_for_all_plamo_models(self):
        reference = local_model_config(config(PLAMO_MODEL))
        reference_command = server_command(config(PLAMO_MODEL))
        for model in (PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL):
            with self.subTest(model=model):
                self.assertEqual(sampling_options(model, {}), PLAMO_OPTIONS)
                active = local_model_config(config(model))
                self.assertEqual(active, {**reference, "name": model, "model": model})
                self.assertEqual(active["prompt_profile"], "plamo3")
                self.assertNotIn("no_system_role", active)
                self.assertEqual(active["context_turns"], 3)
                self.assertEqual(active["overrides"], {"temperature": 0.0, "max_tokens": 64})
                command = server_command(config(model))
                self.assertEqual(Path(command[2]).name, model)
                self.assertEqual(command[3:], reference_command[3:])
                self.assertIn("--jinja", command)
                self.assertIn("--no-prefill-assistant", command)
                for key, value in SERVER_DEFAULTS.items():
                    flag = "--" + key.replace("_", "-")
                    self.assertEqual(command[command.index(flag) + 1], str(value))

    def test_independent_sampling_configuration_persists(self):
        overrides = {
            PLAMO_08B_MODEL: {"temperature": 0.1, "top_p": 0.6},
            PLAMO_MODEL: {"temperature": 0.2, "top_k": 30},
            PLAMO_8B_MODEL: {"temperature": 0.3, "top_k": 12, "min_p": 0.05,
                              "no_prefill_assistant": False},
        }
        saved = json.loads(json.dumps(overrides))
        self.assertEqual(normalize_model_options(saved), overrides)
        for model, options in overrides.items():
            with self.subTest(model=model):
                self.assertEqual(sampling_key(model), model)
                self.assertEqual(sampling_options(model, saved), {**PLAMO_OPTIONS, **options})
        settings = config(PLAMO_8B_MODEL, model_options=saved,
                          parallel=4, ctx_size=2048, n_predict=512, context_turns=5)
        command = server_command(settings)
        for flag, value in (
            ("--parallel", "4"), ("--ctx-size", "2048"), ("--n-predict", "512"),
            ("--temp", "0.3"), ("--top-k", "12"), ("--min-p", "0.05"),
        ):
            self.assertEqual(command[command.index(flag) + 1], value)
        self.assertNotIn("--no-prefill-assistant", command)
        self.assertNotIn("--top-p", command)
        active = local_model_config(settings)
        self.assertEqual(active["context_turns"], 5)
        self.assertEqual(active["overrides"], {"temperature": 0.3, "max_tokens": 512})
        self.assertEqual(sampling_options(PLAMO_8B_MODEL, {PLAMO_MODEL: overrides[PLAMO_MODEL]}),
                         PLAMO_OPTIONS)


if __name__ == "__main__":
    unittest.main()
