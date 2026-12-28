"""Historical import paths must refer to the same canonical objects."""
import pytest

from livetranslate import assets, i18n
from livetranslate.config import defaults, languages
from livetranslate.translation import history, prompts
from livetranslate.translation.local import catalog
from livetranslate.translation.plamo import history as plamo_history


@pytest.mark.parametrize("compat,canonical", [(catalog, assets), (plamo_history, history)])
def test_compatibility_module_reexports_canonical_objects(compat, canonical):
    assert compat.__all__
    for name in compat.__all__:
        assert getattr(compat, name) is getattr(canonical, name)


def test_language_and_prompt_exports():
    for name in ("SOURCE_LANGUAGES", "TARGET_LANGUAGES", "PLAMO_TARGET_CODES",
                 "PLAMO_TARGET_LANGUAGES", "source_language_selection", "source_languages_for_model",
                 "target_language_selection", "target_languages_for_model"):
        assert name in i18n.__all__
        assert getattr(i18n, name) is getattr(languages, name)
    for name in ("PROMPT_PRESETS", "OPENAI_PROFILE", "PLAMO_PROFILE", "HYMT_PROFILE",
                 "HYMT_PROMPT", "PROMPT_DEFAULTS"):
        assert name in prompts.__all__
        assert getattr(prompts, name) is getattr(defaults, name)
