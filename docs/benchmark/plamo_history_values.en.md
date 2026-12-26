## Comparison of Source-only History Lengths: 0, 3, 6, and 8

**English (Main)** | [日本語](./plamo_history_values.ja.md) | [简体中文](./plamo_history_values.zh.md) | [繁體中文](./plamo_history_values.zh-TW.md)

### 1. Objective and Experimental Conditions

This experiment compares the effects of different source-only history lengths (H0, H3, H6, and H8) on translation quality and inference latency when using PLaMo 3 for segment-by-segment Japanese-to-Traditional-Chinese livestream translation. All four configurations use the same source text, model, generation parameters, and PFML3 format. Only the number of preceding source segments varies; previous translations are not included.

**Benchmark implementation:** [`plamo_source_only_history_vs.py`](history_context/plamo_source_only_history_vs.py) is the current unified benchmark script for all four configurations. Translation outputs are generated concurrently using four independent llama-server processes.

| Item | Setting |
|---|---|
| Model | `plamo-3-translate-2b-Q4_K_M.gguf` |
| Translation direction | `ja` → `zh-hant` |
| Context / max generation | 768 / 384 tokens |
| GPU layers | 99 (command-line setting; the actual number of offloaded layers has not been verified) |
| Server count / parallel | 4 independent processes / `--parallel 1` each |
| Temperature / seed | 0 / 42 (seed configurable via the command line) |
| Cache prompt / cache RAM | false / 0 |
| Context shift / history retry | disabled / none |
| Inference mode | Four configurations run concurrently; segments within each configuration are processed serially |
| Latency measurement | Separate serial benchmark; timings from the four-way concurrent run are not used |
| Test configurations | Baseline (H0), H3, H6, H8; inference is rerun for all four |
| Dataset | [`history_context.ja.txt`](history_context/history_context.ja.txt); the original report records 1,679 non-empty segments and 1,681 physical lines (lines 311 and 611 are blank) |
| Reference translation | [`history_context.zh-TW.txt`](history_context/history_context.zh-TW.txt) |
| Measured completion requests | 6,716 if the same corpus is used (plus four warm-up requests) |

#### 1.1 History Window and PFML3 Format

| Configuration | Script mode | Maximum history segments | Default port |
|---|---|---:|---:|
| Baseline / H0 | `baseline` | 0 | 18082 |
| H3 | `source_only_h3` | 3 | 18083 |
| H6 | `source_only_h6` | 6 | 18084 |
| H8 | `source_only_h8` | 8 | 18085 |

The script reads UTF-8 source text (with optional BOM), skips blank lines, and preserves the physical line number (`line_no`) and the 1-based non-empty segment identifier (`segment_id`). For segment i, each configuration selects up to N preceding non-empty source segments using a fixed window, concatenating them in their original order with newline separators into a single `context` element. The `context` element is omitted for H0 or when no history is available. The actual history length is `min(N, segment_id - 1)`. Future segments are never used, and the window is not reset after a previous translation failure.

The following illustrates the PFML3 prompt with history (`{history}` consists of source segments joined with actual newline characters; no additional newlines are inserted between the elements below):

```text
<|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>context<|plamo:msg|>{history}<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>{source}<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>
```

#### 1.2 Execution Procedure

1. Check the source text, model, and llama-server paths, and verify that four consecutive local ports are available.
2. Launch four independent llama-server processes. Once all have been launched, wait for `/health` readiness concurrently, verify that each of the five PFML3 control markers resolves to a single distinct token, and perform one warm-up request per configuration.
3. Use four workers to run the four translation configurations concurrently. Within each configuration, requests are issued serially in segment order. First obtain the complete token ID sequence through `/tokenize` (`add_special=true`, `parse_special=true`), then submit it to `/completion` with `temperature=0`, `n_predict=384`, `cache_prompt=false`, and `stream=false`, using the PFML3 `tag` or `bos` as stop markers.
4. Do not shorten the history in advance, fall back to shorter windows, or retry requests.
5. After all four configurations finish, shut down the servers and export the segment-level comparison and performance records. The comparison file flattens newlines within translations into spaces, whereas the CSV preserves translations after trimming leading and trailing whitespace and removing trailing protocol markers. The new script does not automatically calculate exact-match statistics or percentiles, or generate blinded evaluation files; these require separate analysis.

