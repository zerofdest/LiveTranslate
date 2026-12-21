"""Local Google-compatible PLaMo gateway and service."""

from livetranslate.config.defaults import LOCAL_HOST

from livetranslate.config.snapshot import GatewaySettings, GatewaySettingsSlot

import json
import threading
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count

from livetranslate.paths import GLOSSARY_INDEX_FILE
from livetranslate.translation.plamo.prompt import (
    normalize_language_code, build_pfml3_prompt, sanitize, STOP_STRINGS, TAG, MSG,
)
from livetranslate.translation.glossary import EMPTY_INDEX, get_glossary_index
from livetranslate.translation.history import SourceHistoryStore
from livetranslate.translation.plamo.client import _request
from livetranslate.translation.hymt.diagnostics import write_console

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

    def log_message(self, format, *args):
        # The HTTP server lives in the supervisor, but its access/error log
        # belongs to the model tab, just like prompt and token diagnostics.
        message = format % args
        # Preserve BaseHTTPRequestHandler's control-character escaping.
        message = "".join(
            f"\\x{ord(c):02x}" if ord(c) < 32 or 127 <= ord(c) < 160 else c
            for c in message
        )
        self.server.service._console(
            f"{self.address_string()} - - [{self.log_date_time_string()}] {message}"
        )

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

    extract_fields = staticmethod(extract_request_fields)

    def handle_translation(self, fields):
        try:
            text, source_lang, target_lang = self.extract_fields(fields)
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
            return

        # Managed gateways may listen while the native backend is loading.
        # External callers receive an explicit 503 rather than contacting a
        # partially initialized backend; standalone test/services are unchanged.
        status = getattr(self.server, "startup_status", None)
        if status is not None:
            state = status()
            if state["translation_failed"] or not state["translation_ready"]:
                self.send_json(503, {"error": "Local model startup failed" if state["translation_failed"]
                                     else "Local model is still loading"})
                return
        try:
            translated, usage, warnings = self.server.service.translate(text, source_lang, target_lang)
        except Exception as exc:
            self.log_message("Translation failed: %s", exc)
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
    def __init__(self, backend_port, model, *, settings: GatewaySettings,
                 history_store=None, glossary_output=GLOSSARY_INDEX_FILE,
                 console_writer=None):
        self.backend_port = backend_port
        self.model = model
        self._settings = GatewaySettingsSlot(settings)
        self.console_writer = console_writer or (lambda message: print(message, flush=True))
        self.history_store = history_store if history_store is not None else SourceHistoryStore()
        self.glossary_output = glossary_output
        self._request_ids = count(1)
        self._console_lock = threading.Lock()

    def _console(self, message):
        # Keep each diagnostic block together.
        with self._console_lock:
            write_console(self.console_writer, message)

    def _console_token_usage(self, label, counts):
        fields = ("prompt_tokens", "completion_tokens", "total_tokens")
        summary = " ".join(f"{name}={value if value is not None else 'N/A'}"
                           for name, value in zip(fields, counts))
        self._console(f"{label} {summary}")

    def update_settings(self, settings: GatewaySettings):
        self._settings.update(settings)

    def _prepared_glossary(self, settings):
        if not settings.glossary_enabled:
            return EMPTY_INDEX
        return get_glossary_index(self.glossary_output, settings.glossary_revision)

    def translate(self, text, source_lang, target_lang):
        # Capture once: retries and prompt construction use one committed revision.
        settings = self._settings.get()
        glossary = self._prepared_glossary(settings).match(sanitize(text))
        pfml = build_pfml3_prompt(
            text, target_lang, source_lang=source_lang, prompt=settings.prompt,
            source_history=self.history_store.get_context(text, settings.context_turns),
            glossary=glossary,
        )
        timeout = settings.timeout
        usage = {"prompt_tokens": 0, "completion_tokens": 0}
        request_label = f"[PLaMo #{next(self._request_ids)}]"
        attempt_counts = []
        warnings = []
        translated = ""
        for attempt in range(2):
            attempt_label = f"{request_label} attempt={attempt + 1}/2"
            body = json.dumps({"model": self.model, "prompt": pfml, "stop": STOP_STRINGS},
                              ensure_ascii=False).encode("utf-8")
            # Format PFML3 for console display only; the submitted body retains
            # the original exact prompt. Each retry gets its own diagnostic.
            context_header = f"{TAG}context{MSG}"
            display_pfml = pfml.replace(TAG, "\n" + TAG).replace(
                context_header, context_header + "\n"
            )
            self._console(
                f"{attempt_label} BEGIN PFML3\n{display_pfml}\n{attempt_label} END PFML3"
            )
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
                self._console(f"{attempt_label} WARNING: {warning}")
            translated = sanitize(choice["text"]).strip()
            if translated:
                break
            self._console(f"{attempt_label} WARNING: Empty PLaMo translation")
        if len(attempt_counts) > 1:
            totals = tuple(sum(values) if all(value is not None for value in values) else None
                           for values in zip(*attempt_counts))
            self._console_token_usage(f"{request_label} request totals", totals)
        if not translated:
            warning = "PLaMo: empty translation after retry"
            warnings.append(warning)
            self._console(f"{request_label} WARNING: {warning}")
        return translated or text, usage, warnings


class GatewayHTTPServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        # Unexpected handler failures must also bypass the supervisor stderr.
        self.service._console(f"Gateway HTTP error from {client_address}:\n{traceback.format_exc()}")


def make_server(port, service, *, handler=Handler):
    # Both the public gateway and internal model server are local-only.
    httpd = GatewayHTTPServer((LOCAL_HOST, port), handler)
    httpd.daemon_threads = True
    httpd.service = service
    return httpd
