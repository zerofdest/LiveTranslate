# PLaMo 3 Translate 2B: Comparing Four History Context Formats for Japanese-to-Traditional Chinese Translation

**English (Main)** | [日本語](./plamo_history_strategies.ja.md) | [简体中文](./plamo_history_strategies.zh.md) | [繁體中文](./plamo_history_strategies.zh-TW.md)

This experiment compares the effects of four PFML3 history context formats on translation quality, semantic fidelity, and inference latency in segment-by-segment translation of real-time ASR subtitles. The model is `plamo-3-translate-2b-Q4_K_M.gguf`, with a history window of up to three segments. Different history window lengths are not compared.

## 1. Summary of Findings

- All three history context formats achieve higher corpus-wide chrF scores than the Baseline without history. Bilingual context achieves the highest textual similarity, but leads Source only by just 0.100 chrF points.
- In the direct semantic comparison between Source only and Translation history, the two modes achieve 21 and 18 wins respectively, with 201 ties or inconclusive cases. This is insufficient to establish a significant semantic quality advantage for either mode.
- Source only is more faithful to the current source text in some cases and does not directly feed back previous mistranslations. Translation history has unique successes in recovering proper nouns split across ASR segments, completing short utterances, and maintaining terminology, but it may also propagate errors or overlook changes in the current segment's meaning.
- Considering both the semantic analysis and serial inference latency, Source only is the more reasonable default. In terms of translation quality alone, however, the two should still be considered close. The lead of Bilingual context in textual metrics does not imply superior semantic accuracy.

## 2. Test Data and Files
```
└── history_context/
    ├── plamo_history_context_bench.py
    ├── history_context.ja.txt
    ├── history_context.zh-TW.txt
    └── results_4history_patterms/
        ├── summary.json
        ├── source_only_vs_history_semantic_240.csv
        └── results.csv
```
| File | Purpose |
| --- | --- |
| [plamo_history_context_bench.py](./history_context/plamo_history_context_bench.py) | Inference, history management, and result export script for the four PFML3 formats |
| [history_context.ja.txt](./history_context/history_context.ja.txt) | Original Japanese ASR segments |
| [history_context.zh-TW.txt](./history_context/history_context.zh-TW.txt) | Traditional Chinese (Taiwan) reference translations |
| [summary.json](./history_context/results_4history_strategies_vs/summary.json) | Inference performance and execution status statistics |
| [results.csv](./history_context/results_4history_strategies_vs/results.csv) | Translation and inference records for each segment and mode |
| [source_only_vs_history_semantic_240.csv](./history_context/results_4history_strategies_vs/source_only_vs_history_semantic_240.csv) | Direct semantic comparisons and judgment rationales for 240 segments |

The corpus contains 1,679 non-empty ASR segments covering livestream conversations, games, colloquial ellipsis, proper nouns, and sentences split by ASR. The script reads the source text in UTF-8 (with an optional BOM), skips blank lines, retains the original `line_no`, and assigns each valid segment a `segment_id` starting from 1. Accordingly, the examples below use `segment_id`, not physical line numbers.

Reference translations are used only for post-hoc evaluation and are not included in the inference prompts of any of the four modes. History context contains only material preceding the current segment, without subsequent source text or translations. This is causal, segment-by-segment translation rather than full-document translation.

## 3. Methodology

### 3.1 Model and Inference Settings

| Parameter | Setting |
| --- | --- |
| Model | `plamo-3-translate-2b-Q4_K_M.gguf` |
| Inference engine | `llama-server` (llama.cpp) |
| Language | `ja` → `zh-hant` |
| Context size | 768 tokens |
| Max generation | 384 tokens |
| History | Up to 3 preceding non-empty segments |
| History policy | `matched` (default) |
| Temperature / seed | 0 / 42 |
| GPU layers / parallel | 99 / 1 (command-line settings; the actual number of GPU-offloaded layers was not independently verified) |
| Prompt cache / cache RAM | `cache_prompt: false` / `--cache-ram 0` |
| Context shift | Disabled (`--no-context-shift`) |
| Streaming | Disabled (`stream: false`) |
| Stop sequences | `<\|plamo:tag\|>`, `<\|plamo:bos\|>` |
| API | `/tokenize`, `/completion` |

The script starts the local server, waits for a successful `/health` response, verifies that the five PFML3 control markers each resolve to a distinct single token, and then performs one warm-up. The benchmark uses serial inference, with all modes sharing the same server, model, and generation parameters. Baseline always runs first for each segment, while the order of the remaining three modes is deterministically shuffled using `seed:segment_id`; the order of all four modes is therefore not fully randomized.

### 3.2 Four PFML3 Prompt Formats

Below, `J1`, `J2`, and `J3` denote historical Japanese segments from oldest to newest; `T1`, `T2`, and `T3` denote the Traditional Chinese translations previously generated by the same mode; and `J4` is the current segment to be translated. The examples illustrate a full three-segment history. No extra illustrative line breaks are inserted around control markers during actual concatenation.

**Baseline (`baseline`):** Only the current source text is provided.

```text
<|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J4<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>
```

**Source only (`source_only`):** Previous Japanese segments are joined with single newlines into one `context` field. No historical Chinese translations are included.

```text
<|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>context<|plamo:msg|>J1
J2
J3<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J4<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>
```

**Bilingual context (`bilingual_context`):** Each historical source segment and its corresponding self-generated translation are separated by a single newline, with two newlines between pairs. All pairs are placed in one `context` field.