```powershell
python .\history_context\plamo_source_only_history_vs.py --inspect
python .\history_context\plamo_source_only_history_vs.py
```

`--inspect` only checks the input and displays the configuration, without launching the servers. By default, the full benchmark uses `I:\llama.cpp\llama-server.exe` and `I:\_models\plamo-3-translate-2b-Q4_K_M.gguf`. Input and output paths are relative to the script directory and can be changed with `--server`, `--model`, `--data`, and `--out`. `--port` sets the starting port; `--gpu-layers`, `--seed`, and `--timeout` are also configurable. The default HTTP timeout is 300 seconds.

### 2. Inference Performance and Stability (Earlier Serial Benchmark)

**Latency measurement method: serial inference.** Since latency is not the primary focus of this experiment, the Python script for reproducing these measurements is not included. The tables below retain the existing statistics for all 1,679 segments from the earlier H3/H6 serial benchmark. The measurements were not collected while running all four configurations concurrently. `elapsed_ms` is the Python-measured round-trip time for a single non-streaming `/completion` request, excluding the preceding `/tokenize` call, overall startup, and file-writing costs. `prompt_ms` and `generation_ms` are obtained from the server's `timings.prompt_ms` and `timings.predicted_ms`, respectively. P95 uses the nearest-rank percentile method from the original report.

The four-way concurrent benchmark's `results.csv` also records `elapsed_ms`, but those values may include GPU/CPU resource contention and request waiting time. They should not be conflated with the serial latency measurements below.

| Metric | H3 | H6 | H6 relative to H3 |
|---|---:|---:|---:|
| Mean actual history segments | 3.00 | 5.99 | +99.82% |
| Mean prompt tokens | 52.94 | 76.11 | +43.78% |
| Mean history tokens | 25.20 | 48.37 | +91.98% |
| Mean generated tokens | 12.72 | 12.76 | +0.31% |
| Mean completion (ms) | 69.03 | 70.10 | +1.55% |
| P95 completion (ms) | 119.23 | 120.88 | +1.38% |
| Mean prompt eval (ms) | 15.56 | 16.93 | +8.82% |
| Mean generation (ms) | 39.65 | 39.67 | +0.05% |
| P50 completion (ms) | 63.20 | 64.08 | +1.40% |
| Maximum prompt tokens | 94.00 | 144.00 | +53.19% |
| Maximum prompt + generated tokens (same segment) | 136.00 | 174.00 | +27.94% |
| Maximum generated tokens | 54.00 | 75.00 | +38.89% |
| Total completion time (s) | 115.90 | 117.70 | +1.55% |

| Error / completion status | H3 | H6 |
|---|---:|---:|
| Normal EOS | 1,679 | 1,679 |
| Empty translation | 0 | 0 |
| Context exhausted | 0 | 0 |
| Output limit | 0 | 0 |
| PFML3 protocol error | 0 | 0 |
| History retry | 0 | 0 |
| Segments with non-zero cache_tokens | 0 | 0 |
| Segments reaching the full configured history length | 1,676 | 1,673 |

**Interpretation:** Compared with H3, H6 adds an average of 23.18 prompt tokens per segment (43.78%), but increases mean completion latency by only 1.07 ms (approximately 1.55%); P95 increases by 1.65 ms. Generation length and generation time remain almost unchanged. The additional cost occurs mainly during prompt evaluation, and H6 does not materially degrade real-time responsiveness on these short segments. This does not imply that different hardware, longer passages, extensive continuous context, or different llama.cpp builds will exhibit the same latency. A single serial run and fluctuations in GPU/CPU load also do not justify treating a difference of 1 ms as a precisely reproducible hardware performance change.

