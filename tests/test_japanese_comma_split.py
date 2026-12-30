"""Sentence, Japanese comma and question-word boundaries through the native ABI and periodic ASR worker."""
from contextlib import closing
import unittest
from unittest.mock import Mock

import numpy as np
import pytest

from livetranslate.asr.crispasr import _CaptureSession, _PeriodicRequest, _SpeechRound
from livetranslate.asr.native import ASRModel
from livetranslate.config.defaults import ASR_VAD_FRAME_SAMPLES as FRAME_SAMPLES, ASR_SAMPLE_RATE as SAMPLE_RATE


PREFIX = "これは日本語の文章を分割するための例"  # 18 characters
SUFFIX = "その後の話"  # 5 characters
AUDIO = np.ones(2 * SAMPLE_RATE, dtype=np.float32)


def native_model(segments, language="ja"):
    lib = Mock()
    lib.asr_open.return_value = 1
    lib.asr_rate.return_value = SAMPLE_RATE
    lib.asr_word_timestamps.return_value = 0
    lib.asr_transcribe.return_value = 2
    lib.asr_transcribe_lang.return_value = 2
    lib.asr_count.return_value = len(segments)
    lib.asr_text.side_effect = lambda _, s: segments[s][0].encode()
    lib.asr_n_words.side_effect = lambda _, s: len(segments[s][1])
    lib.asr_word_text.side_effect = lambda _, s, w: segments[s][1][w].encode()
    lib.asr_word_t1.side_effect = lambda _, s, w: 50 + 10 * s + 5 * w
    model = ASRModel(lib, "test.gguf", "cohere_v2", language)
    return model, lib


def check_cut(segments, expected, language="ja"):
    model, lib = native_model(segments, language)
    with closing(model):
        text, cut = model.transcribe(AUDIO, find_sentence_cut=True)
        assert text == " ".join(text.strip() for text, _ in segments if text.strip())
        lib.asr_result_free.assert_called_once_with(2)
        if expected is None:
            assert cut is None
            lib.asr_word_t1.assert_not_called()
        else:
            prefix, segment, word = expected
            assert cut == (prefix, (50 + 10 * segment + 5 * word) * 160)
            lib.asr_word_t1.assert_called_once_with(2, segment, word)


@pytest.mark.parametrize("segments,expected", [
    ((("一文目。次の文", ("一文目。", "次の文")),), ("一文目。", 0, 0)),
    ((("一文目。次の文。", ("一文目。", "次の文。")),), ("一文目。", 0, 0)),
    ((("一文目。二文目？三文目", ("一文目。", "二文目？", "三文目")),), ("一文目。二文目？", 0, 1)),
    ((("First... Next", ("First...", "Next")),), ("First...", 0, 0)),
    ((("First! Next!? ", ("First!", "Next", "!?",)),), ("First!", 0, 0)),
    ((("First! Next!? ", ("First!", "Next!?",)),), ("First!", 0, 0)),
    ((("第一句。", ("第一句。",)), ("第二句", ("第二句",))), ("第一句。", 0, 0)),
    ((("第一句。", ("第一句。",)), ("第二句！？", ("第二句", "！？")), ("?", ("?",))), ("第一句。", 0, 0)),
    ((("一文目。", ("一文目。",)),), None),
    ((("「一文目。」", ("「一文目。」",)),), None),
    ((("「一文目。次の文。」", ("「一文目。", "次の文。」")),), ("「一文目。", 0, 0)),
    ((("一文目！？", ("一文目", "！", "？")),), None),
    ((("一文目", ("一文目",)),), None),
    # No independent t1 for the internal mark when the native word contains the following speech.
    ((("一文目。次の文", ("一文目。次の文",)),), None),
    ((("一文目。次の文。", ("一文目。次の文。",)),), None),
    # Mismatching segment/word punctuation still fails closed.
    ((("First. Next?", ("First!", "Next?")),), None),
])
def test_periodic_virtual_sentence_end_selects_latest_internal_timestamp(segments, expected):
    check_cut(segments, expected)


