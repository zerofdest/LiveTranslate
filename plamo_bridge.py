"""Local Google-style PLaMo 3 gateway and shared source-history protocol."""

import http.client
import json
import logging
import os
import tempfile
import threading
import uuid
import unicodedata
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
HISTORY_PATH = APP_DIR / "plamo_source_history.txt"
GLOSSARY_JSON_PATH = APP_DIR / "glossary.json"
SETTINGS_PATH = APP_DIR / "user_settings.json"
log = logging.getLogger("LiveTranslate.PLaMo")

FIELD_ALIASES = {
    "text": ("q", "contents"),
    "source_lang": ("sl", "source"),
    "target_lang": ("tl", "target"),
}

# Accepted language codes and explicit aliases. Matching is case-insensitive.
LANGUAGE_ALIASES = {
    "ja": ("Japanese",),
    "en": ("English","en-us","en-GB","en-IN","en-CA"),
    "zh-hans": ("Simplified", "zh", "zh-cn"),
    "zh-hant": ("Traditional", "zh-tw", "zh-hk", "zh-tr"),
    "ko": ("Korean",),
    "ar": ("Arabic",),
    "de": ("German",),
    "es": ("Spanish",),
    "fr": ("French",),
    "id": ("Indonesian",),
    "it": ("Italian",),
    "nl": ("Dutch",),
    "ru": ("Russian",),
    "th": ("Thai",),
    "vi": ("Vietnamese",),
}
LANGUAGE_LOOKUP = {
    alias.casefold(): code
    for code, aliases in LANGUAGE_ALIASES.items()
    for alias in (code, *aliases)
}

TAG = "<|plamo:tag|>"
MSG = "<|plamo:msg|>"
KEY = "<|plamo:key|>"
VAL = "<|plamo:val|>"
INDEX = "<|plamo:index|>"
ITEM = "<|plamo:item|>"
BOS = "<|plamo:bos|>"
STOP_STRINGS = [TAG, BOS]
CONTROL_TOKENS = (TAG, MSG, KEY, VAL, INDEX, ITEM, BOS)

def sanitize(text: str) -> str:
    """Remove PFML3 control tokens outright from text fields."""
    for token in CONTROL_TOKENS:
        text = text.replace(token, "")
    return text


def normalize_language_code(value):
    """Return the canonical PFML3 language code, or None if unsupported."""
    if not isinstance(value, str):
        return None
    return LANGUAGE_LOOKUP.get(value.strip().casefold())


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


def build_pfml3_prompt(source, target_lang, *, source_lang=None, prompt="",
                       source_history="", glossary=()):
    """Build BOS, dataset, context, optional glossary, input, and output."""
    target_lang = normalize_language_code(target_lang)
    if target_lang is None:
        raise ValueError("Missing or unsupported target language")
    source_lang = normalize_language_code(source_lang)

    bits = [BOS, TAG, "dataset", MSG, "translation"]
    # The locally saved description precedes verified source history.
    # An empty description or history contributes no separator.
    context = "\n".join(part for part in
                        (sanitize(prompt), sanitize(source_history)) if part)
    bits.extend((TAG, "context", MSG, context))
    if glossary:
        bits.extend((TAG, "glossary"))
        for item in glossary:
            bits.extend((INDEX, sanitize(item["source"]), ITEM, sanitize(item["target"])))

    bits.extend((TAG, "input"))
    if source_lang is not None:
        bits.extend((KEY, "lang", VAL, source_lang))
    bits.extend((MSG, sanitize(source)))
    bits.extend((TAG, "output", KEY, "lang", VAL, target_lang, MSG))
    return "".join(bits)


def is_ignored_glossary_char(char: str) -> bool:
    return char in "\u200b\ufeff"


def normalize_japanese(text: str) -> str:
    """Normalize matching keys only; never rewrite the translation input."""
    text = "".join(c for c in text if not is_ignored_glossary_char(c))
    text = unicodedata.normalize("NFKC", text)
    text = unicodedata.normalize("NFKC", "".join(c for c in text if not is_ignored_glossary_char(c)))
    return "".join(
        chr(ord(c) + 0x60) if "\u3041" <= c <= "\u3096" or c in "ゝゞ" else c
        for c in text if not is_ignored_glossary_char(c)
    ).casefold()