H6 has a maximum combined prompt and generated token count of 174, well below 768; no fallback was needed in the earlier serial benchmark. Note that 768 is the server context setting, while 384 is the maximum generation length, not a fixed allocation of 384 generated tokens for every request. These results do not establish that arbitrarily long source segments will never exceed the limit. The original serial benchmark logs contained tokenizer special-token configuration warnings. All measured H3/H6 requests ended with EOS, with no observed leakage of control markers, but EOS alone does not guarantee semantic completeness or translation correctness.

### 3. Translation Differences Across All Four Configurations: Full-Corpus Statistics

This section uses exact string matching at the segment level, without ignoring punctuation, whitespace, word choice, or synonymous rephrasing. This measures output variation, not accuracy.

| Pair | Identical | Different | Match rate |
|---|---:|---:|---:|
| Baseline vs H3 | 683 | 996 | 40.68% |
| Baseline vs H6 | 663 | 1,016 | 39.49% |
| Baseline vs H8 | 647 | 1,032 | 38.53% |
| H3 vs H6 | 971 | 708 | 57.83% |
| H3 vs H8 | 927 | 752 | 55.21% |
| H6 vs H8 | 1,146 | 533 | 68.25% |

All four configurations produce identical translations for 515 segments (30.67%); the remaining 1,164 segments differ in at least one configuration. Exactly 2, 3, and 4 distinct translations occur in 563, 371, and 230 segments, respectively. In another 310 segments (18.46%), H3/H6/H8 are identical to one another but differ from Baseline, indicating that many context-induced changes occur across all three nominal history windows.

After excluding the first eight cold-start segments, 1,671 segments have at least eight preceding source segments available:

| Pair | Identical | Different | Match rate |
|---|---:|---:|---:|
| Baseline vs H3 | 677 | 994 | 40.51% |
| Baseline vs H6 | 657 | 1,014 | 39.32% |
| Baseline vs H8 | 641 | 1,030 | 38.36% |
| H3 vs H6 | 964 | 707 | 57.69% |
| H3 vs H8 | 920 | 751 | 55.06% |
| H6 vs H8 | 1,138 | 533 | 68.10% |

H3/H6/H8 differ from Baseline in 59.32%, 60.51%, and 61.47% of segments, respectively. Increasing the window only slightly increases the proportion of outputs that differ from Baseline, but H3 and H6 still differ in 708 segments, so expanding the history window clearly affects the outputs. The H6–H8 match rate of 68.25% is higher than the H3–H8 rate of 55.21%, consistent with the tendency for closer window lengths to produce more similar outputs. However, this does not imply that H8 is more accurate or establish that all differences are attributable solely to window length.

### 4. Translation Quality: Qualitative Comparison of Random Samples

To avoid judging translation quality solely from exact-match rates, 40 segments were randomly selected using `random.Random(42).sample(pool, 40)` from the 1,162 segments starting at segment 9 in which at least one of the four outputs differed (the pool was ordered by the original segment_id). The samples were reviewed in segment_id order.

The evaluation prioritizes semantic accuracy, reference resolution, pragmatic function, mistranslations, and unsupported additions. Pure differences in phrasing are not forcibly ranked; shared errors and insufficient context are also classified as having no clear preference. Multiple configurations may jointly be preferred. Of the 40 segments, 14 showed a discernible relative preference and 26 had no clear preference. This sampling procedure deliberately excludes segments with four identical translations and cannot be interpreted as a corpus-wide accuracy rate or improvement percentage.

| Configuration | Relatively better (out of 14) | Relatively worse (out of 14) | Remaining segments with no clear preference |
|---|---:|---:|---:|
| Baseline | 4 | 10 | 26 |
| H3 | 12 | 2 | 26 |
| H6 | 11 | 3 | 26 |
| H8 | 10 | 4 | 26 |

Pairwise results (two configurations jointly classified as better or worse are counted as ties):