@pytest.mark.parametrize("word", [
    "Why", "What", "Who", "Whom", "Whose", "Which", "When", "Where", "How", "Whether", "If",
])
def test_question_word_fallback_all_words_without_length_or_language_requirement(word):
    for lang in ("auto", "en", "ja", "zh"):
        check_cut([(f"A {word}", ("A", word))], ("A", 0, 0), lang)


@pytest.mark.parametrize("segments,expected", [
    ([("Why are you here", ("Why", "are", "you", "here"))], None),
    ([("  What happened", ("What", "happened"))], None),
    ([("I know why what who whom whose which when where how whether if",
       ("I", "know", "why", "what", "who", "whom", "whose", "which", "when", "where", "how", "whether", "if"))], None),
    ([("A WHY WHAT HOW IF", ("A", "WHY", "WHAT", "HOW", "IF"))], None),
    ([("A Whatever Whoever IfOnly Somewhere MyWhy", ("A", "Whatever", "Whoever", "IfOnly", "Somewhere", "MyWhy"))], None),
    ([("A If2 _How What_", ("A", "If2", "_How", "What_"))], None),
    ([("Why not How about this", ("Why", "not", "How", "about", "this"))], ("Why not", 0, 1)),
    ([("A What happened When was it How", ("A", "What", "happened", "When", "was", "it", "How"))],
     ("A What happened When was it", 0, 5)),
    ([("A What happened how", ("A", "What", "happened", "how"))], ("A", 0, 0)),
    ([("A,	  How", (" A,", "How"))], ("A,", 0, 0)),
    ([("はいWhat", ("はい", "What"))], ("はい", 0, 0)),
    ([("好　Who", ("好", " Who"))], ("好", 0, 0)),
    ([("First", ("First",)), ("", ()), ("What happened", ("What", "happened"))], ("First", 0, 0)),
    ([("First", ("First",)), ("A How", ("A", "How"))], ("First A", 1, 0)),
    ([("A  B Who", (" A", " B ", "Who"))], ("A  B", 0, 1)),
    ([("A Who", ("A Who",))], None),  # No independent word-end timestamp.
    ([("A Who", ("B", "Who"))], None),  # Transcript/word mismatch.
    ([("A Who", ("Who",))], None),
    ([("A、Who", ("A、", "Who"))], None),  # Even an ineligible Japanese comma blocks this fallback.
    ([("A Who、", ("A", "Who、"))], None),
    ([("A, Who", ("A,", "Who"))], ("A,", 0, 0)),  # Only U+3001 blocks the fallback.
    ([("A，Who", ("A，", "Who"))], ("A，", 0, 0)),
    ([("First. A Who", ("First.", "A", "Who"))], ("First.", 0, 0)),
    ([("First. A Who", ("First. A", "Who"))], ("First. A", 0, 0)),  # Sentence marker has no safe t1.
    ([("A Who B How", ("A", "Who", "B How"))], None),  # Do not retry an earlier keyword.
])
def test_question_word_fallback_boundaries(segments, expected):
    check_cut(segments, expected, "auto")


@pytest.mark.parametrize("invalid", (0, -1, 200, 201))
def test_question_word_fallback_rejects_invalid_timestamp(invalid):
    model, lib = native_model([("A Who", ("A", "Who"))])
    with closing(model):
        lib.asr_word_t1.side_effect = None
        lib.asr_word_t1.return_value = invalid
        assert model.transcribe(AUDIO, find_sentence_cut=True) == ("A Who", None)


def test_question_word_fallback_after_unusable_sentence_timestamp():
    model, lib = native_model([("First. A Who", ("First.", "A", "Who"))])
    with closing(model):
        lib.asr_word_t1.side_effect = lambda _, s, w: 0 if w == 0 else 55
        assert model.transcribe(AUDIO, find_sentence_cut=True) == ("First. A Who", ("First. A", 55 * 160))


def test_question_word_fallback_never_applies_to_final_transcription():
    model, lib = native_model([("A Who", ("A", "Who"))])
    with closing(model):
        assert model.transcribe(AUDIO) == "A Who"
        lib.asr_n_words.assert_not_called()
        lib.asr_word_t1.assert_not_called()


