"""Compile one shared glossary index and match source text against its trie."""
import json
import logging
import threading
import unicodedata
import uuid
from collections import OrderedDict
from pathlib import Path

from livetranslate.paths import resolve_user_path
from livetranslate.storage.atomic import atomic_bytes
from livetranslate.translation.hymt.tokens import sanitize as sanitize_hymt
from livetranslate.translation.plamo.prompt import sanitize as sanitize_plamo

log = logging.getLogger("LiveTranslate.Glossary")
INDEX_VERSION = 1
HYMT_SEPARATOR = " translates to "


def is_ignored_glossary_char(char: str) -> bool:
    return char in "\u200b\ufeff"


def normalize_japanese(text: str) -> str:
    """Normalize matching keys only; never rewrite the translation input."""
    text = "".join(c for c in text if not is_ignored_glossary_char(c))
    text = unicodedata.normalize("NFKC", text)
    return "".join(
        chr(ord(c) + 0x60) if "\u3041" <= c <= "\u3096" or c in "ゝゞ" else c
        for c in text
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

    def to_bytes(self):
        return (json.dumps({
            "version": INDEX_VERSION,
            "unicode_version": unicodedata.unidata_version,
            "revision": self.revision,
            "nodes": self._nodes,
        }, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")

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


_cache_lock = threading.Lock()
_cache = OrderedDict()


def get_glossary_index(path, revision):
    """Share loaded snapshots within a process; reload only on revision change.

    Both local gateways consume the same index published by the GUI.
    A failed load is not cached: a concurrent settings publication/rollback
    may briefly make the old revision unavailable on disk.
    """
    if not path or not isinstance(revision, str) or not revision:
        return None
    key = (Path(path), revision)
    with _cache_lock:
        if key in _cache:
            _cache.move_to_end(key)
            return _cache[key]
        try:
            index = GlossaryIndex.load(path, revision)
        except (OSError, ValueError) as error:
            log.warning("Could not load glossary index: %s", error)
            return None
        _cache[key] = index
        if len(_cache) > 4:
            _cache.popitem(last=False)
        return index


def publish_glossary(local, output):
    """Refresh a draft from its source. Return an undo action only if the index changed."""
    value = str(local.get("glossary_path") or "").strip()
    if not value:
        # Detach the index without touching the disk, even on a read-only volume.
        local.update(glossary_path="", glossary_prepared_path="", glossary_revision=None,
                     glossary_enabled=False)
        return None

    source = resolve_user_path(value).resolve()
    output = Path(output)
    if source == output.resolve():
        raise ValueError("Glossary input must not be the generated index")
    entries = parse_glossary(source)
    if any(HYMT_SEPARATOR in entry["source"] for entry in entries):
        raise ValueError("Glossary source contains the reserved Hy-MT3 separator")

    try:
        previous = output.read_bytes()
    except FileNotFoundError:
        previous = None
    revision = local.get("glossary_revision")
    index = GlossaryIndex.compile(entries, revision)
    changed = previous is None or not isinstance(revision, str) or not revision or previous != index.to_bytes()
    if changed:
        # Only a new revision invalidates the gateways' in-memory snapshots.
        index.revision = uuid.uuid4().hex
        atomic_bytes(output, index.to_bytes())
    local.update(glossary_path=value, glossary_prepared_path=value,
                 glossary_revision=index.revision, glossary_enabled=index.enabled)

    def undo():
        if previous is None:
            output.unlink(missing_ok=True)
        else:
            atomic_bytes(output, previous)

    return undo if changed else None