| Pair | Left better | Right better | Tie / uncertain |
|---|---:|---:|---:|
| Baseline vs H3 | 1 | 9 | 30 |
| Baseline vs H6 | 2 | 9 | 29 |
| Baseline vs H8 | 3 | 9 | 28 |
| H3 vs H6 | 3 | 2 | 35 |
| H3 vs H8 | 4 | 2 | 34 |
| H6 vs H8 | 1 | 0 | 39 |

Each context-enabled configuration outperforms Baseline in nine pairwise comparisons; H3/H6/H8 perform worse than Baseline in one, two, and three comparisons, respectively. Only five segments show a clear preference between H3 and H6 (3:2), and only one between H6 and H8 (1:0). This supports the preliminary observation that introducing source context provides meaningful semantic benefits on this corpus, but does not establish that H3 is substantially better than H6 or justify any definitive ranking of window lengths. The sample is small, comes from a single source, relies on subjective judgments, and contains correlated segments. No significance testing was performed, and overall win rates should not be estimated from these results.

#### 4.1 Representative Actual Outputs

The following examples are taken from the sample above. Original Japanese inputs and Traditional Chinese outputs are retained verbatim as evaluation evidence; line numbers refer to physical lines in the source file.

**Segment 297 (line 297)** — `子供人気。`

| Configuration | Translation |
|---|---|
| Baseline | 深受孩子歡迎。 |
| H3 | 受孩子歡迎。 |
| H6 | 孩子受歡迎。 |
| H8 | 小孩很受歡迎。 |

「子供人気」 refers to the streamer being popular among children. Baseline/H3 correctly preserve the direction of this relationship; H6/H8 reverse it, making the children themselves popular. More context is not necessarily beneficial.

**Segment 320 (line 321)** — `「子供に舐められてそう」。`

| Configuration | Translation |
|---|---|
| Baseline | 「感覺被小孩看不起了」。 |
| H3 | 「感覺被小孩看輕了」。 |
| H6 | 「感覺會被小孩看輕」。 |
| H8 | 「感覺會被小孩看輕」。 |

「そう」 expresses an inference based on appearances. The H6/H8 wording 「感覺會」 (seems likely to) is closer to this meaning, whereas H3/Baseline suggest that the speaker has already been looked down on.

**Segment 420 (line 421)** — `遊びに行った家にペルシャ絨毯敷いてあったら、記念にめっちゃ踏み踏みして帰る。`

| Configuration | Translation |
|---|---|
| Baseline | 如果去玩的那間房子鋪了波斯地毯，我就會為了留念而用力踩踏一遍再回家。 |
| H3 | 如果去玩的那間房子鋪了波斯地毯，我就會為了留念而用力踩踩地走回去。 |
| H6 | 如果去玩的那間房子鋪了波斯地毯，我就會為了留念而狠狠地踩一踩再回家。 |
| H8 | 如果去玩的那間房子鋪了波斯地毯，我會為了留念而狠狠踩一踩再回家。 |

H3 incorrectly combines stepping on the carpet and returning home into a single action with 「踩踩地走回去」 (walking back while stepping). H6/H8/Baseline correctly distinguish the two actions.

**Segment 654 (line 656)** — `で、引退してみた結果マジで暇だったの。`

| Configuration | Translation |
|---|---|
| Baseline | 然後，退休後發現真的超級閒。 |
| H3 | 然後，試著引退後發現真的超級閒。 |
| H6 | 然後，試著引退後發現真的超級閒。 |
| H8 | 然後，試著引退後發現真的超級閒。 |

The preceding context explicitly mentions retiring from livestreaming in a dream. All three context-enabled configurations preserve 「引退」 (stepping away), whereas Baseline’s 「退休」 is more likely to suggest conventional career retirement.

**Segment 659 (line 661)** — `こういうのって配信でやりたかったな。`

| Configuration | Translation |
|---|---|
| Baseline | 這種東西真想在直播裡做啊。 |
| H3 | 這種東西真想在直播中玩啊。 |
| H6 | 這種東西真想在直播裡玩啊。 |
| H8 | 這種東西真想在直播裡玩啊。 |