def test_question_word_fallback_uses_existing_periodic_history_and_audio_cut():
    model, _ = native_model([("A Who", ("A", "Who"))], "auto")
    with closing(model):
        engine = Mock()
        session = _CaptureSession(engine, 7)
        speech = _SpeechRound([np.ones(FRAME_SAMPLES, dtype=np.float32)
                               for _ in range(150)], origin=0)
        session._run_periodic_asr(model, _PeriodicRequest(speech, 100 * FRAME_SAMPLES, "periodic"), "auto")
        assert speech.next_start == SAMPLE_RATE // 2
        result = engine.on_result.call_args.args
        assert result[1] == "A Who"
        assert result[5:] == ("A", True)
        session._run_periodic_asr(model, _PeriodicRequest(speech, 150 * FRAME_SAMPLES, "silence"), "auto")
        assert speech.previous_start == 0
        assert engine.on_result.call_args.args[5:] == ("A Who", False)


class JapaneseCommaSplitTests(unittest.TestCase):
    def model(self, segments, language="ja"):
        model, lib = native_model(segments, language)
        self.addCleanup(model.close)
        return model, lib

    def test_exact_threshold_and_unicode_language_override(self):
        for lang in ("ja", "auto", "en", "zh"):
            with self.subTest(lang=lang):
                check_cut(
                    [(PREFIX + "、" + SUFFIX, (PREFIX + "、", SUFFIX))],
                    (PREFIX + "、", 0, 0), lang,
                )

    def test_explicit_ja_when_unicode_is_inconclusive(self):
        mixed = PREFIX[:-2] + "AI"
        segments = [(mixed + "、" + SUFFIX, (mixed + "、", SUFFIX))]
        check_cut(segments, (mixed + "、", 0, 0), "ja")
        check_cut(segments, None, "auto")
        check_cut(segments, None, "en")

    def test_non_japanese_unicode_override(self):
        prefix, suffix = "今天大家一起討論這個很重要的新的話題", "接下來繼續"
        segments = [(prefix + "、" + suffix, (prefix + "、", suffix))]
        check_cut(segments, None, "ja")
        check_cut(segments, None, "auto")

    def test_prefix_and_suffix_thresholds_independently(self):
        cases = [
            (PREFIX[:-1], SUFFIX),  # 17 + 5: total below 23
            (PREFIX[:-1], SUFFIX + "ね"),  # 17 + 6: total meets minimum, prefix does not
            (PREFIX + "ね", SUFFIX[:-1]),  # 19 + 4: total meets minimum, suffix does not
            (PREFIX, SUFFIX[:-1]),  # 18 + 4: total below 23
            ("「" + PREFIX[:-1] + " 」", SUFFIX + "ね"),  # punctuation/space cannot pad prefix
            (PREFIX + "ね", "「" + SUFFIX[:-1] + " 」"),  # or suffix
        ]
        for prefix, suffix in cases:
            with self.subTest(prefix=prefix, suffix=suffix):
                check_cut([(prefix + "、" + suffix, (prefix + "、", suffix))], None)

    def test_punctuation_and_unicode_whitespace_are_not_counted(self):
        prefix = "「" + PREFIX[:8] + "　" + PREFIX[8:] + "」"
        suffix = "（" + SUFFIX[:2] + "\t" + SUFFIX[2:] + "）。"
        check_cut([(prefix + "、 " + suffix, (prefix + "、", suffix))],
                  (prefix + "、", 0, 0))

    def test_only_japanese_comma(self):
        for mark in (",", "，", "；", "："):
            check_cut([(PREFIX + mark + SUFFIX, (PREFIX + mark, SUFFIX))], None)

    def test_latest_eligible_comma(self):
        mid = "さらに"
        text = PREFIX + "、" + mid + "、" + SUFFIX
        check_cut([(text, (PREFIX + "、", mid + "、", SUFFIX))],
                  (PREFIX + "、" + mid + "、", 0, 1))
        # A trailing short clause (or a terminal comma) must not hide an earlier eligible comma.
        short_tail = SUFFIX[:2]
        text = PREFIX + "、" + SUFFIX + "、" + short_tail + "、"
        check_cut([(text, (PREFIX + "、", SUFFIX + "、", short_tail + "、"))],
                  (PREFIX + "、", 0, 0))

    def test_comma_in_later_native_segment(self):
        first, middle = PREFIX[:8], PREFIX[8:]
        check_cut([(first, (first,)), (middle + "、" + SUFFIX, (middle + "、", SUFFIX))],
                  (first + " " + middle + "、", 1, 0))

    def test_sentence_end_has_priority_and_comma_is_fallback(self):
        for mark in ("。", "!", "！", "?", "？", "."):
            text = "序文" + mark + PREFIX + "、" + SUFFIX
            with self.subTest(mark=mark):
                check_cut([(text, ("序文" + mark, PREFIX + "、", SUFFIX))],
                          ("序文" + mark, 0, 0))
        # The sentence marker has no independent t1, but the later comma does.
        check_cut([("序文。" + PREFIX + "、" + SUFFIX,
                    ("序文。" + PREFIX + "、", SUFFIX))],
                  ("序文。" + PREFIX + "、", 0, 0))

    def test_unsafe_timestamp_is_not_used(self):
        text = PREFIX + "、" + SUFFIX
        check_cut([(text, (text,))], None)  # Native word spans following speech.
        check_cut([(text, (PREFIX, SUFFIX))], None)  # No matching native comma.
        for mark, invalid in (("、", 0), ("、", -1), ("、", 200), ("、", 201), ("。", 200)):
            text = PREFIX + mark + SUFFIX
            model, lib = self.model([(text, (PREFIX + mark, SUFFIX))])
            lib.asr_word_t1.side_effect = None
            lib.asr_word_t1.return_value = invalid
            self.assertEqual(model.transcribe(AUDIO, find_sentence_cut=True), (text, None))

    def test_final_transcription_never_applies_fallback(self):
        text = PREFIX + "、" + SUFFIX
        model, lib = self.model([(text, (PREFIX + "、", SUFFIX))])
        self.assertEqual(model.transcribe(AUDIO), text)
        lib.asr_word_t1.assert_not_called()
        lib.asr_n_words.assert_not_called()

    def test_periodic_worker_uses_existing_deferred_history_and_pcm_replay(self):
        text = PREFIX + "、" + SUFFIX
        for next_reason in ("periodic", "silence", "max speech"):
            with self.subTest(reason=next_reason):
                model, _ = self.model([(text, (PREFIX + "、", SUFFIX))], "auto")
                engine = Mock()
                session = _CaptureSession(engine, 7)
                speech = _SpeechRound([np.ones(FRAME_SAMPLES, dtype=np.float32)
                                       for _ in range(150)], origin=0)
                session._run_periodic_asr(model, _PeriodicRequest(speech, 100 * FRAME_SAMPLES, "periodic"), "auto")
                self.assertEqual(speech.next_start, SAMPLE_RATE // 2)
                first = engine.on_result.call_args.args
                self.assertEqual(first[1], text)  # Translate the full hypothesis.
                self.assertEqual(first[5:], (PREFIX + "、", True))  # Existing deferred prefix.
                engine.on_trigger.assert_called_once_with(7, "periodic")

                # The unchanged worker replays the previous ASR window for silence,
                # and advances to the cut for other triggers.
                session._run_periodic_asr(model, _PeriodicRequest(speech, 150 * FRAME_SAMPLES, next_reason), "auto")
                self.assertEqual(speech.previous_start, 0 if next_reason == "silence" else SAMPLE_RATE // 2)
                second = engine.on_result.call_args.args
                if next_reason != "periodic":
                    self.assertEqual(second[5:], (text, False))
                else:
                    self.assertEqual(second[5:], (PREFIX + "、", True))
                engine.on_trigger.assert_called_with(7, next_reason)


if __name__ == "__main__":
    unittest.main()