```text
<|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>context<|plamo:msg|>J1
T1

J2
T2

J3
T3<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J4<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>
```

**Translation history (`translation_history`):** No `context` field is used. Historical source segments and their self-generated translations are placed in language-tagged `input` / `output` pairs, followed by the current source segment.

```text
<|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J1<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>T1<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J2<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>T2<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J3<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>T3<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>J4<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>
```

| Mode | Historical source text | Historical translations | PFML3 structure | Self-generated translation feedback |
| --- | --- | --- | --- | --- |
| Baseline | No | No | Current input/output | No |
| Source only | Yes | No | context | No |
| Bilingual context | Yes | Yes | context | Yes |
| Translation history | Yes | Yes | Historical input/output pairs | Yes |

### 3.3 History Window and Failure Handling

1. Segments are processed in their original order. The first segment has no history; subsequent segments retain up to the three most recent valid segments.
2. Baseline runs first for each segment. If its prompt exceeds the context limit and is rejected by the server, the entire segment is skipped and history is cleared.
3. Under the `matched` policy, the three context modes start with the same historical source window. If any mode encounters a server-detected prompt or generation context overflow, or reaches the generation length limit, the oldest segment is removed and all three modes are rerun until they succeed or history is empty.
4. The script also supports `independent`, allowing each context mode to shorten its history independently. This comparison uses the default `matched` policy to avoid additional confounding from differences in effective history length.
5. Bilingual context and Translation history each use their own previously generated translations without mixing them. If any mode ultimately produces an empty translation, abnormal control markers, context exhaustion, or a generation length limit, or if the entire segment is skipped, history is cleared for all modes; otherwise, the window is updated.
6. Only leading and trailing whitespace and trailing stop markers are removed from outputs. No content correction or post-editing is performed; anomalies are retained for evaluation.

An equal number of historical segments does not imply an equal token count or amount of information. This design compares four practical deployment strategies rather than performing a pure prompt-structure ablation under a fixed token budget.

### 3.4 Reproducing the Benchmark

Run the following from the project root containing `zh-TW.md` (Windows PowerShell):

```powershell
python .\history_context\plamo_history_context_bench.py --inspect
python .\history_context\plamo_history_context_bench.py 
```

`--inspect` only checks the input data and does not start the server. Adjust the model and executable paths to suit the local environment. The default output directory is `history_context/results_4history_strategies_vs/`; the script also generates `comparison.jsonl`. Reference-based textual scoring and the 80- and 240-segment semantic evaluations are subsequent analyses, not results automatically generated by this inference script. Rerunning the script overwrites its result files.

## 4. Inference Latency and Prompt Overhead

The latency figures below measure the duration of a single `/completion` request under **serial inference (parallel = 1, non-streaming)**, not time to first token (TTFT), concurrent-request throughput, or end-to-end latency from ASR to subtitle display. Timing includes request transmission and response parsing but excludes external `/tokenize` calls and model startup.

| Mode | Mean prompt tokens | Mean latency (ms) | P95 latency (ms) | Retries |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 27.74 | 61.69 | 117.25 | 0 |
| Source only | 52.94 | 66.20 | 126.06 | 0 |
| Bilingual context | 90.66 | 68.34 | 126.96 | 0 |
| Translation history | 130.39 | 73.32 | 129.49 | 0 |

Relative to Baseline, the mean latencies of the three context modes increase by approximately 7.31%, 10.78%, and 18.85%, respectively. Translation history has approximately 2.46 times as many prompt tokens as Source only on average, but its mean latency is only about 10.75% higher. These ratios apply only to this serial benchmark of short segments and should not be extrapolated directly to longer contexts or concurrent requests.

The script also records `total_attempt_elapsed_ms` and related P95 statistics to account for completion time spent retrying failed requests. All previously recorded retry counts in this run are zero. `summary.json` reports statistics separately for all completed segments and for the `context_eligible` subset in which all three context modes actually have history.

## 6. Sample-Based Semantic Quality Evaluation
### 6.1 Random Sampling Results
Comparison against the Baseline without history context:
| Semantic assessment | Source only | Bilingual | Translation History |
| ------- | ----------- | --------- | ------- |
| Improved | 14 | 9 | 15 |
| Tie / inconclusive | 65 | 67 | 64 |
| Degraded | 1 | 4 | 1 |
| Net improvement | +13 | +5 | +14 |
| Net improvement rate within sample | +16.25% | +6.25% | +17.50% |

These sampling results differ somewhat from the corpus-wide textual metric rankings. Translation history performs well in some cases of substantive semantic improvement and is not as weak as its chrF ranking suggests.

However, the 80 segments represent only 4.76% of the entire corpus, and the evaluation was not blinded.

This underscores the need to distinguish textual similarity from substantive semantic improvement.

## 7. Detailed Examples of Semantic Improvement

The examples below use the actual benchmark `segment_id`, not physical line numbers in the reference translation file. Japanese source text and original Traditional Chinese translations are retained as evidence. English glosses are provided for the Chinese examples to make the relevant distinctions accessible; they are not additional benchmark outputs.

### 7.1 Word Sense Disambiguation

**Example A: Segment 451**

その高いやつがどうなったか知らないね。

Reference translation

原本那幅貴的後來怎麼樣，我就不知道了。 — I don't know what happened to that expensive painting originally.

Baseline

我不知道那個 高個子 怎麼了。 — I don't know what happened to that **tall person**.

Source only