def normalize_with_mapping(text: str):
    """Return the matching text and original half-open character spans."""
    parts, spans = [], []
    group = ""
    start = end = 0

    def append_group():
        normalized = normalize_japanese(group)
        parts.append(normalized)
        spans.extend([(start, end)] * len(normalized))

    for pos, char in enumerate(text):
        if is_ignored_glossary_char(char):
            continue
        # Keep combining marks and half-width voiced marks with their base.
        if group and (unicodedata.category(char).startswith("M") or char in "\uff9e\uff9f\u309b\u309c"):
            group += char
            end = pos + 1
        else:
            if group:
                append_group()
            group, start, end = char, pos, pos + 1
    if group:
        append_group()

    normalized = "".join(parts)
    whole = normalize_japanese(text)
    if normalized == whole:
        return normalized, spans

    # Rare cross-group Unicode compositions (e.g. Hangul Jamo): rebuild
    # spans from normalized prefixes to preserve full-string NFKC semantics.
    previous, spans = "", []
    for pos, char in enumerate(text):
        if is_ignored_glossary_char(char):
            continue
        current = normalize_japanese(text[:pos + 1])
        common = 0
        while common < min(len(previous), len(current)) and previous[common] == current[common]:
            common += 1
        left = min((a for a, _ in spans[common:]), default=pos)
        spans[common:] = [(left, pos + 1)] * (len(current) - common)
        previous = current
    return whole, spans


def load_matching_glossary(text: str, items) -> list[dict]:
    """Return longest non-overlapping matches, once per normalized source."""
    index = {}
    for order, item in enumerate(items):
        source, target = sanitize(item["source"]), sanitize(item["target"])
        key = normalize_japanese(source)
        if key and target:
            index.setdefault(key, []).append((order, source, target))
    if not index:
        return []
    normalized, spans = normalize_with_mapping(text)
    matches = []
    for key, entries in index.items():
        start = normalized.find(key)
        while start != -1:
            end = start + len(key)
            raw_start, raw_end = spans[start][0], spans[end - 1][1]
            actual = text[raw_start:raw_end]
            # Reject partial matches inside a compatibility expansion.
            if normalize_japanese(actual) == key:
                # Prefer an exact source; otherwise use the first glossary entry.
                order, _, target = next(
                    (entry for entry in entries if entry[1] == actual), entries[0]
                )
                matches.append((-len(key), raw_start, order, raw_end, key, actual, target))
            start = normalized.find(key, start + 1)

    # Keep the original longest-match and non-overlap policy.
    matches.sort()
    occupied = bytearray(len(text))
    selected = {}
    for _, start, order, end, key, source, target in matches:
        if any(occupied[start:end]):
            continue
        occupied[start:end] = b"\x01" * (end - start)
        if key not in selected:
            selected[key] = (start, order, source, target)

    return [
        {"source": source, "target": target}
        for start, order, source, target in sorted(selected.values(), key=lambda item: (item[0], item[1]))
    ]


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



def _atomic_text(path, content):
    """Publish complete UTF-8 files, including replacements on Windows."""
    path = Path(path)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def normalize_source(text):
    """Represent an ASR result as exactly one physical line."""
    return " ".join(text.splitlines())


def reset_history(turns, path=HISTORY_PATH):
    _atomic_text(path, f"{int(turns)}\n")


def record_source(text, turns, path=HISTORY_PATH):
    """Called once by the FIFO consumer, before any requests for this segment."""
    path = Path(path)
    text = normalize_source(text)
    header = f"{int(turns)}\n"
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            previous_header = stream.readline()
            previous_body = stream.read() if previous_header != header else None
    except FileNotFoundError:
        previous_header, previous_body = "", ""
    if previous_header != header:
        # Preserve previous records if the user changed the context count.
        if previous_header and not previous_header.strip().isdigit():
            previous_body = ""
        _atomic_text(path, header + (previous_body or "") + text + "\n")
    else:
        with path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
    return text


def read_source_history(text, path=HISTORY_PATH):
    """Never use history unless the last complete source equals the request."""
    from collections import deque
    try:
        with Path(path).open(encoding="utf-8", newline="") as stream:
            turns = int(stream.readline().strip())
            if not 0 <= turns <= 20:
                raise ValueError("Context count must be between 0 and 20")
            if not turns:
                return ""
            recent = deque(maxlen=turns + 1)
            for line in stream:
                if not line.endswith("\n"):
                    return ""
                recent.append(line.removesuffix("\n").removesuffix("\r"))
            if not recent or recent[-1] != text:
                return ""
            recent.pop()
            return "\n".join(recent)
    except (OSError, UnicodeError, ValueError) as error:
        log.warning("PLaMo history unavailable: %s", error)
        return ""


