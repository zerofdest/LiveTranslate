"""Small immutable runtime settings, independent of persistence and the interface."""
from dataclasses import dataclass, field
from threading import Lock

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.config.defaults import (
    API_TIMEOUT, DEFAULT_SOURCE_LANGUAGE, DEFAULT_TARGET_LANGUAGE,
    LOCAL_TRANSLATION_DEFAULTS, PROMPT_DEFAULTS,
)
from livetranslate.config.languages import (
    source_language_selection, target_language_selection, target_languages_for_model,
)
from livetranslate.subtitles.lines import extra_target_languages
from livetranslate.translation.local.config import EXTRA_TARGET_SLOTS, LOCAL_BACKEND
from livetranslate.translation.history import MAX_CONTEXT_TURNS


_EXTRA_TARGETS_BY_SLOT = {slot: code for code, slot in EXTRA_TARGET_SLOTS.items()}


@dataclass(frozen=True, slots=True)
class GatewaySettings:
    prompt: str
    timeout: int
    glossary_enabled: bool
    glossary_revision: str | None
    context_turns: int
    # Unrelated GUI commits must not replace the same runtime configuration.
    revision: int = field(default=0, compare=False)
    source_lang: str = DEFAULT_SOURCE_LANGUAGE
    target_lang: str = DEFAULT_TARGET_LANGUAGE
    extra_target_langs: frozenset[str] = frozenset()

    def __post_init__(self):
        if not isinstance(self.prompt, str):
            raise ValueError("Invalid gateway prompt")
        if type(self.timeout) is not int or self.timeout <= 0:
            raise ValueError("Invalid gateway timeout")
        if type(self.context_turns) is not int or not 0 <= self.context_turns <= MAX_CONTEXT_TURNS:
            raise ValueError("Invalid gateway context count")
        if type(self.glossary_enabled) is not bool:
            raise ValueError("Invalid gateway glossary flag")
        if self.glossary_revision is not None and not isinstance(self.glossary_revision, str):
            raise ValueError("Invalid gateway glossary revision")
        if type(self.revision) is not int or self.revision < 0:
            raise ValueError("Invalid settings revision")
        if not isinstance(self.source_lang, str) or not self.source_lang:
            raise ValueError("Invalid gateway source language")
        if not isinstance(self.target_lang, str) or not self.target_lang:
            raise ValueError("Invalid gateway target language")
        if not isinstance(self.extra_target_langs, frozenset):
            raise ValueError("Invalid gateway extra target languages")

    @classmethod
    def from_settings(cls, settings, profile, revision=0):
        local = settings.get(LOCAL_BACKEND) or {}
        prompts = settings.get("translation_prompts") or {}
        prompt = prompts.get(profile) if isinstance(prompts, dict) else None
        asr = settings.get(CRISPASR_SETTINGS) or {}
        subtitle = settings.get("subtitle_mode") or {}
        lines = subtitle.get("lines", [])
        model = {"prompt_profile": profile}
        allowed_targets = dict(target_languages_for_model(model))
        extra_targets = extra_target_languages(lines) if isinstance(lines, list) else set()
        return cls(
            prompt=prompt if isinstance(prompt, str) else PROMPT_DEFAULTS[profile],
            timeout=settings.get("timeout", API_TIMEOUT),
            glossary_enabled=bool(local.get("glossary_enabled", LOCAL_TRANSLATION_DEFAULTS["glossary_enabled"])),
            glossary_revision=local.get("glossary_revision"),
            context_turns=local.get("context_turns", LOCAL_TRANSLATION_DEFAULTS["context_turns"]),
            revision=revision,
            source_lang=source_language_selection(settings.get("asr_language"), asr.get("asr_model")),
            target_lang=target_language_selection(settings.get("target_language"), model),
            extra_target_langs=frozenset(extra_targets.intersection(allowed_targets)),
        )

    def target_for_extra_slot(self, slot):
        target = _EXTRA_TARGETS_BY_SLOT.get(slot)
        return target if target in self.extra_target_langs else None


class GatewaySettingsSlot:
    """One snapshot per entire HTTP request. No settings-file I/O on the translation path."""
    def __init__(self, settings):
        self._value = settings
        self._lock = Lock()

    def get(self):
        with self._lock:
            return self._value

    def update(self, settings):
        with self._lock:
            if settings.revision < self._value.revision:
                raise ValueError("Stale gateway settings revision")
            if settings.revision == self._value.revision and settings != self._value:
                raise ValueError("Conflicting gateway settings revision")
            if settings != self._value or settings.revision != self._value.revision:
                self._value = settings