我不知道那幅 昂貴的畫 後來怎麼樣了。 — I don't know what happened to that **expensive painting** later.

Bilingual

我不知道那幅貴的怎麼了。 — I don't know what happened to that expensive one.

History

不知道那幅貴的畫後來怎麼樣了。 — Don't know what happened to that expensive painting later.

All three context modes correctly resolve the ambiguity of `高い` (tall or expensive). Source only and Translation history recover the referent more completely.

**Example B: Segment 1515**

柿だけ浮いてる気がする。

Reference translation

感覺只有柿子格格不入。 — It feels like only the persimmon is out of place.

Baseline

感覺只有柿子 漂浮在上面。 — It feels like only the persimmon is **floating on top**.

Source only

感覺只有柿子 格格不入。 — It feels like only the persimmon is **out of place**.

Bilingual

感覺只有柿子格格不入。 — It feels like only the persimmon is out of place.

History

感覺只有柿子是格格不入的。 — It feels like only the persimmon is out of place.

Here, `浮いてる` does not refer to physically floating; it means that the persimmon stands out as out of place among the other fruits.

All three context modes fully correct the core meaning.

Other examples of the same kind:

| Segment | Japanese | Baseline | Improvement with context |
| ---- | ---------- | -------- | ---------------------------- |
| 17 | まずい | 不好吃 (tastes bad) | All three change it to 糟糕 (this is bad) |
| 494 | そばに卵を入れるのに | 要在旁邊放蛋 (put an egg beside it) | All three correctly identify soba noodles |
| 286 | 冷たい | 冰冷 (icy cold) | Source only changes it to 好冷淡 (so emotionally cold) |
| 1233 | ナイト | 夜晚 (night) | Source only and Bilingual change it to 騎士 (knight) |

This is one of the most valuable improvements from adding context. It corrects not merely the wording, but a fundamentally incorrect word sense.

**There is no evidence that historical Chinese translations are necessary for this type of improvement.**

### 7.2 Subjects, Grammatical Person, and Agent–Patient Relations

Japanese frequently omits subjects, making this one of the areas in which real-time Japanese-to-Chinese translation most needs context.

**Segment 305**

Source text: うちが小学生の時に親戚のお兄ちゃんとか

Reference: 我上小學的時候，有那些親戚家的哥哥， — When I was in elementary school, there were those older male relatives,

| Mode | Translation |
| ----------- | -------------------- |
| Baseline | **我們**小學的時候，親戚的哥哥之類的 — When **we** were in elementary school, older male relatives and such... |
| Source only | **我**小學的時候，親戚的哥哥之類的 — When **I** was in elementary school, older male relatives and such... |
| Bilingual | **我**小學的時候，親戚的哥哥之類的 — When **I** was in elementary school, older male relatives and such... |
| History | **我家**小學的時候，親戚的哥哥之類的 — When **my family** was in elementary school, older male relatives and such... |

Source only and Bilingual context are correct, whereas Translation history introduces a different error.

**Segment 1595**

Source text: 己の意志はどこ行ったんだよ

Reference: 你自己的原則到底跑哪去了？ — Where on earth did your own principles go?

| Mode | Translation |
| ----------- | -------------- |
| Baseline | **我的**意志去哪兒了啊 — Where did **my** will go? |
| Source only | **你的**意志去哪兒了啊？ — Where did **your** will go? |
| Bilingual | **你的**意志去哪了啊？ — Where did **your** will go? |
| History | **你的**意志去哪兒了啊？ — Where did **your** will go? |

All three correctly recognize that the speaker is criticizing someone else.

**Segment 865: Partial win for Translation history**

Source text: ごめんけど青い帽子にしてほしい。

Reference: 所以抱歉啦，我希望你戴藍色帽子。 — So, sorry, but I want you to wear a blue hat.

| Mode | Translation |
| ----------- | -------------------- |
| Baseline | 不好意思，**我想要戴**頂藍色帽子。 — Sorry, **I want to wear** a blue hat. |
| Source only | 不好意思，但請**幫我換成**藍色帽子。 — Sorry, but please **change it to a blue hat for me**. |
| Bilingual | 不好意思，請**給我戴**頂藍色帽子。 — Sorry, please **put a blue hat on me**. |
| History | 抱歉，但**希望能戴**藍色的帽子。 — Sorry, but **hope to wear** a blue hat [subject unspecified]. |

Translation history still does not explicitly render the second person, but at least avoids the person reversal found in the other three modes.

This example shows that historical translations can sometimes help the model preserve conversational roles and semantic relations.

### 7.3 Omitted Actions and Referents

| Segment | 44 |
| ----------- | ------------------- |
| Japanese | でも大人の事情でできてない。 |
| Reference | 可是因為一些不能明說的原因，還沒玩成。 — But for reasons that can't be openly stated, I haven't been able to play it yet. |
| Baseline | 但因為大人的考量，還沒辦到。 — But due to adult considerations, it hasn't been done yet. |
| Source only | 但因為大人的考量，還沒能玩到。 — But due to adult considerations, I haven't been able to play it yet. |
| Bilingual | 但因為大人的考量而沒能玩到。 — But due to adult considerations, I haven't been able to play it. |
| History | 但因為大人的考量，一直沒能玩到。 — But due to adult considerations, I still haven't been able to play it. |

Context successfully helps the model establish that `できてない` refers to not having been able to play a particular game.

However, none of the four versions handles the idiomatic meaning of `大人の事情` particularly well.

This shows that context can correct the referent without necessarily improving the model's understanding of fixed expressions.

