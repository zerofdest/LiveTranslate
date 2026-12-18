"""All ASR models resolve defaults and overrides from one flat configuration."""
import json
import unittest

from livetranslate.asr.local_settings import (
    ASR_MODELS, DEFAULTS, shared_asr_parameters,
)


class SharedASRParametersTest(unittest.TestCase):
    def test_all_models_use_same_defaults(self):
        for model in ASR_MODELS:
            with self.subTest(model=model):
                self.assertEqual(shared_asr_parameters({"asr_model": model}), DEFAULTS)

    def test_overrides_follow_model_switch_and_json_round_trip(self):
        custom = {
            "vad_threshold": 0.72,
            "vad_min_silence_duration_ms": 750,
            "neg_threshold": 0.4, "max_speech": 6.5,
        }
        settings = json.loads(json.dumps(custom))
        for model in ASR_MODELS:
            settings["asr_model"] = model
            self.assertEqual(shared_asr_parameters(settings), custom)

    def test_missing_fields_use_shared_defaults_and_zero_is_preserved(self):
        for model in ASR_MODELS:
            self.assertEqual(
                shared_asr_parameters({"asr_model": model, "neg_threshold": 0.0}),
                {**DEFAULTS, "neg_threshold": 0.0},
            )

    def test_returned_parameters_do_not_mutate_defaults(self):
        resolved = shared_asr_parameters({})
        resolved["vad_threshold"] = 0.9
        self.assertEqual(shared_asr_parameters({})["vad_threshold"], 0.6)
