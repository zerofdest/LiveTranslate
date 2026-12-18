"""Shared defaults must be independent of the selected model and preserve zero."""
import json

import pytest
from livetranslate.config.defaults import ASR_PARAMETER_DEFAULTS
from livetranslate.asr.local_settings import ASR_MODELS, DEFAULTS, shared_asr_parameters


@pytest.mark.parametrize("model", ASR_MODELS)
def test_shared_asr_parameters(model):
    assert DEFAULTS is ASR_PARAMETER_DEFAULTS
    assert shared_asr_parameters({"asr_model": model}) == ASR_PARAMETER_DEFAULTS
    custom = {"vad_threshold": .72, "vad_min_silence_duration_ms": 750,
              "neg_threshold": .4, "max_speech": 6.5}
    saved = json.loads(json.dumps(custom))
    assert shared_asr_parameters({**saved, "asr_model": model}) == custom
    assert shared_asr_parameters({"asr_model": model, "neg_threshold": 0}) == {
        **ASR_PARAMETER_DEFAULTS, "neg_threshold": 0,
    }


def test_returned_parameters_do_not_mutate_defaults():
    resolved = shared_asr_parameters({})
    original = ASR_PARAMETER_DEFAULTS["vad_threshold"]
    resolved["vad_threshold"] = .9 if original != .9 else .8
    assert shared_asr_parameters({})["vad_threshold"] == original