**Segment 776**

Source text: 友達のことは好きだけど、めっちゃ。

Reference: 我還是很喜歡他們，真的很喜歡。 — I still really like them. I really do.

| Mode | Translation |
| ----------- | ----------------- |
| Baseline | 雖然很喜歡朋友，但真的超級。 — Although I really like friends, but really, super... |
| Source only | 雖然很喜歡朋友，但真的超級喜歡。 — Although I really like friends, I really, really like them. |
| Bilingual | 雖然很喜歡朋友，但真的超級喜歡。 — Although I really like friends, I really, really like them. |
| History | 雖然很喜歡朋友們，但真的超級喜歡。 — Although I really like my friends [explicit plural], I really, really like them. |

All three context modes improve the recovery of information omitted at the end of the sentence. Translation history additionally preserves plurality.

### 7.4 Recovering Nouns Across Segments

**Segment 286–287**

The original ASR splits the title Yo-kai Watch in the middle:

```
「冷たい」。いやいやいや、知らない、知らなかったら知らないだろ。「妖
怪ウォッチ知らないの?」
```

For the second segment:

| Mode | Translation |
| ----------- | ------------- |
| Baseline | 「你不知道怪鐘嗎？」 — Don't you know Monster Clock? |
| Source only | 「你不知道怪手錶嗎？」 — Don't you know Monster Wristwatch? |
| Bilingual | 「不知道怪手錶嗎？」 — Don't know Monster Wristwatch? |
| History | 「不知道《妖怪手錶》嗎？」 — Don't know Yo-kai Watch? |

Of the four outputs for this segment, Translation history is the only mode that fully recovers the proper noun.

This is one of its substantive advantages over Source only: structured historical translation pairs can sometimes help it reconstruct meaning across segment boundaries more effectively.

However, if part of a proper noun has already been translated in the preceding segment and the current segment outputs the full name again, the resulting subtitles may contain duplication. The readability of the complete subtitle sequence must also be evaluated.

## 8. Source only vs. Translation history: Expanded Semantic Evaluation of 240 Segments

The expanded sample uses the previous benchmark outputs and Traditional Chinese reference translations to directly assess Japanese meaning, referential relations, information completeness, and readability across consecutive subtitle segments.

**The results indicate that the actual semantic quality gap between Source only and Translation history is smaller than suggested by the earlier corpus-wide textual scores. Both have unique strengths, and there is insufficient evidence that either has a significant semantic quality advantage.**

### 8.1 Sampling Method

Of all 1,679 segments, 719 (42.82%) have identical outputs in both modes, while 960 (57.18%) differ.

To improve sampling efficiency, random sampling was restricted to the 960 segments with differing outputs, avoiding the inclusion of large numbers of identical translations in the manual semantic comparison.

| Item | Setting |
| ----------- | -------------- |
| Sampling population | 960 segments with differing translations |
| First sample batch | 160 segments |
| Second sample batch | 80 segments |
| Total | 240 segments |
| Duplicate sampling | None |
| Random seed | 20261215       |
| Coverage of differing translations | 25% |
| Coverage of entire corpus | 14.29% |
| Evaluation basis | Japanese source text, historical context, and reference translation |
| Evaluation procedure | Non-blind, single evaluator |

Judgments are divided into five categories: clear win for Source only, partial win for Source only, clear win for Translation history, partial win for Translation history, and tie or no reliable determination.

A partial win includes cases in which both outputs contain errors, but one preserves more correct information than the other.

For the complete sample, source text, references, outputs from both modes, and judgment rationales, see [source_only_vs_history_semantic_240.csv](./history_context/results_4history_strategies_vs/source_only_vs_history_semantic_240.csv).

### 8.2 Expanded Sampling Results

| Assessment | Source only | Translation history |
| ----------- | ----------- | ------------------- |
| Clear wins | **11** | 10 |
| Partial wins | **10** | 8 |
| Total wins | **21** | 18 |
| Win rate (240 segments) | **8.75%** | 7.50% |
| Win rate excluding ties | **53.85%** | 46.15% |
| Win rate considering only clear wins | **52.38%** | 47.62% |

#### 8.2.1 Are the Two Sampling Batches Consistent?

| Sample | Source only wins | History wins | Tie / inconclusive |
| --------- | ------------- | --------- | ------ |
| First batch (160 segments) | **16** | 11 | 133 |
| Second batch (80 segments) | 5 | **7** | 68 |
| Total | **21** | 18 | 201 |

Source only leads in the first batch, while Translation history leads in the second.

An exploratory two-sided exact binomial test on the 39 samples with directional judgments (combining clear and partial wins, assuming independence and equal win probabilities) yields a p-value of approximately 0.749 for the 21-to-18 result. Because adjacent livestream segments may be correlated and judgments come from a single non-blind evaluator, this value is provided only as a descriptive reference. A non-significant result does not establish equivalence between the methods.

This further suggests that the difference is not stable: changing the sampled segments can reverse the ranking.

### 8.3 Cases Where Source only Clearly Outperforms Translation history

#### 8.3.1 Reversal of Active and Passive Relations

**Segment 716**

Historical context

「どんなプロポーズされたいとかない？」

「妳沒有想過希望別人怎麼跟妳求婚嗎？」 — Haven't you thought about how you'd like someone to propose to you?

Current source text

どんなプロポーズしたいはたくさんあるんだけどな。

Reference translation

我倒是想過很多種自己求婚的方式啦。 — I've actually thought of many ways I would propose to someone myself.

