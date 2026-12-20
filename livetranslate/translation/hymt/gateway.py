"""Hy-MT3 translation endpoint: read committed context and build raw prompts server-side."""
import logging
from types import SimpleNamespace

import httpx

from livetranslate.config.defaults import (
    API_CONNECT_TIMEOUT, HYMT_PROFILE, HY_MT_OPTIONS,
    LOCAL_HOST, PROMPT_DEFAULTS, SERVER_DEFAULTS,
)
from livetranslate.paths import GLOSSARY_INDEX_FILE
from livetranslate.config.snapshot import GatewaySettings, GatewaySettingsSlot
from livetranslate.translation.glossary import get_glossary_index
from livetranslate.translation.history import SourceHistoryStore
from livetranslate.translation.hymt import diagnostics
from livetranslate.translation.hymt.prompt import build_prompt, sanitize
from livetranslate.translation.plamo.gateway import Handler, make_server
from livetranslate.translation.prompts import format_translation_prompt

log = logging.getLogger("LiveTranslate.HyMT3")


class HymtHandler(Handler):
    def log_message(self, format, *args):
        log.debug(format, *args)

    @staticmethod
    def extract_fields(fields):
        # Unlike PLaMo, Hy-MT3 accepts the full application language catalog.
        # In particular, keep "zh" as the source and "auto" as unspecified.
        text, source, target = (fields.get(key) for key in ("q", "sl", "tl"))
        if not all(isinstance(value, str) and value for value in (text, source, target)):
            raise ValueError("q, sl and tl must contain non-empty text")
        return text, source, target


class HymtService:
    def __init__(self, backend_port, model, *, temperature=HY_MT_OPTIONS["temperature"],
                 max_tokens=SERVER_DEFAULTS["n_predict"], settings: GatewaySettings,
                 history_store=None, glossary_output=GLOSSARY_INDEX_FILE,
                 console_writer=diagnostics.console):
        self.backend_port = backend_port
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._settings = GatewaySettingsSlot(settings)
        self.history_store = history_store if history_store is not None else SourceHistoryStore()
        self.glossary_output = glossary_output
        self.console_writer = console_writer

    def update_settings(self, settings: GatewaySettings):
        self._settings.update(settings)

    def translate(self, text, source_lang, target_lang):
        settings = self._settings.get()
        template = settings.prompt
        try:
            instruction = format_translation_prompt(template, source_lang, target_lang)
        except (KeyError, IndexError, ValueError) as error:
            log.warning("Bad Hy-MT3 prompt template, falling back to default: %s", error)
            instruction = format_translation_prompt(PROMPT_DEFAULTS[HYMT_PROFILE], source_lang, target_lang)

        glossary = (get_glossary_index(self.glossary_output, settings.glossary_revision)
                    if settings.glossary_enabled
                    else None)
        prompt = build_prompt(
            text, instruction,
            background_text=self.history_store.get_context(text, settings.context_turns),
            glossary_index=glossary,
        )
        payload = {"model": self.model, "prompt": prompt, "max_tokens": self.max_tokens,
                   "temperature": self.temperature, "stream": False}
        timeout = httpx.Timeout(settings.timeout, connect=API_CONNECT_TIMEOUT)
        label = diagnostics.begin(prompt, writer=self.console_writer)
        try:
            # Preserve the raw completion payload and independent connect timeout,
            # with no retries or additional generation parameters.
            with httpx.Client(timeout=timeout, trust_env=False) as client:
                response = client.post(f"http://{LOCAL_HOST}:{self.backend_port}/v1/completions", json=payload)
                response.raise_for_status()
                result = response.json()
        except Exception:
            self.console_writer(f"{label} request failed")
            raise
        reported = result.get("usage") or {}
        diagnostics.report_usage(label, SimpleNamespace(**reported), writer=self.console_writer)
        usage = {key: reported.get(key) or 0 for key in ("prompt_tokens", "completion_tokens")}
        translated = sanitize(result["choices"][0]["text"] or "").strip()
        # Unlike PLaMo, do not retry, substitute the input, or generate warnings.
        return translated, usage, []


def make_hymt_server(port, service):
    return make_server(port, service, handler=HymtHandler)