The preceding two segments mention a game and playing alone. H3/H6/H8 translate 「やる」 as playing, which is more precise than Baseline’s generic 「做」 (doing).

**Segment 1010 (line 1012)** — `あ、あれバーバママなの？`

| Configuration | Translation |
|---|---|
| Baseline | 啊，那是奶奶嗎？ |
| H3 | 啊，那是芭芭媽媽嗎？ |
| H6 | 啊，那是芭芭媽嗎？ |
| H8 | 啊，那是芭芭媽嗎？ |

The preceding context discusses Barbapapa (バーバパパ) and its characters. Baseline mistranslates バーバママ (Barbamama) as 「奶奶」 (grandmother), while all three context-enabled configurations preserve the character name. The official Traditional Chinese rendering of the name is not evaluated here.

**Segment 1067 (line 1069)** — `屋の中でiPad持って`

| Configuration | Translation |
|---|---|
| Baseline | 在屋子裡拿著 iPad |
| H3 | 在屋子裡拿著 iPad |
| H6 | 在店裡拿著 iPad |
| H8 | 在店裡拿著 iPad |

The preceding segment ends with 「暗い部」, and this segment begins with 「屋の中」. Together they refer to being inside a dark room. Baseline/H3’s 「屋子」 (room/house) is closer to the intended meaning; H6/H8 incorrectly use 「店」 (shop).

**Segment 1238 (line 1240)** — `いろんなルールを考えて遊んでたんだな。`

| Configuration | Translation |
|---|---|
| Baseline | 原來你一直在思考各種規則玩呢。 |
| H3 | 原來是想了很多種規則在玩啊。 |
| H6 | 原來是思考了各種規則在玩呢。 |
| H8 | 原來是思考了各種規則在玩呢。 |

The preceding context discusses board games and the history of their rules. Baseline introduces an unsupported second-person pronoun, 「你」 (you); all three context-enabled configurations avoid this addition.

**Segment 1489 (line 1491)** — `「ちょっと苦手」。えっ、味ではないでしょ、`

| Configuration | Translation |
|---|---|
| Baseline | 「有點不太合胃口」。欸，不是味道的問題吧， |
| H3 | 「有點不太喜歡」。欸，不是味道的問題吧， |
| H6 | 「有點不太喜歡」。欸，不是味道的問題吧， |
| H8 | 「有點不太喜歡」。欸，不是味道的問題吧， |

The source immediately rejects taste as the reason. 「不太喜歡」 (not particularly like) leaves the reason unspecified, unlike Baseline’s 「不太合胃口」 (not to one’s taste).

**Segment 479 (line 480)** — `て。`

| Configuration | Translation |
|---|---|
| Baseline | 嗯。 |
| H3 | 喔。 |
| H6 | 喔。 |
| H8 | 喔。 |

The preceding segment ends with 「買ってき」; this segment’s 「て。」 is actually the ending of the verb. All four configurations interpret it as an interjection. Simply expanding the preceding context cannot reliably repair hard segmentation boundaries.

**Segment 720 (line 722)** — `する側だったらいろいろ考えたいからする側が良かったなっていう。`

| Configuration | Translation |
|---|---|
| Baseline | 如果是做那邊的人，會想各種事情，所以覺得當做那邊的人比較好。 |
| H3 | 如果是做的人，因為想要思考很多事情，所以覺得當做的人比較好。 |
| H6 | 如果是做的人，會想很多事情，所以覺得當做的人比較好。 |
| H8 | 如果是做的人，會想很多事情，所以覺得當做的人比較好。 |

A marriage proposal was mentioned five segments earlier, and 「する側」 here means the person making the proposal. All four configurations still use generic references to the person doing something; H6/H8 also fail to reliably exploit the relevant distant clue.

#### 4.2 Complete Sample Evaluation Record

“No clear preference” includes equivalent translations, shared errors, and cases where the outputs cannot be reliably distinguished. It does not mean that all four translations are correct. Other rows identify the relatively better configurations, which may still contain minor errors.