Source only

雖然想要 做什麼樣的求婚，想法很多啦。 — I have lots of ideas about what kind of proposal I'd like to make.

History

想要 被求婚 的樣子倒是有很多呢。 — There are lots of ways I'd like **to be proposed to**.

This is a particularly important example in the sample.

The historical segment asks about `プロポーズされたい` (wanting to be proposed to), whereas the current segment deliberately switches to `プロポーズしたい` (wanting to propose to someone).

The speaker is distinguishing between the two.

Translation history nevertheless carries over the passive relation from the historical context and translates the current active action as passive, completely changing the meaning.

Source only successfully follows the current source text.

This is consistent with a possible mechanism in which historical translation examples exert an excessively strong continuation bias: the model prioritizes the preceding semantic frame rather than adequately recognizing a change in the current sentence. However, the outputs alone cannot establish causality.

#### 8.3.2 Reversal of Temporal Relations

**Segment 1368**

The preceding discussion concerns Master rank rewards in SF6 and whether matches played before reaching Master count toward those rewards.

Source text

マスターまでにやるやつ。

Reference translation

我本來以為打上大師之前， — I originally thought it was before reaching Master,

Source only

要在 升到大師級之前 完成的東西。 — Something to be completed **before reaching Master rank**.

History

要把它 練到大師級才做 的那個。 — The one you only do **once you've trained up to Master rank**.

The Japanese expression `までに` means by or before a given deadline.

Translation history translates "before reaching Master" as "only after reaching Master," completely reversing the temporal order.

Notably, the preceding segment does discuss 100 matches after reaching Master. The Translation history output fits the preceding topic but does not follow the specific grammar of the current sentence.

This error has similar characteristics to the proposal example.

#### 8.3.3 First-Person Identification

**Segment 177**

Source text: うちが死んでたらまずいだろ。

Reference: 我如果死了，那還得了。 — If I died, that would be a disaster.

| Mode | Translation |
| ------------------- | ---------------- |
| Source only | 要是**我**死了就糟糕了吧。 — It would be bad if **I** died, right? |
| Translation history | 要是**我們**死了就糟糕了吧。 — It would be bad if **we** died, right? |

**Segment 305**

Source text: うちが小学生の時に親戚のお兄ちゃんとか

| Mode | Translation |
| ------------------- | -------------------- |
| Source only | **我**小學的時候，親戚的哥哥之類的 — When **I** was in elementary school, older male relatives and such... |
| Translation history | **我家**小學的時候，親戚的哥哥之類的 — When **my family** was in elementary school, older male relatives and such... |

In both cases, Source only correctly understands that `うち` can denote the first-person singular in colloquial Japanese speech among women, whereas Translation history fails to preserve the correct grammatical person.

#### 8.3.4 Action Intensity and Semantic Attenuation

**Segment 192**

Source text:

まあでも手紙でそんな犬まだ生きてますかみたいなのは別にしばくほどのことでもない。

Reference translation:

不過在信裡問狗還活著沒，怎麼也不到該被打的程度。 — But asking in a letter whether the dog is still alive hardly warrants a beating.

| Mode | Translation |
| ------------------- | ----------------------------------- |
| Source only | 不過，在信裡寫出「那隻狗還活著嗎」之類的話，也沒必要特地**揍他**。 — But writing something like "Is that dog still alive?" in a letter doesn't warrant **beating him up**. |
| Translation history | 不過，在信裡寫著「那隻狗還活著嗎」之類的話，也沒必要**管教**。 — But writing something like "Is that dog still alive?" in a letter doesn't warrant **disciplining**. |

Here, `しばく` specifically means hitting someone, not merely disciplining them.

The surrounding discussion also concerns corporal punishment.

Translation history weakens a concrete action into an abstract disciplinary act, losing the key distinction the speaker makes.

#### 8.3.5 Incorrect Substitution of Basic Vocabulary

**Segment 553**

Source text: わかんないけど、青くしてみよう。

| Mode | Translation |
| ------------------- | ------------------- |
| Reference | 不知道，先塗成藍色試試。 — I don't know; let's try painting it blue first. |
| Source only | 不知道，但試著弄成**藍色**看看吧。 — I don't know, but let's try making it **blue**. |
| Translation history | 不知道，但試著弄成**綠色**看看吧。 — I don't know, but let's try making it **green**. |

This is neither a difficult Japanese grammatical construction nor a proper-noun problem.

In this context, `青` clearly means blue. Translation history changes it to green, introducing an unnecessary substitution of information.

#### 8.3.6 Incorrect Interpretation of Lexical Boundaries

**Segment 817**

Source text: 組み立て結構むずいんじゃない?

Reference: 這個組裝是不是滿難的啊？ — Isn't this pretty difficult to assemble?

| Mode | Translation |
| ------------------- | ---------------- |
| Source only | 組裝是不是挺困難的？ — Isn't assembling it quite difficult? |
| Translation history | 組裝**結構**是不是挺困難的？ — Isn't the assembly **structure** quite difficult? |

Here, `結構（けっこう）` is an adverb of degree meaning "quite" or "rather."

Translation history introduces the concept of "structure" (結構 in Chinese), which is absent from the source text.

Other similar clear or partial wins:

