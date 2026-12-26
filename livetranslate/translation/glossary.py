"""Compile glossary outputs and match current source text with the persisted trie."""
import json
import logging
import os
import tempfile
import threading
import unicodedata
import uuid
from collections import OrderedDict
from pathlib import Path

from livetranslate.config.defaults import GLOSSARY_INDEX_FORMAT as INDEX_FORMAT
from livetranslate.paths import (
    GLOSSARY_INDEX_FILE, HYMT_GLOSSARY_FILE, PLAMO_GLOSSARY_FILE, resolve_user_path,
)
from livetranslate.storage.atomic import atomic_text
from livetranslate.translation.plamo.prompt import sanitize as sanitize_plamo
from livetranslate.translation.hymt.tokens import sanitize as sanitize_hymt

log = logging.getLogger("LiveTranslate.Glossary")
INDEX_VERSION = 1
HYMT_SEPARATOR = " translates to "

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


class GlossaryIndex:
    """A flat prefix trie with ordered source/target alternatives at terminals.

    The persisted nodes already contain normalized keys (edges) and sanitized
    entries. Loading validates the stored structure but never recompiles terms.
    """
    def __init__(self, nodes, revision):
        self._nodes = nodes
        self.revision = revision

    @classmethod
    def compile(cls, items, revision):
        nodes = [[{}, []]]
        for order, item in enumerate(items):
            source = sanitize_hymt(sanitize_plamo(item["source"]))
            target = sanitize_hymt(sanitize_plamo(item["target"]))
            key = normalize_japanese(source)
            if not key or not target:
                continue
            node = 0
            for char in key:
                children = nodes[node][0]
                child = children.get(char)
                if child is None:
                    child = len(nodes)
                    children[char] = child
                    nodes.append([{}, []])
                node = child
            nodes[node][1].append([order, source, target])
        return cls(nodes, revision)

    @property
    def enabled(self):
        return len(self._nodes) > 1

    def to_json(self):
        return json.dumps({
            "version": INDEX_VERSION,
            "unicode_version": unicodedata.unidata_version,
            "revision": self.revision,
            "nodes": self._nodes,
        }, ensure_ascii=False, separators=(",", ":")) + "\n"

    def save(self, path):
        atomic_text(path, self.to_json())

    @classmethod
    def load(cls, path, revision):
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if (not isinstance(payload, dict) or payload.get("version") != INDEX_VERSION
                or payload.get("unicode_version") != unicodedata.unidata_version):
            raise ValueError("Unsupported glossary index version")
        if not isinstance(revision, str) or not revision or payload.get("revision") != revision:
            raise ValueError("Glossary index revision does not match committed settings")
        nodes = payload.get("nodes")
        if not isinstance(nodes, list) or not nodes:
            raise ValueError("Invalid glossary index nodes")
        parents = set()
        for pos, node in enumerate(nodes):
            if (not isinstance(node, list) or len(node) != 2
                    or not isinstance(node[0], dict) or not isinstance(node[1], list)):
                raise ValueError("Invalid glossary index node")
            for char, child in node[0].items():
                if (len(char) != 1 or type(child) is not int
                        or not pos < child < len(nodes) or child in parents):
                    raise ValueError("Invalid glossary index edge")
                parents.add(child)
            for entry in node[1]:
                if (not isinstance(entry, list) or len(entry) != 3
                        or type(entry[0]) is not int or entry[0] < 0
                        or not isinstance(entry[1], str) or not isinstance(entry[2], str)
                        or not entry[1] or not entry[2]):
                    raise ValueError("Invalid glossary index entry")
        if len(parents) != len(nodes) - 1 or nodes[0][1]:
            raise ValueError("Invalid glossary index topology")
        return cls(nodes, revision)

    def match(self, text: str) -> list[dict]:
        """Match only trie prefixes present in the normalized input."""
        if not self.enabled:
            return []
        normalized, spans = normalize_with_mapping(text)
        matches = []
        for start in range(len(normalized)):
            node = 0
            for end in range(start, len(normalized)):
                child = self._nodes[node][0].get(normalized[end])
                if child is None:
                    break
                node = child
                entries = self._nodes[node][1]
                if not entries:
                    continue
                key = normalized[start:end + 1]
                raw_start, raw_end = spans[start][0], spans[end][1]
                actual = text[raw_start:raw_end]
                # Reject partial matches inside a compatibility expansion.
                if normalize_japanese(actual) != key:
                    continue
                order, _, target = next(
                    (entry for entry in entries if entry[1] == actual), entries[0])
                matches.append((-len(key), raw_start, order, raw_end, key, actual, target))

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


EMPTY_INDEX = GlossaryIndex([[{}, []]], None)
_cache_lock = threading.Lock()
_cache = OrderedDict()


def get_glossary_index(path, revision):
    """Share loaded snapshots within a process; reload only on revision change.

    The GUI and PLaMo gateway are separate processes and load the same file.
    A failed load is not cached: a concurrent settings publication/rollback
    may briefly make the old revision unavailable on disk.
    """
    if not path or not isinstance(revision, str) or not revision:
        return EMPTY_INDEX
    key = (Path(path), revision)
    with _cache_lock:
        if key in _cache:
            _cache.move_to_end(key)
            return _cache[key]
        try:
            index = GlossaryIndex.load(path, revision)
        except (OSError, ValueError, UnicodeError) as error:
            log.warning("Could not load glossary index: %s", error)
            return EMPTY_INDEX
        _cache[key] = index
        if len(_cache) > 4:
            _cache.popitem(last=False)
        return index