| Segment ID | Preferred configurations | Rationale |
|---:|---|---|
| 27 | No clear preference | All convey a question; the difference is mainly between how to play and how to do something. |
| 97 | No clear preference | Both burnt and damaged by burning are acceptable. |
| 100 | No clear preference | Highly regarded after death; differences in the wording of degree. |
| 112 | No clear preference | The reference to a light or electrical circuit is insufficiently clear. |
| 118 | H3 | A self-directed question followed by a decision to try something; 「那就試著」 (then try) fits the context better. |
| 147 | No clear preference | ちょっと is split across segments; none reliably reconstructs it. |
| 282 | No clear preference | Differences in sentence-final particles. |
| 297 | Baseline, H3 | Popular among children, rather than the children themselves being popular. |
| 299 | No clear preference | Refers to one’s own activity or group; none expresses this clearly. |
| 308 | No clear preference | Wording differences. |
| 320 | H6, H8 | 舐められてそう suggests appearing likely to be looked down on, rather than an event that has already occurred. |
| 345 | No clear preference | All retain the fragment 屋 from the split word. |
| 381 | No clear preference | None clearly conveys that even a marginal result is still a negative score. |
| 420 | Baseline, H6, H8 | C incorrectly combines stepping on the carpet with walking back. |
| 465 | No clear preference | Differences in tone. |
| 479 | No clear preference | て is the ending of 買ってきて; all mistranslate it as an interjection. |
| 594 | No clear preference | Wording differences. |
| 644 | No clear preference | Intestines/gut are understandable in the sausage context; none explicitly identifies the sausage casing. |
| 654 | H3, H6, H8 | The streamer is stepping away from streaming, not retiring from an ordinary career. |
| 659 | H3, H6, H8 | In the gaming context, やる means to play. |
| 665 | No clear preference | The source is fragmented; none reliably reconstructs it. |
| 691 | H3, H6, H8 | 不思議 means strange, not curious. |
| 720 | No clear preference | None explicitly translates する側 as the person making the marriage proposal. |
| 776 | H3, H6, H8 | The postposed めっちゃ modifies liking; D leaves an incomplete intensifier. |
| 803 | No clear preference | Differences in subject omission. |
| 812 | No clear preference | Both filler and filling machine are acceptable. |
| 997 | H3, H6, H8 | でしょ is split; 吧 better matches the inference in the preceding sentence. |
| 1010 | H3, H6, H8 | バーバママ is a character name, not a grandmother. |
| 1021 | No clear preference | Differences in subject choice. |
| 1067 | Baseline, H3 | 暗い部 + 屋 refers to a room, not a shop. |
| 1128 | No clear preference | It is unclear whether the reference is to manga serialization or anime broadcasting; no forced ranking. |
| 1232 | No clear preference | Differences in tone. |
| 1238 | H3, H6, H8 | A adds an unsupported second-person pronoun, 「你」 (you). |
| 1239 | No clear preference | Wording differences. |
| 1329 | No clear preference | Differences in repetition and tone are insufficient to establish a substantive preference. |
| 1355 | No clear preference | Whitespace differences. |
| 1489 | H3, H6, H8 | The source explicitly questions whether taste is the issue; 「不合胃口」 is overly restrictive. |
| 1582 | No clear preference | Wording differences. |
| 1604 | No clear preference | Wording differences. |
| 1657 | Baseline, H3, H6 | D adds an unnecessary 「才」 and a sense of incompleteness. |

### 5. Conclusion and Practical Configuration Recommendations

**Source-only H3 is provisionally recommended as the default, with H6 as an optional longer-context configuration; this does not establish H3 as the best-performing configuration.** H3 already corrects several semantic, character-reference, and omitted-subject errors observed in Baseline. H6 provides additional source clues and performs better in some examples, but does not demonstrate a clear overall quality gain. The latency difference between the two is small in this benchmark environment, so H6 is also a reasonable candidate for the default if actual livestream content involves longer-range cross-sentence references, topic dependencies, or pronoun resolution. There is insufficient evidence that H8 outperforms H3/H6, and no comparable serial performance records are available for H8. These recommendations are based on the existing results and have not yet been revalidated against the outputs of the new four-way benchmark.