| Segment | Advantage of Source only |
| ---- | ----------------------- |
| 1199 | Correctly preserves the chess bishop; History renders it as 象棋師 (Chinese chess master) |
| 1214 | Preserves the question "Is this the king?" rather than making a direct assertion |
| 1233 | Correctly translates Knight as 騎士 (knight), rather than 夜晚 (night) |
| 1371 | More accurately continues the unfinished sentence about how simply reaching Master is already difficult |
| 1649 | Correctly identifies the reported-speech function of `だって`, rather than interpreting it as "after all" |

**The main advantage of Source only is that, in some cases, it more faithfully preserves the vocabulary, grammar, and semantic direction of the current source text.**

### 8.4 Cases Where Translation history Clearly Outperforms Source only

#### 8.4.1 Identifying the Speaker and Listener

**Segment 342**

In the preceding discussion, the speaker has been talking about how she wants to decorate her new home.

Source text

この前さ、あの今物件探してるって言ってるじゃん。

Reference translation

前陣子不是說過，我正在找房子嗎？ — Didn't I say a while ago that I'm looking for a home?

Source only

前陣子 你不是說過，現在正在找房子嗎？ — Didn't **you** say a while ago that you're looking for a home now?

History

前陣子說過，我現在正在找房子 吧。 — I said a while ago that **I'm** looking for a home now, right?

Source only incorrectly identifies the listener as the person looking for a home.

Translation history correctly preserves the first-person perspective established earlier.

This is a practical advantage in maintaining conversational roles.

#### 8.4.2 Correctly Recovering the First-Person Singular

**Segment 527**

Source text: あ、これうちが塗れんの?

| Mode | Translation |
| ------------------- | --------------- |
| Reference | 啊，這個我可以自己上色喔？ — Oh, can I paint this myself? |
| Source only | 啊，這個**我們**可以塗嗎？ — Oh, can **we** paint this? |
| Translation history | 啊，這個**我**可以塗嗎？ — Oh, can **I** paint this? |

**Segment 1129**

Source text: コナンとかさ、うちが生きてる間にちゃんと新一に戻るんか？

| Mode | Translation |
| ------------------- | ---------------------------------- |
| Reference | 像《名偵探柯南》啊，我有生之年真的能看到他變回新一嗎？ — With Detective Conan, will I really live to see him turn back into Shinichi? |
| Source only | 像柯南之類的，在**我們有生之年**，真的會好好變回新一嗎？ — With Conan and the like, will he really turn back into Shinichi **in our lifetime**? |
| Translation history | 像柯南之類的，在**我還活著的這段時間內**，真的會好好變回新一嗎？ — With Conan and the like, will he really turn back into Shinichi **while I'm still alive**? |

These two cases are the reverse of the grammatical-person examples in which Source only wins.

Following the expanded sampling, neither context format can be considered consistently superior at identifying grammatical person.

#### 8.4.3 Proper-Noun Recovery Across ASR Segments

**Segments 284–287: Yo-kai Watch**

End of segment 286

知らなかったら知らないだろ。「妖

Segment 287

怪ウォッチ知らないの?」

Source only

「你不知道 怪手錶 嗎？」 — Don't you know **Monster Wristwatch**?

History

「不知道 《妖怪手錶》 嗎？」 — Don't know **Yo-kai Watch**?

The Translation history output recovers the full proper noun split by ASR. This is consistent with an explanation based on historical context, but the output alone cannot establish the actual mechanism.

This ability is particularly valuable for real-time subtitles, because ASR does not necessarily segment speech at complete word or sentence boundaries.

However, the preceding History output still contains the untranslated Japanese character 妖, so the cross-segment repair is not perfect when the complete subtitle sequence is considered.

#### 8.4.4 Avoiding Incorrect Pronoun Resolution

**Segment 130**

Source text: あれ一時期なんか激流行りしてたよね。

The preceding discussion concerns PowerWash Simulator.

| Mode | Translation |
| ------------------- | ---------------------------- |
| Reference | 那款有一陣子超紅的耶。 — That game was really popular for a while. |
| Source only | 那個**像高壓清洗機之類的東西**，之前曾超級流行過吧。 — That **thing like a pressure washer** was super popular before, right? |
| Translation history | 那個之前好像曾超級流行過吧。 — That seems to have been super popular before, right? |

Source only attempts to resolve `あれ` to a specific entity but selects the wrong referent.

Translation history retains the pronoun and is more accurate as a result.

This shows that Source only can also rely too heavily on historical source text and is not invariably more faithful.

#### 8.4.5 Semantic Completion of Omitted Information

**Segment 1053**

Source text: 「パパ、ママ、絵本読んで」って。

| Mode | Translation |
| ------------------- | --------------------- |
| Reference | 這時候他說：「爸爸、媽媽，念繪本給我聽。」 — Then he said, "Dad, Mom, read me a picture book." |
| Source only | 「爸爸、媽媽，讀繪本吧。」 — Dad, Mom, let's read a picture book. |
| Translation history | 說著「爸爸、媽媽，讀繪本**給我聽**」。 — Saying, "Dad, Mom, read a picture book **to me**." |

History correctly recovers the agent–recipient relation: the child is asking the parents to read a picture book to the child.

Although Source only is not entirely incorrect, it loses the specific purpose of the request.

**Segment 625**

Source text: 全然。

