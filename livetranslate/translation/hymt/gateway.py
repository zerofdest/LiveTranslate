"""Hy-MT3 translation endpoint: read committed context and build raw prompts server-side."""
import json
import logging
from pathlib import Path
from types import SimpleNamespace

import httpx

from livetranslate.config.defaults import (
    API_TIMEOUT, API_CONNECT_TIMEOUT, HYMT_PROFILE, HY_MT_OPTIONS,
    LOCAL_HOST, LOCAL_TRANSLATION_DEFAULTS, PROMPT_DEFAULTS, SERVER_DEFAULTS,
)
from livetranslate.paths import SETTINGS_FILE, SOURCE_HISTORY_FILE, GLOSSARY_INDEX_FILE
from livetranslate.translation.glossary import get_glossary_index
from livetranslate.translation.history import read_source_history
from livetranslate.translation.hymt import diagnostics
from livetranslate.translation.hymt.prompt import build_prompt, sanitize
from livetranslate.translation.plamo.gateway import Handler, make_server
from livetranslate.translation.prompts import format_translation_prompt, translation_prompts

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
                 max_tokens=SERVER_DEFAULTS["n_predict"], settings_path=SETTINGS_FILE,
                 history_path=SOURCE_HISTORY_FILE, glossary_output=GLOSSARY_INDEX_FILE,
                 console_writer=diagnostics.console):
        self.backend_port = backend_port
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.settings_path = settings_path
        self.history_path = history_path
        self.glossary_output = glossary_output
        self.console_writer = console_writer

    def translate(self, text, source_lang, target_lang):
        try:
            settings = json.loads(Path(self.settings_path).read_text(encoding="utf-8-sig"))
            if not isinstance(settings, dict):
                raise ValueError("Hy-MT3 settings must be a JSON object")
        except (OSError, ValueError) as error:
            log.warning("Could not read Hy-MT3 settings: %s", error)
            settings = {}
        template = translation_prompts(settings)[HYMT_PROFILE]
        try:
            instruction = format_translation_prompt(template, source_lang, target_lang)
        except (KeyError, IndexError, ValueError) as error:
            log.warning("Bad Hy-MT3 prompt template, falling back to default: %s", error)
            instruction = format_translation_prompt(PROMPT_DEFAULTS[HYMT_PROFILE], source_lang, target_lang)

        local = settings.get("llama_cpp_local") or {}
        glossary = (get_glossary_index(self.glossary_output, local.get("glossary_revision"))
                    if local.get("glossary_enabled", LOCAL_TRANSLATION_DEFAULTS["glossary_enabled"])
                    else None)
        prompt = build_prompt(
            text, instruction,
            background_text=read_source_history(text, self.history_path),
            glossary_index=glossary,
        )
        payload = {"model": self.model, "prompt": prompt, "max_tokens": self.max_tokens,
                   "temperature": self.temperature, "stream": False}
        timeout = httpx.Timeout(settings.get("timeout", API_TIMEOUT), connect=API_CONNECT_TIMEOUT)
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
