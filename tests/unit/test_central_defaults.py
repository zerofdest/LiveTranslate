"""Regression coverage for centralized shipped defaults and saved overrides."""
import unittest

from livetranslate.config import defaults
from livetranslate.asr import local_settings
from livetranslate.translation.local import config
from livetranslate.translation.prompts import translation_prompts
from livetranslate.subtitles.defaults import _merge_settings


class CentralDefaultsTest(unittest.TestCase):
    def test_asr_uses_central_defaults_and_preserves_zero(self):
        self.assertIs(local_settings.DEFAULTS, defaults.ASR_PARAMETER_DEFAULTS)
        self.assertEqual(local_settings.shared_asr_parameters({}), defaults.ASR_PARAMETER_DEFAULTS)
        self.assertEqual(local_settings.shared_asr_parameters({"neg_threshold": 0})["neg_threshold"], 0)

    def test_local_server_defaults_and_override(self):
        self.assertEqual(config.selected_model({}), defaults.LOCAL_TRANSLATION_DEFAULTS["model"])
        settings = {"translation_backend": config.LOCAL_BACKEND,
                    config.LOCAL_BACKEND: {"port": 12345}}
        cmd = config.server_command(settings)
        self.assertEqual(cmd[cmd.index("--port") + 1], "12345")
        self.assertEqual(cmd[cmd.index("--ctx-size") + 1], str(defaults.SERVER_DEFAULTS["ctx_size"]))
        self.assertEqual(config.sampling_options(config.selected_model({}), {}), defaults.PLAMO_OPTIONS)

    def test_subtitle_and_prompt_defaults_do_not_leak_mutations(self):
        result = _merge_settings(defaults.DEFAULT_SUBTITLE_WIN_SETTINGS, {"bg_opacity": 0})
        self.assertEqual(result["bg_opacity"], 0)
        result["lines"][0]["font_size"] = 999
        self.assertNotEqual(defaults.DEFAULT_SUBTITLE_WIN_SETTINGS["lines"][0]["font_size"], 999)
        self.assertEqual(translation_prompts({}), defaults.PROMPT_DEFAULTS)
        self.assertEqual(translation_prompts({"translation_prompts": {"hymt3": ""}})["hymt3"], "")