Previous segment: キャンディー食べないな。 (I don't eat candy.)

| Mode | Translation |
| ------------------- | ------- |
| Reference | 幾乎完全不吃。 — Hardly eat any at all. |
| Source only | 完全沒有。 — Nothing at all. |
| Translation history | 完全不吃。 — Don't eat any at all. |

History more clearly carries over the verb from the preceding sentence.

ASR segments consisting of only a few characters are indeed an area in which Translation history can demonstrate an advantage.

#### 8.4.6 Correctly Understanding Connections Between Utterances

**Segment 1236–1237**

| Segment | Japanese | Reference translation |
| ---- | ------------- | -------- |
| 1236 | もうボードゲームっていうの | 桌遊這種東西啊， — Board games, you know, |
| 1237 | いっぱいあるよな。 | 真的有好多種喔。 — There really are so many kinds. |

Source only

這叫桌上遊戲嗎？ — Is this called a board game?

真的很多呢。 — There really are a lot.

Translation history

所謂的桌上遊戲啊。 — The so-called board games, you know.

有很多呢。 — There are a lot.

Source only misinterprets the unfinished topic-introducing clause as a question about the name of something.

History preserves its topic-introducing function, resulting in a more accurate connection to the subsequent subtitle.

#### 8.4.7 Preserving Humor and Pragmatic Meaning

**Segment 1506**

Source text: 「メロンに何されたの？」

Reference: 「哈密瓜對你做了什麼？」 — What did the melon do to you?

| Mode | Translation |
| ------------------- | ----------- |
| Source only | 「哈密瓜怎麼了？」 — What's wrong with the melon? |
| Translation history | 「哈密瓜怎麼弄你的？」 — What did the melon do to you? [awkward phrasing] |

A viewer is jokingly asking the speaker why she dislikes melon so much.

Source only changes the question to what happened to the melon itself, losing the original humorous effect.

Although the wording in Translation history is somewhat unnatural, it preserves the semantic relation of the melon doing something to the speaker.

### 8.5 Terminological Consistency in Translation history: Strength or Weakness?

In addition to random sampling, the earlier analysis examined several sets of terminology examples with consecutive context. This is targeted analysis and is not counted separately toward the wins and losses in the preceding random sample of 240 segments.

#### 8.5.1 Chess Rook: Error Propagation

| Segment | Source text | Source only | History |
| ---- | ------------- | -------------- | ------------ |
| 1195 | ビショップかルーク? | 象棋兵還是**車**？ — Chinese chess pawn or rook? | 是主教還是**騎士**？ — Bishop or knight? |
| 1196 | あれルークってあったよね? | 那個，有個**盧克**對吧？ — There was a Luke, right? | 那個叫**騎士**吧？ — That is called a knight, right? |
| 1197 | あ、ルーク。 | 啊，**路克**。 — Ah, Luke. | 啊，**騎士**。 — Ah, knight. |
| 1198 | これがルークか? | 這就是**路克**嗎？ — Is this Luke? | 這就是**騎士**嗎？ — Is this a knight? |

The correct Chinese rendering of Rook is 車 or 城堡 (rook or castle). History is more consistent, but all four occurrences are wrong.

The problem with Source only is that it reinterprets the source text each time and may lose a correct term established in the preceding segment.

The problem with Translation history is that once the initial term is wrong, subsequent segments may continue using the incorrect term.

#### 8.5.2 Bishop: A Genuine Consistency Advantage for History

| Segment | Source text | Source only | History |
| ---- | -------------- | ----------------- | -------- |
| 1204 | ビショップ。 | 象。 — Elephant (bishop). | 象。 — Elephant (bishop). |
| 1206 | これビショップ? | 這是 Bishop 嗎？ — Is this Bishop? | 這是象嗎？ — Is this the elephant (bishop)? |
| 1207 | あこいつがビショップなんや。 | 啊，這家夥就是 Bishop 啊。 — Ah, so this guy is Bishop. | 啊，這就是象啊。 — Ah, so this is the elephant (bishop). |

Although 象 (elephant) is not the Taiwanese chess term used in the reference translation, it can denote the bishop in some Chinese terminology systems.

Here, History's consistency has positive value. Source only switches between the Chinese translation and the English name for the same term, whereas History maintains one understandable name.

#### 8.5.3 SF6: Long-Range Persistence of an Incorrect Title

| Segment | Source only | History |
| ---- | ----------- | ------- |
| 1345 | 街機6 — Arcade 6 | 街機六 — Arcade Six |
| 1346 | 街頭霸王 6 — Street Fighter 6 | 街機六 — Arcade Six |
| 1391 | 格鬥大亂鬥 6 — Fighting Brawl 6 | 街機六 — Arcade Six |
| 1392 | SF6 | 結構街機六 — Structure Arcade Six |

Source only correctly identifies the game twice, but its terminology is inconsistent.

History continues using the same incorrect title in material approximately 45 segments apart.

However, this distance exceeds the direct range of a three-segment history. It cannot therefore be concluded that the error necessarily results from propagation of historical translations; the model may instead have a stable but incorrect lexical preference.

#### 8.5.4 VSPO! Hanabi: Proper-Noun Consistency Is Not the Same as Semantic Correctness

| Segment | Source only | Translation history |
| --- | ----------- | ------------------- |
| 314 | 如奈美 — Runamei (phonetic name rendering) | Navi |
| 316 | 花火 — Hanabi (also literally fireworks) | Hanabi |
| 317 | 花火 — Hanabi (also literally fireworks) | Hanabi |
| 318 | 煙花鬼 — Fireworks ghost | Hanabi 捉人 — Hanabi playing tag |
| 326 | 花葉 — Flower leaves | 花葉 — Flower leaves |

History better preserves Hanabi as a personal name in segments 316–318.

However, the complete outputs for segment 316 are:

- Source only: 「花火，感覺很適合玩捉人之類的呢。」 — Hanabi, she seems well suited to playing tag and things like that.
- Translation history: 「Hanabi，感覺會跟**我**玩捉人之類的吧。」 — Hanabi, I feel like she'd play tag and things like that **with me**.

The speaker is actually discussing whether Hanabi would be willing to play with children.

Although History preserves the correct personal name, it introduces an incorrect participant in the interaction.

**Therefore, the translation of an entire segment cannot be judged superior solely on the consistency of proper nouns.**

### 8.6 Errors Shared by Both Modes

Of the 240 sampled segments, 201 do not exhibit a sufficiently clear semantic advantage for either mode.

This does not mean that all 201 translations are correct. They include many cases in which both modes fail.

| Segment | Source text | Correct meaning | Source only | History |
| ---- | --------------- | ------------ | ------------ | ------------ |
| 144 | 遅いとかねえ | 哪有什麼太晚 — There is no such thing as too late | 哪有慢之類的 — There is no such thing as slow | 慢什麼的 — Slow or something |
| 217 | コンパス | 指南針 — Magnetic compass | 圓規 — Drawing compass | 圓規 — Drawing compass |
| 299 | うちんとこ | 我的隊伍／我這邊 — My team / my side | 我家的 — My family’s | 我家 — My family |
| 542 | 肉じゃないよな | 覺得不適合加肉 — Feels that meat would not be suitable | 想著不是肉 — Thinking it is not meat | 想到不是肉 — Thought it was not meat |
| 764 | 動画の送り方がわからん | 朋友不知道怎麼傳影片 — The friend does not know how to send videos | 我不知道怎麼傳影片 — I do not know how to send videos | 我不知道怎麼傳影片 — I do not know how to send videos |
| 877 | ウルトラマンってウルトラマン… | 引出超人力霸王是一個種族 — Introduces Ultraman as a species | 超人力霸王就是超人力霸王 — Ultraman is Ultraman | 超人力霸王就是超人力霸王 — Ultraman is Ultraman |
| 1280 | クイーンでかくね | 皇后也太大了吧 — The chess queen is huge, isn’t it? | 女王會不會很大 — Would the queen (royal title) be very big? | 女王好大吧 — The queen (royal title) is huge, right? |
| 1633 | うちも同じやんとは思ってしまう | 我也覺得兩者沒什麼差別 — I also feel there is little difference between the two | 我們家也差不多 — Our family is about the same too | 我們家也一樣 — Our family is the same too |

These problems can be grouped into several major sources:

- **Limited lexical competence:** The model is unfamiliar with certain terminology, colloquial expressions, and cultural contexts.
- **Limited syntactic competence:** The model fails to correctly parse omitted subjects or sentences spanning segments.
- **ASR segmentation issues:** The current segment lacks necessary subsequent information.
- **Limited pragmatic competence:** The model can translate literal content but fails to understand rhetorical questions, humor, or particular contexts.

Neither context format can fully overcome the inherent capability limits of PLaMo 3 Translate 2B.

### 8.7 Why Is Translation history Sometimes Better and Sometimes Worse?

The main difference is not merely the number of input tokens, but the form of information provided to the model.

#### Source only

For each translation, meaning is extracted anew from historical source text, without directly using previously generated Chinese translations.

#### Translation history

Historical translations provide both context and prior translation examples, potentially reinforcing either correct or incorrect semantic mappings.

Translation history may actually produce two effects simultaneously:

The first is **contextual disambiguation**. The model uses historical source text and Chinese translations to understand the current content.

The second is **in-context conditioning**. Historical input/output pairs influence the vocabulary, tone, and translation choices the model adopts next.

When historical translations are correct, the second effect may provide additional translation benefits, such as:

- Recovering proper nouns split by ASR.
- Continuing the meaning established in the preceding segment.
- Maintaining translation terminology and the speaker's perspective.
- Restoring verbs omitted in short segments.

When historical translations are incorrect, or when the current sentence changes direction relative to the preceding one, the second effect may become a source of interference.

The reversal of active and passive relations in the proposal example and the reversal of temporal relations before and after reaching Master in SF6 are both worth investigating in further ablation tests.

### 8.8 Comparison by Capability

The following qualitative judgments are based on the sample and additional consecutive-context examples, rather than corpus-wide accuracy statistics for each category.

| Evaluation dimension | Source only | Translation history | Judgment |
| -------- | ----------- | ------------------- | ---------- |
| Word sense disambiguation | Effective | Effective | Comparable |
| First-person identification | Successes and failures | Successes and failures | Comparable |
| Active/passive relations | More accurate in some cases | Reversals due to carrying over prior context | Slight edge to Source only |
| Temporal relations | More accurate in some cases | Reversals of temporal order | Slight edge to Source only |
| Cross-segment semantic recovery | Effective | Unique successes | Slight edge to Translation history |
| Information completion in short segments | Effective | More complete in some cases | Slight edge to Translation history |
| Cross-segment proper-noun recovery | Inconsistent | More complete in some cases | Slight edge to Translation history |
| Short-term terminological consistency | Inconsistent | More likely to retain prior terms | Slight edge to Translation history |
| Terminological accuracy | Inconsistent | Inconsistent | No clear advantage |
| Direct feedback of historical errors | Absent | Present | Advantage to Source only |
| Fidelity to current source text | Better in some cases | May be constrained by preceding context | Slight edge to Source only |
| Overall semantic quality | 21 wins | 18 wins | No significant difference observed |