def glossary_needs_update(local, previous, *, force=False):
    value = str(local.get("glossary_path") or "").strip()
    keys = ("glossary_prepared_path", "glossary_revision", "glossary_enabled")
    return (force or previous.get("glossary_prepared_path") != value
            or previous.get("glossary_format") != INDEX_FORMAT
            or not all(key in previous for key in keys))


def _legacy_entries(local, output):
    """One-time migration from the committed legacy backend artifact, if present."""
    parent = Path(output).parent
    if local.get("glossary_format") == "hymt3":
        path = parent / HYMT_GLOSSARY_FILE.name
        if not path.is_file():
            return None
        entries = []
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not line:
                continue
            source, separator, target = line.partition(HYMT_SEPARATOR)
            if not separator or not source or not target:
                raise ValueError(f"Invalid legacy glossary line {number}")
            entries.append({"source": source, "target": target})
        return entries
    path = parent / PLAMO_GLOSSARY_FILE.name
    if not path.is_file():
        return None
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not all(
        isinstance(item, dict) and all(isinstance(item.get(k), str) and item[k] for k in ("source", "target"))
        for item in entries
    ):
        raise ValueError("Invalid legacy glossary JSON")
    return entries


def _glossary_files(output):
    output = Path(output)
    return output.with_name(PLAMO_GLOSSARY_FILE.name), output.with_name(HYMT_GLOSSARY_FILE.name), output


def backup_glossary_files(output):
    backups = {}
    for path in _glossary_files(output):
        try:
            backups[path] = path.read_bytes()
        except FileNotFoundError:
            backups[path] = None
    return backups


def prepare_glossary_settings(local, previous, output=GLOSSARY_INDEX_FILE, *, force=False, backups=None):
    """Synchronize the glossary exports and commit their index revision to local settings."""
    value = str(local.get("glossary_path") or "").strip()
    local["glossary_path"] = value
    keys = ("glossary_prepared_path", "glossary_revision", "glossary_enabled")
    if not glossary_needs_update(local, previous, force=force):
        local.update({key: previous[key] for key in keys}, glossary_format=INDEX_FORMAT)
        return None

    if value or previous.get("glossary_path") or previous.get("glossary_enabled"):
        local.update(glossary_prepared_path=value, glossary_revision=None,
                     glossary_enabled=False, glossary_format=INDEX_FORMAT)
    if not value:
        # Disabling must also succeed if the generated directory is read-only.
        # The revision is detached. Keep the last artifacts for recovery.
        return None
    migrating = (not force and previous.get("glossary_format") != INDEX_FORMAT
                 and previous.get("glossary_prepared_path") == value
                 and all(key in previous for key in keys))
    # Do not reactivate a previously disabled/invalid glossary on migration.
    if migrating and not previous["glossary_enabled"]:
        return None
    written = {}
    try:
        json_path, hymt_path, index_path = _glossary_files(output)
        entries = []
        if value:
            source = glossary_path(value).resolve()
            if any(source == path.resolve() for path in (json_path, hymt_path, index_path)):
                raise ValueError("Glossary input must not be a generated glossary file")
            entries = _legacy_entries(previous, output) if migrating else None
            if entries is None:
                entries = parse_glossary(source)
        if any(HYMT_SEPARATOR in entry["source"] for entry in entries):
            raise ValueError("Glossary source contains the reserved Hy-MT3 separator")

        if backups is None:
            backups = backup_glossary_files(output)
        previous_revision = previous.get("glossary_revision")
        revision = (previous_revision or uuid.uuid4().hex) if value else "empty"
        index = GlossaryIndex.compile(entries, revision)
        index_json = index.to_json()
        if value and revision == previous_revision and backups[index_path] != index_json.encode("utf-8"):
            # Publish a new revision when changing the index so gateways reload it.
            index.revision = uuid.uuid4().hex
            index_json = index.to_json()
        contents = {
            json_path: json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
            hymt_path: "".join(f'{entry["source"]}{HYMT_SEPARATOR}{entry["target"]}\n' for entry in entries),
            index_path: index_json,
        }
        for path, content in contents.items():
            if content.encode("utf-8") != backups[path]:
                atomic_text(path, content)
                written[path] = backups[path]
    except (OSError, ValueError, RuntimeError, TypeError) as error:
        restore_glossary_files(written)
        for key in (*keys, "glossary_format"):
            if key in previous:
                local[key] = previous[key]
            else:
                local.pop(key, None)
        return str(error) or type(error).__name__
    if value:
        local.update(glossary_revision=index.revision, glossary_enabled=index.enabled)
    return None


def restore_glossary_files(backups):
    """Restore glossary output files after a failed publication or settings save."""
    error = None
    for path, previous in reversed(tuple(backups.items())):
        try:
            _restore_glossary_file(previous, path)
        except OSError as failure:
            error = failure
            log.exception("Unable to restore glossary file %s", path)
    if error is not None:
        raise error


def _restore_glossary_file(previous, output):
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
