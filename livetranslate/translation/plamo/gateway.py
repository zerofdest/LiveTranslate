"""Local Google-compatible PLaMo gateway and service."""

from livetranslate.config.defaults import API_TIMEOUT, PROMPT_DEFAULTS, PLAMO_PROFILE, LOCAL_HOST

from livetranslate.config.defaults import LOCAL_TRANSLATION_DEFAULTS

import json
import logging
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count
from pathlib import Path

from livetranslate.paths import (
    SETTINGS_FILE as SETTINGS_PATH, PLAMO_HISTORY_FILE as HISTORY_PATH,
    PLAMO_GLOSSARY_FILE as GLOSSARY_JSON_PATH,
)
from livetranslate.translation.plamo.prompt import (
    normalize_language_code, build_pfml3_prompt, sanitize, STOP_STRINGS,
)
from livetranslate.translation.plamo.glossary import load_matching_glossary
from livetranslate.translation.plamo.history import read_source_history
from livetranslate.translation.plamo.client import _request

log = logging.getLogger("LiveTranslate.PLaMo")

FIELD_ALIASES = {
    "text": ("q", "contents"),
    "source_lang": ("sl", "source"),
    "target_lang": ("tl", "target"),
}

def get_request_field(fields, name):
    """Prefer exact aliases, then allow source/target substrings in keys."""
    aliases = FIELD_ALIASES[name]
    ordered = [(key.casefold(), value) for key, value in fields.items()
               if isinstance(key, str)]
    for alias in aliases:
        for key, value in ordered:
            if key == alias:
                return value

    if name in ("source_lang", "target_lang"):
        fragment = aliases[-1]
        for key, value in ordered:
            # Do not let source_history (or a similarly named field) become
            # the source language simply because its key contains "source".
            if "history" not in key and fragment in key:
                return value

    return None


def extract_request_fields(fields):
    """Read only the text and source/target language fields."""
    text = get_request_field(fields, "text")
    # Google-style JSON contents may wrap a single text in an array.
    if isinstance(text, list):
        if len(text) != 1:
            raise ValueError("Exactly one text is required")
        text = text[0]
    if not isinstance(text, str) or not text or len(text) > 5000:
        raise ValueError("q or contents must contain 1-5000 characters")

    source_lang = normalize_language_code(get_request_field(fields, "source_lang"))
    raw_target = get_request_field(fields, "target_lang")
    target_lang = normalize_language_code(raw_target)
    if target_lang is None:
        raise ValueError(f"Missing or unsupported target language: {raw_target!r}")

    return text, source_lang, target_lang


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def send_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.close_connection = True
        self.send_response(status)
        self.send_header("Connection", "close")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for name, value in self.json_headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    json_headers = (
        ("Cache-Control", "no-store"),
        ("Access-Control-Allow-Origin", "*"),
        ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
        ("Access-Control-Allow-Headers", "Content-Type"),
    )

    def do_OPTIONS(self) -> None:
        if urllib.parse.urlsplit(self.path).path != "/translate":
            self.send_json(404, {"error": "Not found"})
            return
        self.send_json(200, {})

    @staticmethod
    def query_fields(query):
        # Preserve the existing first-value behavior for repeated URL parameters.
        return {key: values[0] for key, values in
                urllib.parse.parse_qs(query, keep_blank_values=True).items()}

    def handle_translation(self, fields):
        try:
            text, source_lang, target_lang = extract_request_fields(fields)
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
            return

        try:
            translated, usage, warnings = self.server.service.translate(text, source_lang, target_lang)
        except Exception as exc:
            print(f"Translation failed: {exc}", flush=True)
            self.send_json(502, {"error": str(exc)})
            return

        # "auto" denotes an unspecified source, not a detected language.
        payload = {"sentences": [{"trans": translated}],
                   "src": source_lang or "auto", "usage": usage}
        if warnings:
            payload["warnings"] = warnings
        self.send_json(200, payload)

    def do_GET(self) -> None:
        parts = urllib.parse.urlsplit(self.path)
        if parts.path != "/translate":
            self.send_json(404, {"error": "Not found"})
            return
        self.handle_translation(self.query_fields(parts.query))

    def do_POST(self) -> None:
        parts = urllib.parse.urlsplit(self.path)
        if parts.path != "/translate":
            self.send_json(404, {"error": "Not found"})
            return

        fields = self.query_fields(parts.query)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 1_000_000:
                raise ValueError("Invalid or oversized request body")
            if size:
                body = self.rfile.read(size).decode("utf-8")
                content_type = self.headers.get_content_type()
                if content_type == "application/json":
                    body_fields = json.loads(body)
                    if not isinstance(body_fields, dict):
                        raise ValueError("JSON request must be an object")
                elif content_type == "application/x-www-form-urlencoded":
                    body_fields = self.query_fields(body)
                else:
                    self.send_json(415, {"error": "Unsupported request content type"})
                    return
                fields.update(body_fields)
        except (ValueError, UnicodeError) as exc:
            self.send_json(400, {"error": str(exc)})
            return

        self.handle_translation(fields)