For this corpus, addressing ASR segments split at hard boundaries, such as `ちょ / っと`, `部 / 屋`, and `買ってき / て`, may be more worthwhile than simply increasing the history length. More appropriate segmentation, merging adjacent segments, or introducing an acceptable short delay may reduce semantic errors. These methods were not tested here, so their benefits cannot be quantified.

To rigorously determine the optimal history length, rerun H0/H3/H6/H8 using the new script with the same model version, server, input, and fixed-window rules, then recalculate statistics and perform blinded evaluation on the resulting outputs. Measure performance separately in serial mode using the same parameters. The new output already records history lengths, token counts, and timings, and history IDs can be reconstructed from the fixed-window rule. Additional export functionality is needed to preserve complete token IDs, raw HTTP responses, or unprocessed `raw_translation` values. Ideally, include data from different livestreams, topics, and speakers; use independent, blinded human or multi-rater semantic evaluation; retain ties; and apply a cluster bootstrap to paired results by contiguous topic or passage. Where necessary, annotate ASR and segmentation errors separately to avoid attributing upstream errors to translation quality. Review can prioritize the 708 segments where H3/H6 outputs differ (the remaining identical outputs can be counted as ties), but any sampled or stratified evaluation must be weighted according to the proportions in the full corpus to estimate the overall difference. The old H8 or Baseline outputs must not be treated as gold references for BLEU/chrF calculations and subsequent claims of quality improvement.

### 6. Result Paths and Reproducibility

#### 6.1 Benchmark Script and Outputs

Default directory structure:

```text
└── history_context/
    ├── plamo_history_context_bench.py
    ├── history_context.ja.txt
    ├── history_context.zh-TW.txt
    └── results_source_only_history_vs/
        ├── comparison.jsonl
        └── results.csv
```

| File | Description |
|---|---|
| [`plamo_source_only_history_vs.py`](history_context/plamo_source_only_history_vs.py) | Four-configuration fixed-window benchmark, server management, PFML3 prompt construction, and result export |
| [`history_context.ja.txt`](history_context/history_context.ja.txt) | Japanese source text; each non-empty line is one translation segment |
| [`history_context.zh-TW.txt`](history_context/history_context.zh-TW.txt) | Traditional Chinese reference translation |
| [`results_source_only_history_vs/comparison.jsonl`](history_context/results_source_only_history_vs/comparison.jsonl) | One JSON record per segment, containing `segment_id`, `line_no`, `source`, `previous_sources` (up to 8 segments), `history_h3`, `history_h6`, `history_h8`, and the flattened translations from all four configurations |
| [`results_source_only_history_vs/results.csv`](history_context/results_source_only_history_vs/results.csv) | One record per segment per configuration, containing the translation, history length, prompt/history/generated token counts, request latency, prompt evaluation/generation timings, and error fields |

If the source text still contains 1,679 non-empty segments, `comparison.jsonl` is expected to contain 1,679 records and `results.csv` 6,716 data rows (excluding the header). The files are encoded in UTF-8 and UTF-8 with BOM, respectively, and are written only after all four configurations finish. Rerunning the benchmark with the same output directory overwrites files with the same names.

In the CSV, `history_tokens` is the difference in `prompt_tokens` relative to Baseline for the same segment. It includes the protocol overhead of the additional PFML3 context element and is not simply the token count of the history text. Errors should be identified using `stop_type`, `context_exhausted`, `output_limit`, `empty`, `protocol_error`, and `error`. The new script always writes `ok` in `status`, even in cases of context overflow, so `status` alone cannot be used to determine success. `raw_translation`, `cache_tokens`, `truncated`, and complete history IDs are not independently exported in these two files (truncation is reflected in fields such as `context_exhausted`).
