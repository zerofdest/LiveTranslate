"""OpenAI-compatible local translation gateway and PLaMo service."""

from livetranslate.config.defaults import LOCAL_HOST
from livetranslate.config.languages import SOURCE_LANGUAGES, same_translation_language

from livetranslate.config.snapshot import GatewaySettings, GatewaySettingsSlot

import json
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count
from urllib.parse import urlsplit
from uuid import uuid4

from livetranslate.paths import GLOSSARY_INDEX_FILE
from livetranslate.translation.plamo.prompt import (
    normalize_source_language_code, build_pfml3_prompt, sanitize, STOP_STRINGS, TAG, MSG,
)
from livetranslate.translation.glossary import get_glossary_index
from livetranslate.translation.history import SourceHistoryStore
from livetranslate.translation.plamo.client import (
    CALIBRATION_HEADER, CONTEXT_RETRY_HEADER, DEADLINE_HEADER, RETRY_FORMAT, RETRY_HEADER,
    TranslationDeadlineExceeded, _request,
)
from livetranslate.translation.hymt.diagnostics import write_console
from livetranslate.translation.protocol import (
    CHAT_COMPLETIONS_PATH, EXTRA_TARGET_HEADER, FLUSHER_API_KEY,
    LIVE_TRANSLATE_CLIENT, LIVE_TRANSLATE_HEADER, MODELS_PATH, PLAMO_EMPTY_AFTER_RETRY,
    SOURCE_LANGUAGE_HEADER, usage_counts,
)


class UnknownExtraTarget(ValueError):
    """The requested subtitle slot has no configured target language."""


def request_target(settings, extra_slot):
    if extra_slot is None:
        return settings.target_lang
    target_lang = settings.target_for_extra_slot(extra_slot)
    if target_lang is None:
        raise UnknownExtraTarget("Extra subtitle target is not configured")
    return target_lang


def extract_message_text(messages):
    """Read the current user message without forwarding previous turns."""
    if not isinstance(messages, list):
        return None
    content = next((message.get("content") for message in reversed(messages)
                    if isinstance(message, dict) and message.get("role") == "user"), None)
    if isinstance(content, list):
        return next((part.get("text") for part in reversed(content)
                     if isinstance(part, dict) and part.get("type") == "text"), None)
    return content


