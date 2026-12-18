"""Persistent shared matching index and explicit update lifecycle."""
import json
from unittest.mock import patch

import pytest

from livetranslate.translation import glossary as g
from livetranslate.translation.hymt import prompt as hymt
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
    assert g.prepare_glossary_settings(local, {}, output) is None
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
    g.GlossaryIndex.compile(entries(("a", "b")), "old").save(output)
    assert not g.get_glossary_index(output, "new").enabled
    g.GlossaryIndex.compile(entries(("a", "new")), "new").save(output)
    assert g.get_glossary_index(output, "new").match("a") == entries(("a", "new"))
    payload = json.loads(output.read_text())
    payload["nodes"][0][0]["a"] = -1
    output.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="edge"):
        g.GlossaryIndex.load(output, "new")


@pytest.mark.parametrize("legacy_format", ["plamo3", "hymt3"])
def test_upgrade_uses_committed_legacy_data_not_unconfirmed_source(tmp_path, legacy_format):
    source = tmp_path / "terms.txt"
    source.write_text("a,unconfirmed\n")
    if legacy_format == "plamo3":
        (tmp_path / "glossary.json").write_text(json.dumps(entries(("a", "committed"))))
    else:
        (tmp_path / "Hy-MT3_glossary.txt").write_text("a translates to committed\n")
    previous = {"glossary_path": str(source), "glossary_prepared_path": str(source),
                "glossary_revision": "legacy", "glossary_enabled": True,
                "glossary_format": legacy_format}
    output = tmp_path / "glossary_index.json"
    local = dict(previous)
    with patch.object(g, "parse_glossary", side_effect=AssertionError("Unconfirmed source accessed")):
        assert g.prepare_glossary_settings(local, previous, output) is None
    assert local["glossary_format"] == g.INDEX_FORMAT
    assert g.GlossaryIndex.load(output, local["glossary_revision"]).match("a") == entries(("a", "committed"))

