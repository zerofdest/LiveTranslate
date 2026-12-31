"""Hy-MT3 translation endpoint: read committed context and build raw prompts server-side."""
import json

from livetranslate.config.defaults import (
    API_CONNECT_TIMEOUT, HYMT_PROFILE, HY_MT_OPTIONS,
    LOCAL_HOST, PROMPT_DEFAULTS, SERVER_DEFAULTS,
)
from livetranslate.config.languages import same_translation_language
from livetranslate.translation.hymt.prompt import build_prompt
from livetranslate.translation.hymt.tokens import sanitize
from livetranslate.translation.plamo.client import _request
from livetranslate.translation.plamo.gateway import Handler, LocalService, make_server, request_target
from livetranslate.translation.prompts import format_translation_prompt


class HymtHandler(Handler):
    max_source_chars = None


class HymtService(LocalService):
    def __init__(self, backend_port, model, *, temperature=HY_MT_OPTIONS["temperature"],
                 max_tokens=SERVER_DEFAULTS["n_predict"], **kwargs):
        super().__init__(backend_port, model, **kwargs)
        self.temperature = temperature
        self.max_tokens = max_tokens

    def translate(self, text, *, include_history=False, extra_slot=None, source_language=None,
                  calibration=False, deadline_ns=None, without_context=False):
        settings = self._settings.get()
        source_lang = settings.source_lang if source_language is None else source_language
        target_lang = "zh-hant" if calibration else request_target(settings, extra_slot)
        if not include_history and same_translation_language(source_lang, target_lang):
            return text, {"prompt_tokens": 0, "completion_tokens": 0}, [], source_lang, "stop"
        template = settings.prompt
        try:
            instruction = format_translation_prompt(template, source_lang, target_lang)
        except (KeyError, IndexError, ValueError) as error:
            self._console(f"[Hy-MT3] WARNING: Bad prompt template, falling back to default: {error}")
            instruction = format_translation_prompt(PROMPT_DEFAULTS[HYMT_PROFILE], source_lang, target_lang)

        history, glossary = self._context(settings, include_history and not without_context, calibration)
        prompt = build_prompt(
            text, instruction,
            background_text=history,
            glossary_index=glossary,
        )
        payload = {"model": self.model, "prompt": prompt, "max_tokens": self.max_tokens,
                   "temperature": self.temperature, "stream": False}
        label = f"[Hy-MT3 #{next(self._request_ids)}]"
        self._console(f"{label} BEGIN PROMPT\n{prompt}\n{label} END PROMPT")
        usage = None
        try:
            response = None
            if deadline_ns is not None or calibration:
                # Measure and run timed subtitles over the same interruptible transport.
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                result = _request(LOCAL_HOST, self.backend_port, "/v1/completions",
                                  body, settings.timeout, deadline_ns=deadline_ns)
            else:
                import httpx
                timeout = httpx.Timeout(settings.timeout, connect=API_CONNECT_TIMEOUT)
                with httpx.Client(timeout=timeout, trust_env=False) as client:
                    response = client.post(f"http://{LOCAL_HOST}:{self.backend_port}/v1/completions", json=payload)
                try:
                    result = response.json()
                except ValueError:
                    response.raise_for_status()
                    raise
            reported = result.get("usage") if isinstance(result, dict) else None
            usage = {"prompt_tokens": 0, "completion_tokens": 0}
            self._record_usage(label, reported, usage)
            if response is not None:
                response.raise_for_status()
            choice = result["choices"][0]
            translated = sanitize(choice["text"] or "").strip()
            finish_reason = "length" if choice.get("finish_reason") == "length" else "stop"
        except Exception as exc:
            if usage is not None:
                exc.usage = usage
            self._console(f"{label} request failed")
            raise
        # Unlike PLaMo, do not retry, substitute the input, or generate warnings.
        return translated, usage, [], source_lang, finish_reason


def make_hymt_server(port, service):
    return make_server(port, service, handler=HymtHandler)
