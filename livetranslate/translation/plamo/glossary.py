"""Normalize, match, compile and restore committed llama.cpp glossaries."""

from livetranslate.config.defaults import LOCAL_TRANSLATION_DEFAULTS

import json
import os
import tempfile
import unicodedata
import uuid
from pathlib import Path

from livetranslate.paths import (PLAMO_GLOSSARY_FILE as GLOSSARY_JSON_PATH,
    HYMT_GLOSSARY_FILE as HYMT_GLOSSARY_PATH, resolve_user_path)
from livetranslate.translation.local.catalog import PLAMO_MODELS, PLAMO_MODEL, MODEL_ASSETS
from livetranslate.storage.atomic import atomic_text as _atomic_text
from livetranslate.translation.plamo.prompt import sanitize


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
    return resolve_user_path(value)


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


def glossary_format(local):
    model = local.get("model")
    if model not in MODEL_ASSETS:
        model = PLAMO_MODEL
    return "plamo3" if model in PLAMO_MODELS else "hymt3"


def glossary_needs_update(local, previous, *, force=False):
    value = str(local.get("glossary_path") or "").strip()
    keys = ("glossary_prepared_path", "glossary_revision", "glossary_enabled")
    return (force or previous.get("glossary_prepared_path") != value
            or previous.get("glossary_format", LOCAL_TRANSLATION_DEFAULTS["glossary_format"]) != glossary_format(local)
            or not all(key in previous for key in keys))


HYMT_SEPARATOR = " translates to "


def convert_hymt_glossary(value, output=HYMT_GLOSSARY_PATH):
    """Compile the shared source,target file into Hy-MT3 glossary syntax."""
    source = glossary_path(value)
    if source.resolve() == Path(output).resolve():
        raise ValueError("Glossary input must not be the generated Hy-MT3 glossary")
    entries = parse_glossary(source)
    for entry in entries:
        if HYMT_SEPARATOR in entry["source"]:
            raise ValueError("Glossary source contains the reserved Hy-MT3 separator")
    _atomic_text(output, "".join(
        f'{entry["source"]}{HYMT_SEPARATOR}{entry["target"]}\n' for entry in entries))
    return entries


def read_hymt_glossary(path):
    """Read the locally compiled text without forwarding the whole glossary."""
    entries = []
    with Path(path).open(encoding="utf-8-sig") as stream:
        for number, raw in enumerate(stream, 1):
            line = raw.rstrip("\r\n")
            if not line:
                continue
            source, separator, target = line.partition(HYMT_SEPARATOR)
            if not separator or not source or not target:
                raise ValueError(f"Invalid Hy-MT3 glossary line {number}")
            entries.append({"source": source, "target": target})
    return entries


def prepare_glossary_settings(local, previous, output=None, *, force=False):
    """Compile the selected model's format only on a committed change or update."""
    value = str(local.get("glossary_path") or "").strip()
    local["glossary_path"] = value
    profile = glossary_format(local)
    keys = ("glossary_prepared_path", "glossary_revision", "glossary_enabled")
    if not glossary_needs_update(local, previous, force=force):
        local.update({key: previous[key] for key in keys}, glossary_format=profile)
        return None

    local.update(glossary_prepared_path=value, glossary_revision=uuid.uuid4().hex,
                 glossary_enabled=False, glossary_format=profile)
    if not value:
        return None
    try:
        if profile == "plamo3":
            entries = convert_glossary(value, GLOSSARY_JSON_PATH if output is None else output)
        else:
            entries = convert_hymt_glossary(value, HYMT_GLOSSARY_PATH if output is None else output)
        local["glossary_enabled"] = bool(entries)
    except (OSError, ValueError, UnicodeError) as error:
        return str(error)
    return None


def _restore_glossary_file(previous, output=GLOSSARY_JSON_PATH):
    """Restore the compiled glossary if committing settings fails."""
    if previous is None:
        output.unlink(missing_ok=True)
        return
    if output.exists() and output.read_bytes() == previous:
        return
    fd, path = tempfile.mkstemp(dir=output.parent, prefix="glossary-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(previous)
        os.replace(path, output)
    finally:
        if os.path.exists(path):
            os.unlink(path)