class PlamoService:
    def __init__(self, backend_port, model, *, settings_path=SETTINGS_PATH,
                 history_path=HISTORY_PATH, glossary_output=GLOSSARY_JSON_PATH):
        self.backend_port = backend_port
        self.model = model
        self.settings_path = settings_path
        self.history_path = history_path
        self.glossary_output = glossary_output
        self._glossary_revision = None
        self._glossary_entries = []
        self._glossary_lock = threading.Lock()
        self._request_ids = count(1)
        self._console_lock = threading.Lock()

    def _console(self, message):
        # The gateway runs in the llama.cpp Terminal tab. Keep each diagnostic
        # block together and flush it immediately, even when stdout is buffered.
        with self._console_lock:
            try:
                print(message, flush=True)
            except (OSError, UnicodeError) as error:
                log.warning("Could not write PLaMo console diagnostic: %s", error)

    def _console_token_usage(self, label, counts):
        fields = ("prompt_tokens", "completion_tokens", "total_tokens")
        summary = " ".join(f"{name}={value if value is not None else 'N/A'}"
                           for name, value in zip(fields, counts))
        self._console(f"{label} {summary}")

    def _prepared_glossary(self, local):
        """Load compiled JSON only when the committed glossary revision changes."""
        revision = local.get("glossary_revision")
        if (not revision or not local.get("glossary_enabled", LOCAL_TRANSLATION_DEFAULTS["glossary_enabled"])
                or local.get("glossary_format", LOCAL_TRANSLATION_DEFAULTS["glossary_format"]) != "plamo3"):
            return []
        with self._glossary_lock:
            if revision != self._glossary_revision:
                self._glossary_entries = []
                try:
                    self._glossary_entries = json.loads(
                        Path(self.glossary_output).read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError, UnicodeError) as error:
                    log.error("Could not load prepared glossary: %s", error)
                self._glossary_revision = revision
            return self._glossary_entries

    def translate(self, text, source_lang, target_lang):
        # Settings are committed locally, never accepted from a Google request.
        try:
            settings = json.loads(Path(self.settings_path).read_text(encoding="utf-8-sig"))
            if not isinstance(settings, dict):
                raise ValueError("PLaMo settings must be a JSON object")
        except (OSError, ValueError) as error:
            log.error("Could not read PLaMo settings: %s", error)
            settings = {}
        # PLaMo accepts a context description, not a language-instruction template.
        # Read it from the committed settings on every request and keep it literal.
        prompts = settings.get("translation_prompts")
        prompt = prompts.get(PLAMO_PROFILE, PROMPT_DEFAULTS[PLAMO_PROFILE]) if isinstance(prompts, dict) else PROMPT_DEFAULTS[PLAMO_PROFILE]
        if not isinstance(prompt, str):
            log.warning("Ignoring invalid PLaMo context description")
            prompt = PROMPT_DEFAULTS[PLAMO_PROFILE]
        local = settings.get("llama_cpp_local") or {}
        glossary = load_matching_glossary(sanitize(text), self._prepared_glossary(local))
        pfml = build_pfml3_prompt(
            text, target_lang, source_lang=source_lang, prompt=prompt,
            source_history=read_source_history(text, self.history_path), glossary=glossary,
        )
        timeout = max(1, float(settings.get("timeout", API_TIMEOUT)))
        usage = {"prompt_tokens": 0, "completion_tokens": 0}
        request_label = f"[PLaMo #{next(self._request_ids)}]"
        attempt_counts = []
        warnings = []
        translated = ""
        for attempt in range(2):
            attempt_label = f"{request_label} attempt={attempt + 1}/2"
            body = json.dumps({"model": self.model, "prompt": pfml, "stop": STOP_STRINGS},
                              ensure_ascii=False).encode("utf-8")
            # Log the exact submitted PFML, not a reformatted reconstruction.
            # Retried completions submit the same prompt and get their own block.
            self._console(f"{attempt_label} BEGIN PFML3\n{pfml}\n{attempt_label} END PFML3")
            result = _request(LOCAL_HOST, self.backend_port, "/v1/completions",
                              body, "application/json", timeout)
            reported = result.get("usage") or {}
            prompt_tokens = reported.get("prompt_tokens")
            completion_tokens = reported.get("completion_tokens")
            total_tokens = reported.get("total_tokens")
            if total_tokens is None and prompt_tokens is not None and completion_tokens is not None:
                total_tokens = prompt_tokens + completion_tokens
            counts = (prompt_tokens, completion_tokens, total_tokens)
            attempt_counts.append(counts)
            self._console_token_usage(attempt_label, counts)
            # Preserve the existing response usage schema and aggregation.
            for key in usage:
                usage[key] += reported.get(key) or 0
            choice = result["choices"][0]
            finish_reason = choice.get("finish_reason")
            if finish_reason not in ("stop", "length"):
                raise RuntimeError(f"Unexpected PLaMo finish_reason: {finish_reason!r}")
            if finish_reason == "length":
                warning = "PLaMo: generation length limit (finish_reason=length)"
                if warning not in warnings:
                    warnings.append(warning)
                log.warning("%s", warning)
            translated = sanitize(choice["text"]).strip()
            if translated:
                break
            log.warning("Empty PLaMo translation (attempt %s)", attempt + 1)
        if len(attempt_counts) > 1:
            totals = tuple(sum(values) if all(value is not None for value in values) else None
                           for values in zip(*attempt_counts))
            self._console_token_usage(f"{request_label} request totals", totals)
        if not translated:
            warning = "PLaMo: empty translation after retry"
            warnings.append(warning)
            log.warning("%s", warning)
        return translated or text, usage, warnings


def make_server(port, service):
    # Both the public gateway and internal model server are local-only.
    httpd = ThreadingHTTPServer((LOCAL_HOST, port), Handler)
    httpd.daemon_threads = True
    httpd.service = service
    return httpd
