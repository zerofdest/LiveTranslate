"""Persistent shared matching index and explicit update lifecycle."""
import json
from unittest.mock import patch

import pytest

from livetranslate.translation import glossary as g
from livetranslate.translation.hymt import tokens as hymt
from livetranslate.translation.plamo import prompt as plamo


def entries(*terms):
    return [{"source": source, "target": target} for source, target in terms]


def test_longest_nonoverlap_original_order_and_normalized_dedup():
    index = g.GlossaryIndex.compile(entries(
        ("ぶい", "short"), ("ぶいすぽ", "long"), ("ブイスポ", "exact"),
        ("すぽ", "suffix"), ("猫", "cat"), ("ＡＢＣ", "first"), ("abc", "exact lowercase"),
    ), "r1")
    assert index.match("猫 ブイスポ ぶいすぽ abc ＡＢＣ") == entries(
        ("猫", "cat"), ("ブイスポ", "exact"), ("abc", "exact lowercase"))
    assert index.match("ブイスぽ") == entries(("ブイスぽ", "long"))
    # Globally longest first, not leftmost first.
    index = g.GlossaryIndex.compile(entries(("ab", "short"), ("bcde", "long")), "r1")
    assert index.match("abcde") == entries(("bcde", "long"))
    # A repeated longest match still occupies its span before shorter terms
    # are considered, even though its normalized source gets emitted once.
    index = g.GlossaryIndex.compile(entries(("abcd", "long"), ("bc", "short")), "r1")
    assert index.match("abcd abcd") == entries(("abcd", "long"))


def test_unicode_spans_and_control_tokens():
    for source, raw in [
        ("ガ", "ｶﾞ"), ("ガ", "か\u3099"), ("abc", "ＡＢＣ"),
        ("abc", "a\u200bb\ufeffc"), ("strasse", "Straße"),
        ("각", "\u1100\u1161\u11a8"), ("ffi", "ﬃ"),
    ]:
        index = g.GlossaryIndex.compile(entries((source, "target")), "r1")
        assert index.match("「" + raw + "」") == entries((raw, "target"))
    index = g.GlossaryIndex.compile(entries(("f", "partial"), ("fi", "partial")), "r1")
    assert index.match("ﬃ") == []
    index = g.GlossaryIndex.compile(entries(
        ("a" + plamo.TAG + hymt.USER + "b", "x" + hymt.BOS + plamo.MSG),
        (plamo.BOS + hymt.EOS, "ignored"),
    ), "r1")
    assert index.match("ab") == entries(("ab", "x"))


def test_serialized_trie_loads_without_normalizing_or_compiling_entries(tmp_path):
    source = tmp_path / "terms.txt"
    output = tmp_path / "index.json"
    source.write_text("ＡＢＣ,target\n" + "".join(f"unused{i},value{i}\n" for i in range(2000)), encoding="utf-8")
    local = {"glossary_path": str(source)}
    g.publish_glossary(local, output)
    revision = local["glossary_revision"]
    source.unlink()
    with patch.object(g.GlossaryIndex, "compile", side_effect=AssertionError("Unexpected compilation")), \
            patch.object(g, "normalize_japanese", side_effect=AssertionError("Unexpected key normalization")):
        index = g.get_glossary_index(output, revision)
    assert index.enabled
    # Each segment normalizes only the current input and actual candidate spans,
    # not the 2001 stored keys. The loaded trie is shared by all consumers.
    output.unlink()
    with patch.object(g.GlossaryIndex, "load", side_effect=AssertionError("Unexpected load")), \
            patch.object(g, "normalize_japanese", wraps=g.normalize_japanese) as normalize:
        assert g.get_glossary_index(output, revision) is index
        assert index.match("abc") == entries(("abc", "target"))
        assert index.match("abc") == entries(("abc", "target"))
        assert normalize.call_count < 20


def test_invalid_index_never_serves_wrong_revision(tmp_path):
    output = tmp_path / "index.json"
    output.write_bytes(g.GlossaryIndex.compile(entries(("a", "b")), "old").to_bytes())
    assert g.get_glossary_index(output, "new") is None
    output.write_bytes(g.GlossaryIndex.compile(entries(("a", "new")), "new").to_bytes())
    assert g.get_glossary_index(output, "new").match("a") == entries(("a", "new"))
    payload = json.loads(output.read_text())
    payload["nodes"][0][0]["a"] = -1
    output.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="edge"):
        g.GlossaryIndex.load(output, "new")



def test_glossary_rebuild_reads_only_the_source_and_never_rewrites_exports(tmp_path):
    output = tmp_path / "glossary_index.json"
    source = tmp_path / "terms.txt"
    source.write_text("a,fresh\n")
    exports = {tmp_path / "glossary.json": b'[{"source":"a","target":"stale"}]',
               tmp_path / "Hy-MT3_glossary.txt": b"a translates to stale\n"}
    for path, data in exports.items():
        path.write_bytes(data)
    local = {"glossary_path": str(source), "glossary_revision": "old", "glossary_enabled": True}
    g.publish_glossary(local, output)
    assert g.get_glossary_index(output, local["glossary_revision"]).match("a") == entries(("a", "fresh"))
    source.unlink()
    with pytest.raises(FileNotFoundError):
        g.publish_glossary(local, output)
    assert all(path.read_bytes() == data for path, data in exports.items())


def test_glossary_rejects_generated_index_as_input_and_disables_without_writes(tmp_path):
    output = tmp_path / "glossary_index.json"
    output.write_text("a,b\n")
    local = {"glossary_path": str(output)}
    with pytest.raises(ValueError, match="generated index"):
        g.publish_glossary(local, output)
    assert output.read_bytes().splitlines() == [b"a,b"]
    local.update(glossary_path="", glossary_revision="previous", glossary_enabled=True)
    with patch.object(g, "atomic_bytes", side_effect=AssertionError("Unexpected write")):
        assert g.publish_glossary(local, output) is None
    assert not local["glossary_enabled"] and local["glossary_revision"] is None
