## 1. Where the language comes from

| Stage | Input and decision | Effect |
|---|---|---|
| Native recognition | The ASR worker sets `model.language` for that request. `auto` calls `asr_transcribe` without a language argument. Other codes call `asr_transcribe_lang`. | The result callback carries the request code. This path does not extract a detected language from native result metadata. |
| Periodic preview only | If no usable sentence cut exists and a sufficiently long transcription contains `、`, the native wrapper evaluates the entire window's text. | The effective code must be `ja` to try a comma cut. Neither sentence-mark cuts nor question-word fallback cuts (which require no `、`) have a language gate. |
| All accepted results | The controller computes the override again on the entire stripped result after filtering. | Controls the displayed source label, translation source, same-language bypass and extra caption handling. It never re-decodes the audio or changes the next request's language setting. |

Sources — [livetranslate/config/languages.py · L4–20](../livetranslate/config/languages.py#L4-L20) · [livetranslate/asr/crispasr.py · L62–95](../livetranslate/asr/crispasr.py#L62-L95) · [livetranslate/asr/crispasr.py · L543–565](../livetranslate/asr/crispasr.py#L543-L565) · [livetranslate/asr/crispasr.py · L680–701](../livetranslate/asr/crispasr.py#L680-L701) · [livetranslate/asr/native.py · L71–89](../livetranslate/asr/native.py#L71-L89) · [livetranslate/asr/native.py · L314–347](../livetranslate/asr/native.py#L314-L347) · [livetranslate/pipeline/controller.py · L542–575](../livetranslate/pipeline/controller.py#L542-L575) · [livetranslate/pipeline/controller.py · L598–608](../livetranslate/pipeline/controller.py#L598-L608)

### 1.1 Matching and filtering

The native wrapper strips each decoded segment and joins nonempty parts with a single ASCII space. The controller strips outer whitespace. For classification, `language_content` removes every character for which `isspace()` is true or whose Unicode general category starts with `P`. It retains digits, symbols, emoji, combining marks and format characters. It does no case folding, width conversion, NFC or NFKC normalization. Lengths count Python string code points after filtering.

The controller rejects a result before assigning a message ID if any of these conditions holds.

1. The stripped original contains no `isalnum()` character.
2. The filtered content exactly matches a case-sensitive entry in `ASR_IGNORED_TEXTS`.
3. The filtered content has exactly one distinct character, including a single character or repeats such as `哈哈哈！`.

A rejected result creates no translation, subtitle or history entry of its own. A trigger can still resolve the preceding preview's history. A native split already made before filtering remains in effect.

[livetranslate/pipeline/controller.py · L551–559](../livetranslate/pipeline/controller.py#L551-L559)

```python
        content = language_content(original_text)
        # One non-punctuation character or repetitions of that same character.
        if content in ASR_IGNORED_TEXTS or len(set(content)) == 1:
            return

        detected = detect_source_language(content)
        if detected is not None and detected != source_lang:
            log.info("ASR source language override: %s -> %s", source_lang, detected)
            source_lang = detected
```

### 1.2 Exact detector rules

All ranges are inclusive hexadecimal Unicode code points. The detector collects all matching codes, returns the sole match, and returns `None` for empty content, zero matches or multiple matches. Both call sites effectively use `detected or request_language`. A unique match can override a manually selected language, including Haas's `ja`.

| Code | Required evidence in filtered content |
|---|---|
| `zh` | Entirely Han in U+4E00–9FFF or U+F900–FAFF + 0-9. No simplified/traditional distinction. |
| `ja` | Entirely the Han ranges above or kana ranges U+3040–309F, U+30A0–30FF, U+FF66–FF9F + 0-9. At least one character in a kana range must have a category starting with `L`. |
| `ko` | Entirely U+1100–11FF, U+3130–318F or U+AC00–D7AF + 0-9. |
| `ar` | Entirely U+0600–06FF + 0-9. |
| `el` | Entirely U+0370–03FF + 0-9. |


[livetranslate/asr/language_detection.py · L35–40](../livetranslate/asr/language_detection.py#L35-L40)

```python
    matches = [lang for lang, pattern in _FULL_MATCHES if pattern.fullmatch(content)]
    if _JAPANESE.fullmatch(content) and any(
            _KANA_CHAR.fullmatch(c) and unicodedata.category(c).startswith("L")
            for c in content):
        matches.append("ja")
    return matches[0] if len(matches) == 1 else None
```

These are literal ranges. For example, Han Extension A falls outside the Han test. ASCII digits are allowed alongside each supported script; digits alone produce multiple matches and therefore no override. There are no separate Polish, Vietnamese or English detection rules.

| Input | Detector | Consequence |
|---|---|---|
| `「今日は、晴れ！」` | `ja` | Punctuation drops out for matching. The submitted text keeps it. |
| `大丈夫。` | `zh` | Pure Han overrides even a Japanese request. |
| `今日は2026年` | `ja` | ASCII digits are permitted alongside kana and Han. |
| `東京2026` | `zh` | Han with ASCII digits and no kana. |
| `今日は☀`, `今日はOK` | `None` | Retain the configured code, including `auto`. |
| `Łódź東京`, `bạn Łódź` | `None` | No supported full-script match. |
| `123` | `None` | Ambiguous across several script rules. |
| `Hello world` | `None` | No default English inference. |

Sources — [livetranslate/asr/language_detection.py · L7–40](../livetranslate/asr/language_detection.py#L7-L40) · [livetranslate/config/defaults.py · L22–25](../livetranslate/config/defaults.py#L22-L25) · [livetranslate/pipeline/controller.py · L542–575](../livetranslate/pipeline/controller.py#L542-L575)

## 2. Audio boundaries and trigger priority

Periodic ASR defaults to enabled. The selected mode determines which timing settings apply. Both modes use one Silero + Euphon probability per 320-sample frame at 16 kHz.

| Parameter | Periodic | Non-periodic |
|---|---:|---:|
| Frame duration | 20 ms | 20 ms |
| Start / negative threshold | 0.50 / 0.35 | 0.50 / 0.35 |
| Minimum speech | 320 ms | 320 ms |
| Minimum silence | 1,000 ms | 250 ms |
| Max speech | 10 s | 5 s |
| First preview | Fixed at 2,000 ms from round start | None |
| Subsequent interval | Default 2,000 ms | None |

Periodic settings replace the base Max speech and silence values and add the interval. The interval must be a positive multiple of 20 ms at most half of Max speech, rounded down to the frame grid. The allowed Max speech range is 0.04–3,600 s in Periodic and 0.02–3,600 s otherwise. A short Max speech can end the round before the first preview. Changing the interval does not move the initial 2 s trigger.

### 2.1 One VAD frame, in execution order

1. Advance the capture clock by 320 samples. At probability ≥ start threshold, open speech if idle, including up to one preceding frame without crossing the last endpoint. Clear any pending silence. Append active speech frames, including silence under observation.
2. **Confirmed silence wins.** Below the negative threshold, save the end of the first low frame as the candidate. Confirm on a low frame once elapsed time from the candidate reaches minimum silence. The middle band preserves the candidate, and only a return to the start threshold cancels it. The minimum speech check uses candidate minus round start, excluding confirmation delay. A short round closes without an endpoint job. A valid Periodic endpoint includes audio through confirmation. Non-periodic PCM ends at the candidate. At 250 ms the first eligible check on an uninterrupted 20 ms grid is 260 ms after the candidate.
3. **Max speech comes next.** For an active Periodic round compare current capture sample against `round_origin + next_start + max_speech_samples`. Before a split, `next_start = 0`. The minimum speech check still measures from the round origin. A forced Periodic endpoint closes the round and clears pending silence. Non-periodic mode emits accumulated PCM if long enough, advances its start to the current sample and preserves activity and pending silence.
4. **Preview comes last.** Only if the round remains active and Max speech did not fire, enqueue a preview when elapsed samples reach the next deadline. A pending silence does not suspend previews. No separate minimum speech test appears in this branch.

[livetranslate/asr/crispasr.py · L207–225](../livetranslate/asr/crispasr.py#L207-L225)

```python
            if self.pending_end_sample is None:
                # Requested endpoint: END of the first low-probability frame.
                self.pending_end_sample = self.current_sample
            if self.current_sample - self.pending_end_sample >= self.min_silence_samples:
                # A forced cut may have already submitted the pending endpoint.
                # Never emit empty audio, replay audio or move the boundary back.
                length = self.pending_end_sample - self.start_sample
                # Measure the endpoint interval, not the later confirmation
                # time. Discard short segments before they reach the ASR queue.
                if length > 0 and length >= self.min_speech_samples:
                    if self.periodic_asr:
                        # The confirmation frame is the ASR trigger and PCM end.
                        result = self._periodic_request("silence")
                    else:
                        result = self._concatenate(self.frames[:length // FRAME_SAMPLES])
                end_sample = self.current_sample if self.periodic_asr else self.pending_end_sample
                self.last_end_sample = max(self.last_end_sample, end_sample)
                self.start_sample = self.pending_end_sample = None
                self._clear_frames()
```

[livetranslate/asr/crispasr.py · L230–238](../livetranslate/asr/crispasr.py#L230-L238)

```python
        max_start = self.start_sample
        if self.periodic_asr and self._speech is not None:
            max_start += self._speech.next_start
        if self.in_speech and self.current_sample - max_start >= self.max_speech_samples:
            # Apply the same minimum to forced segments, including when
            # Max speech was configured below the minimum speech duration.
            if self.current_sample - self.start_sample >= self.min_speech_samples:
                result = (self._periodic_request("max speech") if self.periodic_asr
                          else self._concatenate(self.frames))
```

[livetranslate/asr/crispasr.py · L248–255](../livetranslate/asr/crispasr.py#L248-L255)

```python
        elif self.periodic_asr and self.in_speech:
            elapsed = self.current_sample - self.start_sample
            # Deadlines use the shared 20 ms grid. A hot interval change can
            # make one overdue; emit once, then preserve the sample cadence.
            if elapsed >= self._next_periodic:
                result = self._periodic_request("periodic")
                self._last_periodic = elapsed
                self._next_periodic += self._periodic_interval_samples
```

A live interval change after a preview schedules the later of the last trigger plus the new interval and the next frame. No missed slots are replayed. The VAD worker delays a mode change while an active round has buffered frames. Stopping drains emitted work without manufacturing silence or a final unconfirmed endpoint.

Sources — [livetranslate/config/defaults.py · L16–20](../livetranslate/config/defaults.py#L16-L20) · [livetranslate/config/defaults.py · L112–128](../livetranslate/config/defaults.py#L112-L128) · [livetranslate/asr/local_settings.py · L19–27](../livetranslate/asr/local_settings.py#L19-L27) · [livetranslate/asr/crispasr.py · L62–95](../livetranslate/asr/crispasr.py#L62-L95) · [livetranslate/asr/crispasr.py · L108–257](../livetranslate/asr/crispasr.py#L108-L257) · [livetranslate/asr/crispasr.py · L644–709](../livetranslate/asr/crispasr.py#L644-L709) · [livetranslate/asr/native.py · L269–285](../livetranslate/asr/native.py#L269-L285)

## 3. How a preview selects one split

Only a non-final Periodic request calls `transcribe(..., find_sentence_cut=True)`. The wrapper switches native word timestamps on for this path and off when returning to ordinary transcription. Failure to configure timestamps raises an error. Missing or unusable boundary evidence during matching normally yields no cut.

The priority is strict and a preview can return at most one cut:

1. Try the latest internal sentence-ending mark, treating the text's end as a virtual sentence end even if there is no terminal punctuation.
2. Only if that attempt returns no usable cut, including a timestamp-matching failure, examine whether the full joined text contains `、`.
   - With `、`: try the existing Japanese comma fallback (§3.2).
   - Without `、`: try the question-word fallback (§3.3), without a language or length gate.
3. If the selected fallback fails, return no cut and leave the next start unchanged. The two fallback branches are mutually exclusive.

[livetranslate/asr/native.py · L334–347](../livetranslate/asr/native.py#L334-L347)

```python
            # Ignore all terminal marks, including runs spanning multiple segments.
            tail = _sentence_tail_start(text)
            cut = None
            if _SENTENCE_END.search(text, 0, tail):
                terminal = len(_SENTENCE_END.findall(text, tail))
                cut = self._punctuation_cut(result, parts, len(audio), _SENTENCE_END, terminal)
            if cut is None:
                if "、" in text:
                    skip = _japanese_comma_skip(text, self.language)
                    if skip is not None:
                        cut = self._punctuation_cut(result, parts, len(audio), _JA_COMMA, skip)
                else:
                    cut = self._question_word_cut(result, parts, text, len(audio))
            return text, cut
```

### 3.1 First choice — latest internal sentence mark

- The expression `\.+|[。！？!?]` treats a run of ASCII periods as one match. Each other listed character is one match. A single Unicode ellipsis `…`, fullwidth period `．`, colon, semicolon and commas are outside this set.
- Scan backwards over whitespace, the six sentence-ending characters, ASCII single/double quotes, and Unicode closing or final punctuation categories `Pe` and `Pf`. This whole tail is terminal. A final mark inside closing quotes is still terminal.
- If an internal match exists, count terminal matches to skip, then try the newest internal match. There is no minimum character count, language condition, abbreviation test or decimal exception. A decimal point can become a candidate, subject to word-level validation.
[livetranslate/asr/native.py · L49–68](../livetranslate/asr/native.py#L49-L68)

```python
def _sentence_tail_start(text):
    """Start of terminal sentence marks, whitespace and closing delimiters."""
    end = len(text)
    while end:
        char = text[end - 1]
        # A final quote/bracket is not spoken content; a sentence mark just
        # inside it is still terminal. These delimiters are not cut markers.
        if (char.isspace() or char in _SENTENCE_END_CHARS or char in ("'", '"')
                or unicodedata.category(char) in ("Pe", "Pf")):
            end -= 1
        else:
            break
    return end


def sentence_end_count(text):
    """Count internal markers plus one virtual end for nonempty ASR text."""
    if not text.strip():
        return 0
    return len(_SENTENCE_END.findall(text, 0, _sentence_tail_start(text))) + 1
```

[livetranslate/asr/native.py · L39–43](../livetranslate/asr/native.py#L39-L43)

```python
_SENTENCE_END = re.compile(r"\.+|[。！？!?]")
_SENTENCE_END_CHARS = ".。！？!?"
_JA_COMMA = re.compile("、")
_JA_COMMA_MIN_PREFIX = 18
_JA_COMMA_MIN_SUFFIX = 5
```

- The diagnostic count is zero for blank text, otherwise internal matches plus one virtual end. The virtual end has no timestamp. A count of two does not guarantee a split, and a count of one still allows the applicable fallback. A question-word candidate does not increase this punctuation-based count.

| Recognized text | Diagnostic count | Sentence candidate before timestamp validation |
|---|---:|---|
| `終わり！？』` | 1 | None |
| `A. B? C!` | 3 | After `B?` |
| `A... B` | 2 | After the entire period run |
| `A… B` | 1 | None |
| `A!? B` | 3 | After `?` |

### 3.2 Fallback — Japanese comma with 18 + 5 protection

This branch runs only if no sentence cut was returned (including an unsuccessful timestamp match) **and** the full joined text contains `、`. A usable sentence cut wins even when a later comma or question word would qualify.

1. Require the exact character `、` (U+3001). Neither `,` nor `，` qualifies.
2. Require at least 23 filtered code points in the entire window and an effective source of `ja`. A mixed window with no detection inherits the request language. A pure-Han match switches to `zh`.
3. Walk commas right to left, accumulating filtered content after each candidate across all later clauses. The first eligible position has **at least 18 before it and at least 5 after it**. Stop once the prefix is shorter than 18. The returned skip count tells the timestamp matcher how many later commas to pass.
4. Validate that selected comma against native words. A failure here ends the attempt. The code does not retry an earlier length-qualified comma or try the question-word fallback. The presence of even one `、` blocks that fallback, regardless of language, length, position or timestamp validity.

| Filtered clause lengths, separated by `、` | Selected boundary assuming Japanese and valid timing |
|---|---|
| 18 / 5 | First comma, exactly at both limits |
| 17 / 6 | None, despite 23 total |
| 19 / 4 | None, despite 23 total |
| 18 / 3 / 2 | First comma, with five characters across the two trailing clauses |
| 18 / 6 / 5 | Second comma, with 24 characters before it |

[livetranslate/asr/native.py · L71–89](../livetranslate/asr/native.py#L71-L89)

```python
def _japanese_comma_skip(text, source_lang):
    """Count commas after the latest length-qualified Japanese comma, or None."""
    if "、" not in text:
        return None
    content = language_content(text)
    total = len(content)
    if total < _JA_COMMA_MIN_PREFIX + _JA_COMMA_MIN_SUFFIX:
        return None
    # Match the pipeline's Unicode override, even for a manually selected language.
    if (detect_source_language(content) or source_lang) != "ja":
        return None
    suffix_length = 0
    for skip, clause in enumerate(reversed(text.split("、")[1:])):
        suffix_length += len(language_content(clause))
        if total - suffix_length < _JA_COMMA_MIN_PREFIX:
            break
        if suffix_length >= _JA_COMMA_MIN_SUFFIX:
            return skip
    return None
```

The repository's exact-threshold example is `これは日本語の文章を分割するための例、その後の話`. The history prefix includes `、`. Spaces and punctuation do not increase either count. ASCII digits increase the counts without invalidating an otherwise valid Japanese match. Emoji also increase the counts but can prevent the full-script match; an inconclusive detector retains the request language.

### 3.3 Fallback — case-sensitive question words without `、`

This branch runs only when the original sentence-mark attempt returns no cut and the entire joined transcription contains no U+3001 Japanese comma (`、`). Neither an ASCII comma (`,`) nor a fullwidth comma (`，`) blocks it.

- Match one of these eleven words exactly, with case sensitivity: `Why`, `What`, `Who`, `Whom`, `Whose`, `Which`, `When`, `Where`, `How`, `Whether`, `If`.
- The regular expression uses ASCII word boundaries. The neighboring characters cannot be ASCII letters, digits or underscores. This excludes `whatever`, `Whatever`, `Whoever`, `IfOnly` and `If2`. Adjacent non-ASCII characters (including kana and Han) can form a boundary; spaces are not required.
- Use the last matching word in the whole ASR hypothesis, across native segments. Remove trailing whitespace from the text before its start. If the resulting prefix is empty, there is no cut: a word at the beginning alone does not qualify.
- The selected boundary is immediately after the last non-whitespace character before that word. Preserve that character, including punctuation, in the prefix; the question word belongs to the next audio window. No source-language test, filtered character-count threshold, or minimum suffix length applies.
- Require an independent native word-end timestamp for that precise boundary. If the latest candidate cannot be mapped safely, return no cut; do not retry an earlier keyword.

[livetranslate/asr/native.py · L44–46](../livetranslate/asr/native.py#L44-L46)

```python
_QUESTION_WORD = re.compile(
    r"\b(?:Why|What|Who|Whom|Whose|Which|When|Where|How|Whether|If)\b", re.ASCII
)
```

The table shows the selected prefix assuming usable word timestamps unless stated otherwise. The symbol `│` denotes the cut; it is not inserted into the ASR text.

| Recognized text | Cut or outcome | Rule |
|---|---|---|
| `I see What happened` | `I see │ What happened` | Question-word fallback |
| `I see What happened How did you know` | `I see What happened │ How did you know` | Latest matching word |
| `Why are you here` | None | Word at the beginning |
| `Why not How about this` | `Why not │ How about this` | Later word qualifies |
| `I know why` | None | Case-sensitive |
| `I know Whatever happened` | None | Not a complete target word |
| `A If` | `A │ If` | No length threshold |
| `はいWhat` | `はい│What` | Mixed scripts without a space |
| `A，Who` | `A，│Who` | Fullwidth comma is not U+3001 |
| `A、Who` | None | U+3001 blocks the keyword branch and the comma lacks 18 + 5 |
| `I see. What happened How did you know` | `I see. │ What happened How did you know` | **Original sentence-mark rule**, not `What` |
| Same text, but the internal period has no usable timestamp | `I see. What happened │ How did you know` | Question-word fallback, if that boundary has usable timing |

The last two rows illustrate that the absence of a final period does not bypass the original sentence rule: the end of nonempty text is already treated as a virtual sentence end. A valid internal period cut always wins over the keyword branch.

[livetranslate/asr/native.py · L351–385](../livetranslate/asr/native.py#L351-L385)

```python
    def _question_word_cut(self, result, parts, text, sample_count):
        # Use the last case-sensitive English word, including in mixed-language
        # text. Never cut at the beginning or inside a native word.
        matches = list(_QUESTION_WORD.finditer(text))
        if not matches:
            return None
        prefix = text[:matches[-1].start()].rstrip()
        if not prefix:
            return None

        remaining = len(prefix)
        for segment, part in enumerate(parts):
            if not part:
                continue
            if remaining > len(part):
                remaining -= len(part) + 1  # Space inserted between segments.
                continue

            # Match the selected segment's exact prefix against native words,
            # ignoring whitespace only. A complete word must end at the cut.
            target = "".join(part[:remaining].split())
            matched = 0
            for word in range(self.lib.asr_n_words(result, segment)):
                word_text = (self.lib.asr_word_text(result, segment, word) or b"").decode("utf-8", "replace")
                content = "".join(word_text.split())
                if not content:
                    continue
                if not target.startswith(content, matched):
                    return None
                matched += len(content)
                if matched == len(target):
                    cut = self.lib.asr_word_t1(result, segment, word) * (SAMPLE_RATE // 100)
                    return (prefix, cut) if 0 < cut < sample_count else None
            return None
        return None
```

### 3.4 Map text to PCM without estimating time from character count

For the original sentence-mark and Japanese comma branches, the punctuation matcher walks native segments and their words backwards. For the selected pattern it compares the first character of each word-level match with the corresponding segment-level matches from the right. This allows period runs of different lengths. It skips later matches and rejects an inconsistent sequence or unmatched remaining marks in a traversed segment. It stops immediately upon a safe selection.

[livetranslate/asr/native.py · L390–408](../livetranslate/asr/native.py#L390-L408)

```python
        for segment in reversed(range(len(parts))):
            marks = list(pattern.finditer(parts[segment]))
            if not marks:
                continue
            remaining = len(marks)
            for word in reversed(range(self.lib.asr_n_words(result, segment))):
                word_text = (self.lib.asr_word_text(result, segment, word) or b"").decode("utf-8", "replace")
                punct = list(pattern.finditer(word_text))
                if not punct:
                    continue
                first = remaining - len(punct)
                # A run of periods is one marker in either representation.
                if first < 0 or [mark.group()[0] for mark in marks[first:remaining]] != [
                        mark.group()[0] for mark in punct]:
                    return None
                if skip >= len(punct):
                    skip -= len(punct)
                    remaining = first
                    continue
```

The selected mark must be the last matching mark in its word and no filtered content may follow it in that word. For example, one word containing `A。B` cannot safely locate the end of `A。`. A closing quote alone after the mark can pass, but the text prefix ends at the mark itself.

[livetranslate/asr/native.py · L412–419](../livetranslate/asr/native.py#L412-L419)

```python
                if skip or language_content(word_text[punct[-1].end():]):
                    return None
                cut = self.lib.asr_word_t1(result, segment, word) * (SAMPLE_RATE // 100)
                if 0 < cut < sample_count:
                    end = marks[remaining - 1].end()
                    prefix = (*parts[:segment], parts[segment][:end])
                    return " ".join(part for part in prefix if part), cut
                return None
```

The native word end is in 10 ms units. The conversion is `cut_samples = t1 × 160`, with strict bounds `0 < cut_samples < len(pcm)`. A valid punctuation result returns the exact joined prefix through the mark and the relative sample offset. There is no proportional interpolation, search for the longest silence, or retry of an earlier sentence mark. A failed sentence attempt can still fall through to the applicable fallback.

For the question-word branch, the wrapper locates the native segment containing the last non-whitespace character of the selected prefix, accounting for the single spaces inserted between nonempty segments. It scans the native words of that segment forwards, matching the exact segment prefix with whitespace removed on both sides. Unlike Japanese comma length counting, this alignment retains punctuation, digits and all other non-whitespace characters. The word must end exactly at the target boundary. A mismatch, missing word, or native word that spans the boundary (e.g. a single native word `A Who`) prevents the cut. It uses the same strict `t1 × 160` audio offset and returns the full joined prefix before the keyword, with trailing whitespace removed. No estimated or interpolated timestamp is used.

Sources — [livetranslate/asr/native.py · L39–89](../livetranslate/asr/native.py#L39-L89) · [livetranslate/asr/native.py · L314–424](../livetranslate/asr/native.py#L314-L424) · [tests/test_japanese_comma_split.py · L35–276](../tests/test_japanese_comma_split.py#L35-L276) · [tests/test_audio_asr.py · L733–743](../tests/test_audio_asr.py#L733-L743)

## 4. What a split changes

### 4.1 Window state and clocks

Each request freezes its end offset at VAD trigger time and references a shared speech round. The ASR worker reads the start when it processes the request. Both start fields begin at zero and are relative to the round origin, including pre-roll.

| Request | PCM start | PCM end | Word-based cut search | History candidate for an accepted result |
|---|---|---|---|---|
| Preview without a cut | `next_start` | Trigger frame end | Yes | Empty string |
| Preview with a cut | `next_start` | Trigger frame end | Yes | Prefix through the selected boundary, deferred |
| Silence endpoint | `previous_start` | Silence confirmation frame end | No | Full re-decoded window |
| Max speech endpoint | `next_start` | Forced boundary | No | Full remaining window |

[livetranslate/asr/crispasr.py · L568–579](../livetranslate/asr/crispasr.py#L568-L579)

```python
        speech = request.speech
        silent_endpoint = request.reason == "silence"
        start_sample = speech.previous_start if silent_endpoint else speech.next_start
        first_frame, offset = divmod(start_sample, FRAME_SAMPLES)
        last_frame = request.end // FRAME_SAMPLES
        # The next silence endpoint may replay this window from its start.
        # Release older whole frames and retain the partial starting frame.
        del speech.frames[:first_frame - speech.discarded_frames]
        speech.discarded_frames = first_frame
        pcm = np.concatenate(speech.frames[:last_frame - speech.discarded_frames])[offset:]
        if len(pcm) != request.end - start_sample:
            raise RuntimeError("Periodic ASR PCM does not match its requested sample range")
```

The worker uses `divmod(start_sample, 320)` to preserve sub-frame offsets. A 10 ms word boundary can land halfway into a VAD frame. Older whole frames are discarded, and the retained PCM length must equal `request.end - start_sample`.

Every completed window stores its actual start in `previous_start`. A preview cut also sets `next_start = start_sample + cut_samples`. Without a cut, later previews can decode the same start with a longer end. Silence replays only from the last window's start, which can differ from both zero and the latest cut.

[livetranslate/asr/crispasr.py · L596–606](../livetranslate/asr/crispasr.py#L596-L606)

```python
        history_text = ""
        speech.previous_start = start_sample
        defer_history = False
        if request.final:
            history_text = text
            decision = "submit entire result to history" if text else "empty result"
        elif cut is not None:
            history_text, cut_samples = cut
            next_start = start_sample + cut_samples
            speech.next_start = next_start
            defer_history = bool(text and history_text)
```

**Max speech resets at the audio boundary.** The VAD worker uses the latest published offset. It does not restart the preview schedule, reset a pending silence or create a new round on any preview split. A delayed ASR result cannot retract an endpoint already emitted by VAD. A closed round's state belongs to that round alone.

### 4.2 Worked timeline

Assume continuous speech, the default schedule, prompt ASR completion and valid word timestamps. Times are seconds from the round origin. The two final rows are alternative continuations.

| Event | PCM window | Relative cut | Stored previous / next start | History action |
|---|---|---|---|---|
| Preview at 2.00 | [0, 2.00) | 1.21 | 0 / 1.21 | Defer prefix A |
| Preview at 4.00 | [1.21, 4.00) | 1.89 | 1.21 / 3.10 | Commit A, defer B |
| If silence confirms at 5.50 | [1.21, 5.50) | None | Round ends | Discard pending B and use the full replay result |
| If speech continues to 6.00 | [3.10, 6.00) | None | 3.10 / 3.10 | Commit B, defer nothing |

The second split moves the Max speech deadline to 13.10 s if no further cut occurs. Preview deadlines remain 6, 8, 10 and 12 s. If Max speech fires at 13.10 s, the final input begins at 3.10 s. A silence endpoint after the no-cut 6 s preview would also start at 3.10 s.

### 4.3 Translation, captions and deferred history

The worker sends a trigger before inference, even if the eventual result is empty. The controller forwards current-generation triggers and accepted results to the translation FIFO. The current job uses the full recognized text. Only the history argument carries the prefix. A preview's full source language also governs that job, without a separate classification of the prefix.

On the next trigger, the FIFO records a pending prefix only if the generation matches, the translator object is still current and the reason is anything except `silence`. It then clears the pending slot. This resolves a prefix before translating the next window. A silence trigger discards the pending prefix even if its replay later yields empty or filtered text. A queue stop does not independently flush a pending prefix.

[livetranslate/pipeline/controller.py · L423–433](../livetranslate/pipeline/controller.py#L423-L433)

```python
    def _translation_loop(self):
        # Triggers share the FIFO so the prefix decision follows all translations
        # of its own window and precedes every translation of the next window.
        pending = None
        while (job := self._translation_queue.get()) is not None:
            if isinstance(job, _ASRTrigger):
                if (pending and pending.generation == job.generation and job.reason != "silence"
                        and pending.translator is self._translator):
                    self._record_source(pending.translator, pending.msg_id, pending.text)
                pending = None
                continue
```

The managed local gateway records source via `record_source`. API history uses `remember_source` when context turns are enabled. Periodic API calls disable automatic remembering and use the explicit history candidate. The controller can still record an endpoint source after a same-language bypass because history handling follows caption publication.

For logs, the Periodic worker reports the request language, round-relative times, PCM count, queue wait and decision. The later controller log can show a different effective source. The phrase `punctuation marks incl. virtual end` refers to the diagnostic count in §3.1. A keyword cut uses the existing generic successful-cut decision (no dedicated keyword-fallback log label) and does not change that count.

## 5. Unicode handling in non-periodic ASR

**The override is already active for non-periodic results.** Its scope is the recognized text of one emitted VAD segment. The detector has no access to the audio, earlier history, later words, or the speaker's language. Its output cannot change the boundaries of that segment.

1. The VAD worker emits a PCM array on confirmed silence or Max speech. The ASR worker triggers `segment`, sets the request language and calls ordinary transcription. No preview, word cut, Japanese comma fallback, question-word fallback, replay or deferred prefix is involved.
2. A nonempty result reaches the same controller filter and Unicode override as a Periodic result. The callback defaults to `history_text=None` and no deferral. The language of the next segment is evaluated independently.
3. Matching the effective source to the primary target bypasses the entire translation job, including extra translation targets. Equality counts, and source `zh` also matches either `zh-hans` or `zh-hant`. With the default hide setting, the controller adds the recognition row and clears its translation but does not publish a new caption. With hiding disabled and caption targets available, it publishes the original only.
4. When the primary target differs, the effective source is passed to translation. Matching extra caption languages can use the original directly. The managed local path explicitly records the full accepted source after publication, including on a bypass. The non-periodic API path relies on a successful nonempty translation to remember the source, so a bypass leaves no automatic API history entry.

[livetranslate/asr/crispasr.py · L548–563](../livetranslate/asr/crispasr.py#L548-L563)

```python
            pcm, language = item
            # The language is a per-inference argument, not a model-load option.
            model.language = language
            if isinstance(pcm, _PeriodicRequest):
                self._run_periodic_asr(model, pcm, language)
                continue
            if not self._trigger("segment"):
                break
            started_at = time.perf_counter()
            text = model.transcribe(pcm).strip()
            elapsed = (time.perf_counter() - started_at) * 1000
            if self.cancelled.is_set():
                continue
            if text:
                self.engine.on_result(self.generation, text, elapsed, language,
                                      len(pcm) * 1000 / SAMPLE_RATE)
```

[livetranslate/pipeline/controller.py · L325–332](../livetranslate/pipeline/controller.py#L325-L332)

```python
        if same_translation_language(source_lang, target_lang):
            log.info("Same language (%s), no translation", source_lang)
            if self._display:
                self._display.update_translation(msg_id, "", 0)
            self._publish_stats()
            if not hide_same_language_subtitles and targets is not None:
                self._display.update_text(text, {}, msg_id=msg_id, original_only=True)
            return
```

[livetranslate/pipeline/controller.py · L400–410](../livetranslate/pipeline/controller.py#L400-L410)

```python
            shared = translator.uses_local_gateway
            self._publish_translation(msg_id, text, source_lang, translator, target_lang,
                                      remember=shared or history_text is None,
                                      hide_same_language_subtitles=hide_same_language_subtitles)
            # Non-periodic API requests remember successful translations themselves.
            # Periodic previews use "", while endpoints supply the full result.
            source = text if shared and history_text is None else history_text
            if source:
                if defer_generation is not None:
                    return _DeferredSource(defer_generation, translator, msg_id, source)
                self._record_source(translator, msg_id, source)
```

### 5.1 Observed behavior with Japanese input and a Traditional Chinese target

The following probe was rerun on the updated source using the repository's pipeline fixture, a mock local translator, source `ja`, primary target `zh-hant`, extra caption targets and default same-language hiding. It supplied whole results to `_process_segment_text` with the non-periodic defaults and drained the queues. Counts refer to controller calls, without a live gateway or display.

| Result | Effective source | Primary translate calls | Caption update calls | Local source record calls |
|---|---|---:|---:|---:|
| `大丈夫。` | `zh` | 0 | 0 | 1 |
| `日本語。` | `zh` | 0 | 0 | 1 |
| `大丈夫です。` | `ja` | 1 | 1 | 1 |
| `東京2026` | `zh` | 0 | 0 | 1 |
| `今日はOK` | `ja` inherited | 1 | 1 | 1 |
| `Łódź東京` | `ja` inherited | 1 | 1 | 1 |
| `...` | Filtered | 0 | 0 | 0 |

### 5.2 What the segment boundary changes

For the same spoken exchange, a standalone `大丈夫。` matches the Han-only rule. A single result containing `大丈夫。行けます。` includes kana and matches Japanese. If these arrive as two non-periodic segments, the second result does not revise the first. A Periodic preview can instead receive a larger window containing both clauses if its start has not advanced. The same detector then sees different evidence.

A retained `ja` for mixed text such as `今日はOK` comes from the request setting. The identical text under `auto` remains `auto` at the controller. Conversely, a unique supported full-script match can override either configuration. These outcomes describe text routing only. The tests do not establish a language-identification accuracy rate or a real-audio omission rate.

Additional sources — [livetranslate/config/languages.py · L66–69](../livetranslate/config/languages.py#L66-L69) · [livetranslate/translation/translator.py · L416–419](../livetranslate/translation/translator.py#L416-L419) · [livetranslate/translation/translator.py · L458–494](../livetranslate/translation/translator.py#L458-L494)

## 6. Verification

Executed from the extracted project root with Python and the repository's mocked audio/native interfaces.

```bash
python -m pytest -q tests/test_pipeline.py tests/test_audio_asr.py tests/test_japanese_comma_split.py
```

Result for the updated implementation — **157 tests passed, 3 failed, 19 subtests passed, 2 deprecation warnings**. All three failures are existing language-detector expectations, reproduced against the original source: `Xin chào bạn!` (expected `vi`, now no match), `Dzień dobry!` (expected `pl`, now no match), and `今日は2026年` (expected no match, now `ja`). These tests and the detector itself were not changed by the question-word update.

The focused boundary suite (`python -m pytest -q tests/test_japanese_comma_split.py tests/test_audio_asr.py`) passed all **115 tests** and 19 subtests. The new cases cover all eleven keywords, case and ASCII word boundaries, mixed scripts, latest candidate selection, the U+3001 exclusion, sentence-mark priority, unusable timestamps, native word alignment, final transcription and periodic history/replay behavior. The full Python suite reported **424 passed, 3 failed**, with the same three pre-existing detector failures.

The warnings concerned a pytest plugin and locale handling. The controller probe in §5.1 was separate. No Windows audio capture, model inference, GPU benchmark or live translation service was used.

- [Sentence, Japanese comma and question-word boundary tests](../tests/test_japanese_comma_split.py#L35-L276)
- [Question-word fallback regression tests](../tests/test_japanese_comma_split.py#L74-L153)
- [Max speech, silence replay and interval tests](../tests/test_audio_asr.py#L360-L476)
- [Deferred history tests](../tests/test_pipeline.py#L218-L286)
- [Language detection and translation routing tests](../tests/test_pipeline.py#L544-L611)