def parse_glossary(path):
    """Validate the entire UTF-8 text file before accepting any entry."""
    entries = []
    with Path(path).open(encoding="utf-8-sig") as stream:
        for number, raw in enumerate(stream, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            fields = [field.strip() for field in line.split(",")]
            if len(fields) != 2 or not all(fields):
                raise ValueError(f"Glossary line {number}: expected source,target")
            entries.append({"source": fields[0], "target": fields[1]})
    return entries


def glossary_path(value):
    return APP_DIR / Path(value).expanduser()


def convert_glossary(value, output=GLOSSARY_JSON_PATH):
    """Convert the validated text to the same JSON schema as the batch script."""
    if not value:
        return []
    source = glossary_path(value)
    if source.resolve() == Path(output).resolve():
        raise ValueError("Glossary input must not be the generated glossary.json")
    entries = parse_glossary(source)
    data = json.dumps(entries, ensure_ascii=False, indent=2) + "\n"
    _atomic_text(output, data)
    return entries


def prepare_glossary_settings(local, previous, output=GLOSSARY_JSON_PATH, *, force=False):
    """Compile only a newly committed path, an explicit update, or a migration.

    The saved revision is the gateway's cache key. Invalid paths explicitly
    disable glossary injection without trusting an older generated JSON file.
    """
    value = str(local.get("glossary_path") or "").strip()
    local["glossary_path"] = value
    keys = ("glossary_prepared_path", "glossary_revision", "glossary_enabled")
    if not force and previous.get("glossary_prepared_path") == value and all(k in previous for k in keys):
        local.update({key: previous[key] for key in keys})
        return None

    local.update(glossary_prepared_path=value, glossary_revision=uuid.uuid4().hex,
                 glossary_enabled=False)
    if not value:
        return None
    try:
        entries = convert_glossary(value, output)
        local["glossary_enabled"] = bool(entries)
    except (OSError, ValueError, UnicodeError) as error:
        return str(error)
    return None


class HTTP10Connection(http.client.HTTPConnection):
    _http_vsn = 10
    _http_vsn_str = "HTTP/1.0"


def _request(host, port, path, body, content_type, timeout):
    connection = HTTP10Connection(host, port, timeout=timeout)
    try:
        connection.request("POST", path, body=body, headers={
            "Content-Type": content_type, "Connection": "close",
        })
        with connection.getresponse() as response:
            raw = response.read()
            if response.status != 200:
                detail = raw.decode("utf-8", "replace")
                # Keep gateway errors concise without altering backend HTTP errors.
                if path == "/translate":
                    try:
                        error = json.loads(detail)
                        if isinstance(error, dict) and isinstance(error.get("error"), str):
                            detail = error["error"]
                    except ValueError:
                        pass
                raise RuntimeError(f"HTTP {response.status}: {detail[:1200]}")
            return json.loads(raw)
    finally:
        connection.close()


def request_google(url, text, source_lang, target_lang, timeout):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "http" or not parts.hostname:
        raise ValueError("PLaMo requires a local HTTP translation endpoint")
    # Use a form body rather than a query string to avoid URL-length limits.
    body = urllib.parse.urlencode({"q": text, "sl": source_lang, "tl": target_lang}).encode("ascii")
    return _request(parts.hostname, parts.port or 80, parts.path or "/translate",
                    body, "application/x-www-form-urlencoded", timeout)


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
        if not revision or not local.get("glossary_enabled"):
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
        prompt = prompts.get("plamo3", "") if isinstance(prompts, dict) else ""
        if not isinstance(prompt, str):
            log.warning("Ignoring invalid PLaMo context description")
            prompt = ""
        local = settings.get("llama_cpp_local") or {}
        glossary = load_matching_glossary(sanitize(text), self._prepared_glossary(local))
        pfml = build_pfml3_prompt(
            text, target_lang, source_lang=source_lang, prompt=prompt,
            source_history=read_source_history(text, self.history_path), glossary=glossary,
        )
        timeout = max(1, float(settings.get("timeout", 10)))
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
            result = _request("127.0.0.1", self.backend_port, "/v1/completions",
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
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    httpd.daemon_threads = True
    httpd.service = service
    return httpd