def decode_chat_request(body, *, flusher):
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        # Flusher substitutes chat text directly into its compact JSON template.
        # Re-quote that field when characters such as quotes broke the JSON.
        if flusher:
            user_content = '{"role":"user","content":'
            prefix, opening, remainder = body.partition(user_content + '"')
            source, closing, suffix = remainder.rpartition('"}],')
            if opening and closing:
                return json.loads(prefix + user_content + json.dumps(source) + "}]," + suffix)
        raise


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    max_source_chars = 5000
    _retry_stream = False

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

    def send_body(self, status, content_type, data):
        self.close_connection = True
        self.send_response(status)
        self.send_header("Connection", "close")
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        for name, value in self.response_headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    response_headers = (
        ("Cache-Control", "no-store"),
        ("Access-Control-Allow-Origin", "*"),
        ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
        ("Access-Control-Allow-Headers",
         "Authorization, Content-Type, OpenAI-Organization, OpenAI-Project, OpenAI-Beta, "
         "X-Stainless-Lang, X-Stainless-Package-Version, X-Stainless-OS, X-Stainless-Arch, "
         "X-Stainless-Runtime, X-Stainless-Runtime-Version, X-Stainless-Retry-Count, "
         "X-Stainless-Timeout, X-Stainless-Helper-Method"),
    )

    def _retry_started(self, usage):
        # HTTP/1.0 close-delimited response, negotiated by the managed client.
        # Do not send headers until a real retry, so a slow first attempt has
        # exactly the same timeout as a normal non-retried request.
        self.close_connection = True
        self.send_response(200)
        self.send_header("Connection", "close")
        self.send_header("Content-Type", RETRY_FORMAT)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self._retry_stream = True
        self._send_record({"event": "retry", "usage": usage})

    def _send_record(self, payload):
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8") + b"\n")
        self.wfile.flush()

    def send_json(self, status, payload):
        if self._retry_stream:
            # The transport status was sent with the progress notification.
            self._send_record({"status": status, "body": payload})
            return
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_body(status, "application/json; charset=utf-8", data)

    def send_api_error(self, status, message, *, param=None, usage=None):
        payload = {"error": {
            "message": message,
            "type": "invalid_request_error" if status < 500 else "server_error",
            "param": param,
            "code": None,
        }}
        if usage:
            payload["usage"] = usage
        self.send_json(status, payload)

    def do_OPTIONS(self) -> None:
        if urlsplit(self.path).path not in (CHAT_COMPLETIONS_PATH, MODELS_PATH):
            self.send_api_error(404, "Not found")
            return
        self.send_json(200, {})

    def is_flusher_request(self):
        credentials = self.headers.get("Authorization", "").split()
        return (len(credentials) == 2 and credentials[0].lower() == "bearer"
                and credentials[1] == FLUSHER_API_KEY)

    def send_completion(self, content, usage, finish_reason, warnings, *, stream, include_usage):
        metadata = {
            "id": f"chatcmpl-{uuid4().hex}",
            "created": int(time.time()),
            "model": self.server.service.model,
        }
        message = {"role": "assistant", "content": content}
        usage = {**usage, "total_tokens": usage["prompt_tokens"] + usage["completion_tokens"]}
        if not stream:
            payload = {
                **metadata, "object": "chat.completion",
                "choices": [{"index": 0, "message": message, "finish_reason": finish_reason}],
                "usage": usage,
            }
            if warnings:
                payload["warnings"] = warnings
            self.send_json(200, payload)
            return

        # The native backends complete a whole translation, including any retry,
        # before the gateway emits its Chat Completions SSE events.
        chunk = {**metadata, "object": "chat.completion.chunk"}
        if include_usage:
            chunk["usage"] = None
        events = [
            {**chunk, "choices": [{"index": 0, "delta": message, "finish_reason": None}]},
            {**chunk, "choices": [{"index": 0, "delta": {}, "finish_reason": finish_reason}]},
        ]
        if include_usage:
            events.append({**chunk, "choices": [], "usage": usage})
        data = "".join(f"data: {json.dumps(event, ensure_ascii=False)}\n\n" for event in events)
        self.send_body(200, "text/event-stream; charset=utf-8", (data + "data: [DONE]\n\n").encode("utf-8"))

    def handle_translation(self, fields):
        text = extract_message_text(fields.get("messages"))
        if not isinstance(text, str) or not text:
            self.send_api_error(400, "Current source text is required", param="messages")
            return
        if self.max_source_chars is not None and len(text) > self.max_source_chars:
            self.send_api_error(400, f"Current source text exceeds {self.max_source_chars} characters",
                                param="messages")
            return

        # Managed gateways may listen while the native backend is loading.
        # External callers receive an explicit 503 rather than contacting a
        # partially initialized backend; standalone test/services are unchanged.
        status = getattr(self.server, "startup_status", None)
        if status is not None:
            state = status()
            if state["translation_failed"] or not state["translation_ready"]:
                self.send_api_error(503, "Local model startup failed" if state["translation_failed"]
                                    else "Local model is still loading")
                return

        flusher = self.is_flusher_request()
        live_request = not flusher and self.headers.get(LIVE_TRANSLATE_HEADER) == LIVE_TRANSLATE_CLIENT
        extra_slot = self.headers.get(EXTRA_TARGET_HEADER) if live_request else None
        options = {}
        if live_request and self.headers.get(CALIBRATION_HEADER) == "1":
            options["calibration"] = True
        elif live_request and DEADLINE_HEADER in self.headers:
            raw = self.headers[DEADLINE_HEADER]
            if not raw.isdecimal() or len(raw) > 19 or int(raw) > time.perf_counter_ns() + (2**31 * 1_000_000):
                self.send_api_error(400, "Invalid translation deadline")
                return
            options["deadline_ns"] = int(raw)
            options["without_context"] = self.headers.get(CONTEXT_RETRY_HEADER) == "1"
        # Source is per ASR segment, never a write to the committed settings.
        # External OpenAI/Flusher requests retain the gateway's configured source.
        source_language = self.headers.get(SOURCE_LANGUAGE_HEADER) if live_request else None
        if source_language is not None:
            if source_language not in dict(SOURCE_LANGUAGES):
                self.send_api_error(400, "Invalid LiveTranslate source language")
                return
            options["source_language"] = source_language
        if (live_request and self.headers.get(RETRY_HEADER) == RETRY_FORMAT
                and fields.get("stream") is not True and isinstance(self.server.service, PlamoService)):
            options["on_retry"] = self._retry_started
        try:
            translated, usage, warnings, source_lang, finish_reason = self.server.service.translate(
                text, include_history=live_request, extra_slot=extra_slot, **options)
        except TranslationDeadlineExceeded:
            # The managed client shares this deadline and discards the response.
            self.close_connection = True
            return
        except UnknownExtraTarget as exc:
            self.send_api_error(404, str(exc))
            return
        except Exception as exc:
            self.log_message("Translation failed: %s", exc)
            self.send_api_error(502, str(exc), usage=getattr(exc, "usage", None) if live_request else None)
            return

        if flusher:
            src = source_lang.split("-", 1)[0] if source_lang not in (None, "auto") else "und"
            translated = json.dumps({"sentence": translated, "src": src}, ensure_ascii=False)
        stream_options = fields.get("stream_options")
        self.send_completion(
            translated, usage, finish_reason, warnings if live_request else (),
            stream=not flusher and fields.get("stream") is True,
            include_usage=isinstance(stream_options, dict) and stream_options.get("include_usage") is True,
        )

    def do_GET(self) -> None:
        if urlsplit(self.path).path != MODELS_PATH:
            self.send_api_error(404, "Not found")
            return
        self.send_json(200, {"object": "list", "data": [{
            "id": self.server.service.model,
            "object": "model",
            "created": self.server.created,
            "owned_by": "livetranslate",
        }]})

    def do_POST(self) -> None:
        if urlsplit(self.path).path != CHAT_COMPLETIONS_PATH:
            self.send_api_error(404, "Not found")
            return
        if self.headers.get_content_type() != "application/json":
            self.send_api_error(415, "Content-Type must be application/json")
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1_000_000:
                raise ValueError("Missing, invalid or oversized request body")
            body = self.rfile.read(size).decode("utf-8")
            fields = decode_chat_request(body, flusher=self.is_flusher_request())
            if not isinstance(fields, dict):
                raise ValueError("JSON request must be an object")
        except (ValueError, UnicodeError) as exc:
            self.send_api_error(400, str(exc))
            return

        try:
            self.handle_translation(fields)
        except ConnectionError:
            # A timed client can disconnect between the last read and response write.
            if DEADLINE_HEADER not in self.headers:
                raise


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

    def translate(self, text, *, include_history=False, extra_slot=None, on_retry=None,
                  source_language=None, calibration=False, deadline_ns=None, without_context=False):
        # Capture once: retries and prompt construction use one committed revision.
        settings = self._settings.get()
        effective_source = settings.source_lang if source_language is None else source_language
        source_lang = normalize_source_language_code(effective_source)
        target_lang = "zh-hant" if calibration else request_target(settings, extra_slot)
        if not include_history and same_translation_language(effective_source, target_lang):
            return text, {"prompt_tokens": 0, "completion_tokens": 0}, [], source_lang, "stop"
        if calibration:
            from livetranslate.translation.calibration import CONTEXT, GLOSSARY
            history, glossary = CONTEXT, GLOSSARY
        else:
            history = (self.history_store.get_context(settings.context_turns)
                       if include_history and not without_context else "")
            glossary = get_glossary_index(self.glossary_output, settings.glossary_revision)
        pfml = build_pfml3_prompt(
            text, target_lang, source_lang=source_lang, prompt=settings.prompt,
            source_history=history,
            glossary_index=glossary, omit_context=without_context,
        )
        usage = {"prompt_tokens": 0, "completion_tokens": 0}
        try:
            return self._complete(pfml, settings.timeout, text, source_lang, usage, on_retry,
                                  deadline_ns, without_context)
        except Exception as exc:
            # Preserve completed attempts and any usage in a backend error.
            prompt, completion = usage_counts(getattr(exc, "usage", None))
            usage["prompt_tokens"] += prompt
            usage["completion_tokens"] += completion
            exc.usage = usage
            raise

    def _complete(self, pfml, timeout, text, source_lang, usage, on_retry, deadline_ns, without_context):
        request_label = f"[PLaMo #{next(self._request_ids)}]"
        attempt_counts = []
        warnings = []
        translated = ""
        attempts = 1 if without_context else 2
        for attempt in range(attempts):
            attempt_label = f"{request_label} attempt={attempt + 1}/{attempts}"
            body = json.dumps({"model": self.model, "prompt": pfml, "stop": STOP_STRINGS},
                              ensure_ascii=False).encode("utf-8")
            # Format PFML3 for console display only; the submitted body retains
            # the original exact prompt. Each retry gets its own diagnostic.
            context_header = f"{TAG}context{MSG}"
            display_pfml = pfml.replace(TAG, "\n" + TAG).replace(
                context_header, context_header + "\n"
            )
            input_start = display_pfml.find(f"{TAG}input")
            if input_start != -1:
                msg_pos = display_pfml.find(MSG, input_start)
                if msg_pos != -1:
                    msg_end = msg_pos + len(MSG)
                    display_pfml = display_pfml[:msg_end] + "\n" + display_pfml[msg_end:]
            self._console(
                f"{attempt_label} BEGIN PFML3\n{display_pfml}\n{attempt_label} END PFML3"
            )
            timing = {"deadline_ns": deadline_ns} if deadline_ns is not None else {}
            result = _request(LOCAL_HOST, self.backend_port, "/v1/completions",
                              body, "application/json", timeout, **timing)
            reported = result.get("usage")
            prompt_tokens, completion_tokens = usage_counts(reported, missing=None)
            usage["prompt_tokens"] += prompt_tokens or 0
            usage["completion_tokens"] += completion_tokens or 0
            total_tokens = reported.get("total_tokens") if isinstance(reported, dict) else None
            if type(total_tokens) is not int or total_tokens < 0:
                total_tokens = (prompt_tokens + completion_tokens
                                if prompt_tokens is not None and completion_tokens is not None else None)
            counts = (prompt_tokens, completion_tokens, total_tokens)
            attempt_counts.append(counts)
            self._console_token_usage(attempt_label, counts)
            choice = result["choices"][0]
            finish_reason = choice.get("finish_reason")
            if finish_reason not in ("stop", "length"):
                raise RuntimeError(f"Unexpected PLaMo finish_reason: {finish_reason!r}")
            if finish_reason == "length":
                warning = "PLaMo: generation length limit (finish_reason=length)"
                if warning not in warnings:
                    warnings.append(warning)
                self._console(f"{attempt_label} WARNING: {warning}")
            output = choice["text"]
            translated = sanitize(output).strip() if output is not None else ""
            if translated:
                break
            if attempt + 1 < attempts and on_retry is not None:
                on_retry(dict(usage))
            self._console(f"{attempt_label} WARNING: Empty PLaMo translation")
        if len(attempt_counts) > 1:
            totals = tuple(sum(values) if all(value is not None for value in values) else None
                           for values in zip(*attempt_counts))
            self._console_token_usage(f"{request_label} request totals", totals)
        if not translated:
            warning = PLAMO_EMPTY_AFTER_RETRY
            warnings.append(warning)
            self._console(f"{request_label} WARNING: {warning}")
        return translated or text, usage, warnings, source_lang, finish_reason


class GatewayHTTPServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        # Unexpected handler failures must also bypass the supervisor stderr.
        self.service._console(f"Gateway HTTP error from {client_address}:\n{traceback.format_exc()}")


def make_server(port, service, *, handler=Handler):
    # Both the public gateway and internal model server are local-only.
    httpd = GatewayHTTPServer((LOCAL_HOST, port), handler)
    httpd.daemon_threads = True
    httpd.service = service
    httpd.created = int(time.time())
    return httpd
