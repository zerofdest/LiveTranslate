# Hy-MT3-1.8B vs. PLaMo 3 Translate 2B: Translation Benchmark Report

**English (Main)** | [日本語](./hy_mt3_plamo_vs.ja.md) | [简体中文](./hy_mt3_plamo_vs.zh.md) | [繁體中文](./hy_mt3_plamo_vs.zh-TW.md)

**Japanese → Traditional Chinese | Live-stream ASR segments | Source-only history = 3**

Test data date: 2026-12-23

## Summary

This report compares the two models on the same 1,679 Japanese ASR segments for LiveTranslate's live-subtitle use case. Up to three previous Japanese source segments are provided as context, without previous translations. Reference translations are used only for evaluation and are not supplied to the models.

- Mean end-to-end translation task latency was **85.30 ms** for PLaMo and **90.94 ms** for Hy-MT3, a 6.20% reduction. PLaMo's separate `/tokenize` request averaged 16.76 ms and is included.
- PLaMo's P95 was 133.27 ms, 28.55% lower than Hy-MT3's 186.52 ms. Its P50 was slightly higher, however, and it was faster on only 41.93% of paired segments.
- In a fixed-seed random sample of 80 segments, manual comparison favored PLaMo in 47 cases, Hy-MT3 in 4; 21 were comparable and both had significant shortcomings in 8.
- Hy-MT3 frequently retranslated history, ignored the current sentence, leaked prompt instructions, and mixed in Cantonese. PLaMo's outputs were substantially more reliable in this test.
- This is a practical comparison of two quantized models using their respective prompts, APIs, and sampling settings; **it is not a controlled comparison of model capability at matched precision and sampling settings**.

## 1. File structure and purpose

```text
history_context/
├── hy_mt3_plamo_history_vs.py
├── history_context.ja.txt
├── history_context.zh-TW.txt
└── results_hy_mt3_plamo_history_vs/
    ├── comparison.jsonl
    └── results.csv
```

| File | Purpose |
|---|---|
| `hy_mt3_plamo_history_vs.py` | Test entry point; starts local llama-server instances, translates segments, and exports comparison results. |
| `history_context.ja.txt` | Japanese ASR source segments; each nonblank line is a translation task, with original line numbers retained. |
| `history_context.zh-TW.txt` | Traditional Chinese reference translations aligned by source line number, used only for manual evaluation. |
| `results_hy_mt3_plamo_history_vs/comparison.jsonl` | Both model outputs and actual history for each Japanese segment, suitable for direct comparison. |
| `results_hy_mt3_plamo_history_vs/results.csv` | One record per segment and model, including complete output, latency, token counts, stop reason, and anomaly flags. |

Data validation: The reference file has 1,681 lines, with lines 311 and 611 blank. The JSONL contains 1,679 valid segments, and `line_no` aligns with the references. The CSV contains 3,358 records (1,679 per model), with no duplicate model/segment pairs. All records for both models are marked `ok`. The original Japanese file was not separately included in the materials assembled for this report; source and history were taken from the JSONL. The test script is based on the supplied version, while latency statistics use the CSV regenerated with corrected end-to-end task timing. All 1,679 records in the old and new JSONL files and the corresponding model outputs in the CSV match record by record, so the original quality evaluation remains unchanged. The results alone cannot independently verify the script version, actual CLI overrides, llama.cpp build, GPU, driver, or thermal state. The settings below are defaults verifiable in the script.

### 1.1 JSONL fields

- `segment_id`: Consecutive IDs starting at 1, skipping blank lines.
- `line_no`: Actual line number in the original text file, used for reference alignment.
- `source`: Current Japanese segment.
- `previous_sources`: Up to three preceding nonblank Japanese segments.
- `history_segments`: Number of history segments actually used.
- `hy_mt3`, `plamo`: Model outputs. Newlines are replaced by spaces on export, so JSONL cannot be used to assess newline anomalies in the original output.

### 1.2 CSV fields

| Field | Definition |
|---|---|
| `line_no`, `segment_id`, `source`, `mode` | Original line number, segment ID, Japanese source, and model. |
| `status`, `translation`, `history_segments` | Status, translation with internal newlines preserved, and number of history segments. |
| `prompt_tokens`, `generated_tokens` | Input and output token counts; tokenizers differ between models. |
| `elapsed_ms` | Complete single-task duration measured by Python `perf_counter`, including history extraction, prompt construction, tokenization, translation HTTP round trip, and retrieval of the translation. |
| `request_ms` | Final translation HTTP round-trip time (`/chat/completions` for Hy-MT3, `/completion` for PLaMo), corresponding to the old `elapsed_ms` for successful requests. |
| `tokenize_ms` | Round-trip time for PLaMo's separate `/tokenize` request; blank for Hy-MT3, which tokenizes inside the chat API. |
| `prompt_ms`, `generation_ms` | Prompt processing and generation times returned by llama-server. |
| `stop_type` | Generation stop reason; all Hy-MT3 results were `stop` and all PLaMo results were `eos`. |
| `empty`, `protocol_error`, `context_exhausted`, `output_limit`, `error` | Empty output, protocol error, context exhaustion, output limit, and error information. |

## 2. Method

### 2.1 Models and inference settings

| Item | Hy-MT3 | PLaMo |
|---|---|---|
| Model | Hy-MT3-1.8B-Q8_0.gguf | plamo-3-translate-2b-Q4_K_M.gguf |
| Quantization | Q8_0 | Q4_K_M |
| API | /chat/completions | /completion |
| Prompt | Native GGUF chat template (`--jinja`), English instructions | PFML3 source-only structured protocol |
| Temperature | 0.700 | 0 (greedy) |
| Top-p | 0.600 | Not explicitly overridden |
| Top-k | 20 | Not explicitly overridden |
| Min-p | 0.000 | Not explicitly overridden |
| Repeat penalty | 1.050 | Not explicitly overridden |
| Default HTTP port | 18082 | 18083 |

Shared defaults:

- llama-server: `I:\llama.cpp\llama-server.exe`; model directory: `I:\_models`.
- `--parallel 1 --n-gpu-layers 99 --ctx-size 768 --n-predict 384 --no-prefill-assistant --cache-ram 0 --no-context-shift`.
- Every translation HTTP request uses `seed=42`, `cache_prompt=false`, and `stream=false`.
- Default HTTP timeout: 300 seconds. The models run sequentially, rather than being loaded together and competing for GPU resources.
- History consists of at most three Japanese source segments, without prior model outputs or references. Segments 1, 2, and 3 use 0, 1, and 2 previous segments respectively; from segment 4 onward, three are used. Blank lines are not tasks and do not clear history.

### 2.2 Hy-MT3 prompt

```text
[Background Information]
{history}

Please translate the following Japanese text into Traditional Chinese, taking the provided background information into consideration.
Note that you must ONLY output the translated result without any additional explanation.

[Source Text]
{current}
```

Sent as a single user message to `/chat/completions`, with the server applying the GGUF chat template. The Background Information marker is retained even when history is empty. Each request is constructed independently; previous responses are not added to the messages.

### 2.3 PLaMo PFML3 prompt

```text
<|plamo:tag|>dataset<|plamo:msg|>translation
<|plamo:tag|>context<|plamo:msg|>{history}
<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|>ja<|plamo:msg|>{current}
<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|>zh-hant<|plamo:msg|>
```

Up to three previous source segments are joined with newlines; the entire context element is omitted when there is no history. `/tokenize` (`add_special=true`, `parse_special=true`) produces an array of token IDs, which is passed directly to `/completion`. Stop markers are `<|plamo:tag|>` and `<|plamo:bos|>`. Only trailing protocol markers are stripped; other abnormal output is retained.

### 2.4 Reproduction

Run in `history_context/` using Windows PowerShell or CMD:

```powershell
python hy_mt3_plamo_history_vs.py --inspect
python hy_mt3_plamo_history_vs.py
```

Override paths or GPU settings if needed:

```powershell
python hy_mt3_plamo_history_vs.py --server "I:\llama.cpp\llama-server.exe" --hy-model "I:\_models\Hy-MT3-1.8B-Q8_0.gguf" --plamo-model "I:\_models\plamo-3-translate-2b-Q4_K_M.gguf" --data history_context.ja.txt --out results_hy_mt3_plamo_history_vs --gpu-layers 99 --seed 42
```

Procedure:

1. Read the Japanese source as UTF-8, allowing a BOM; skip blank lines and check for PFML3 control markers.
2. Check that both ports are available, start Hy-MT3, wait for `/health`, and perform one warm-up translation.
3. Translate all valid segments in source order, maintaining source-only history and recording results. Do not retry or clear history on blank lines.
4. Shut down Hy-MT3 and confirm that the process has exited before starting PLaMo.
5. Before PLaMo warm-up, verify that each PFML3 special marker maps to a distinct single token.
6. Translate all segments with PLaMo using the same source, order, and history.
7. After both runs, export CSV and JSONL; align with the Traditional Chinese references, calculate latency, and evaluate manually.

An API context-length error is recorded as `skipped/context_exhausted`; other unhandled request errors may abort the run. No such errors occurred in this record.

### 2.5 Latency measurement considerations

This report uses data from a rerun with corrected timing. In `run_mode()`, `elapsed_ms` starts before history extraction and covers prompt assembly, separate tokenization for PLaMo, the translation HTTP round trip, and retrieval of the translation; it stops before recording results and logging. Both models use the same end-to-end task boundary, excluding model loading, warm-up, logging, and file export.

`request_ms` retains the old translation HTTP request timing, while `tokenize_ms` records PLaMo's separate `/tokenize` HTTP latency. Hy-MT3 applies its chat template and tokenization within `/chat/completions`, with no separate `/tokenize` request. Its blank `tokenize_ms` therefore does not mean zero tokenizer computation time.

`request_ms - prompt_ms - generation_ms` estimates other translation-request time, not pure network latency. PLaMo's `tokenize_ms` includes the HTTP round trip and parsing, not just tokenizer computation. `elapsed_ms - request_ms - tokenize_ms` estimates other task-level processing time; for Hy-MT3 the inapplicable separate-request component is treated as no additional request. Total task time is the sum of recorded `elapsed_ms`, excluding server startup/shutdown, warm-up, and file export.

## 3. Latency comparison

### 3.1 Distribution

Percentiles use linear interpolation after sorting. All figures use corrected `elapsed_ms`.

| Metric | Hy-MT3 | PLaMo | PLaMo latency reduction |
|---|---:|---:|---:|
| Mean | 90.94 ms | 85.30 ms | 6.20% |
| P50 | 77.57 ms | 79.91 ms | -3.03% |
| P90 | 155.32 ms | 119.16 ms | 23.28% |
| P95 | 186.52 ms | 133.27 ms | 28.55% |
| P99 | 251.57 ms | 156.64 ms | 37.73% |
| Minimum | 22.39 ms | 21.97 ms | 1.85% |
| Maximum | 523.00 ms | 219.81 ms | 57.97% |
| Total task time | 152.69 s | 143.22 s | 6.20% |

On paired source segments, PLaMo was faster for 704 (41.93%) and Hy-MT3 for 975 (58.07%). The mean paired difference (Hy-MT3 − PLaMo) was 5.64 ms; the median was -4.34 ms.

Including tokenization reduces PLaMo's mean latency advantage to 6.20%, and its P50 is slightly higher. Hy-MT3 is faster in most individual pairs. Nevertheless, PLaMo's P90, P95, P99, and maximum remain substantially lower, which can help control long-tail latency for live subtitles. A lower mean does not imply being faster on most individual segments; see section 6.

### 3.2 Completion within latency thresholds

| Threshold | Hy-MT3 | PLaMo |
|---|---:|---:|
| ≤ 50 ms | 204/1679 (12.15%) | 40/1679 (2.38%) |
| ≤ 100 ms | 1174/1679 (69.92%) | 1287/1679 (76.65%) |
| ≤ 150 ms | 1495/1679 (89.04%) | 1646/1679 (98.03%) |
| ≤ 200 ms | 1619/1679 (96.43%) | 1678/1679 (99.94%) |
| ≤ 250 ms | 1660/1679 (98.87%) | 1679/1679 (100.00%) |

Hy-MT3 has a clear advantage at 50 ms; PLaMo has higher completion rates at thresholds of 100 ms and above.

### 3.3 By Japanese source length

Character counts use Python `len`, including punctuation and whitespace.

| Source characters | Segments | Hy-MT3 mean (ms) | PLaMo mean (ms) |
|---|---:|---:|---:|
| 1–10 | 654 | 66.57 | 67.03 |
| 11–20 | 591 | 89.28 | 83.75 |
| 21–40 | 363 | 123.62 | 109.32 |
| 41–60 | 71 | 162.16 | 143.64 |

For 1–10-character segments the means are close, with Hy-MT3 slightly faster. PLaMo is faster on average across the 11–60-character ranges, with a more pronounced advantage on longer segments.

### 3.4 Latency breakdown

| Metric | Hy-MT3 | PLaMo |
|---|---:|---:|
| Mean input tokens | 95.70 | 52.94 |
| Mean output tokens | 16.58 | 12.72 |
| Mean prompt processing (ms) | 13.50 | 14.98 |
| Mean generation (ms) | 60.59 | 38.28 |
| Generation throughput (tok/s) | 273.59 | 332.20 |
| Other translation HTTP request time, mean (ms) | 16.83 | 15.26 |
| Mean request_ms (ms) | 90.92 | 68.52 |
| Mean separate tokenize_ms (ms) | N/A | 16.76 |
| Other task-level processing, mean (ms) | 0.02 | 0.02 |
| Mean elapsed_ms (ms) | 90.94 | 85.30 |

PLaMo produced 23.29% fewer output tokens on average, with approximately 21.42% higher generation throughput and 36.83% lower generation time. Tokenizers, quantization, and sampling differ, so the token-count difference should not be treated as solely a difference in character length or underlying model capability. Hy-MT3's abnormal retranslation of history also increases generation latency.

PLaMo's separate `/tokenize` request averaged 16.76 ms (P50 17.53 ms; P95 25.23 ms), about 19.65% of mean end-to-end task time. Comparing `request_ms` alone makes PLaMo approximately 24.65% faster, whereas its actual end-to-end mean advantage is only 6.20%. The additional `/tokenize` HTTP round trip is the main reason for the difference.

## 4. Overall translation quality

### 4.1 Manual sampling

A fixed sample of 80 JSONL records was selected with Python `random.Random(42).sample(records, 80)` and compared using the current source, up to three previous segments, and reference translation. Typical anomalies were also selected for targeted analysis. The evaluation prioritizes meaning, instruction following, context, pronouns, terminology, Traditional Chinese, and subtitle naturalness over literal identity.

| Relative manual judgment | Count | Share |
|---|---:|---:|
| PLaMo better | 47 | 58.75% |
| Hy-MT3 better | 4 | 5.00% |
| Comparable | 21 | 26.25% |
| Both have significant shortcomings | 8 | 10.00% |

PLaMo won 47 of the 51 cases with a clear difference. This is a single manual relative assessment, not a formal multi-rater evaluation, and does not establish overall accuracy. The references contain colloquial rewrites, content redistributed across segments, and some truncated endings; they are not the only valid translations. Targeted examples cannot estimate the overall error rate.

### 4.2 Full-dataset screening for anomaly indicators

| Candidate indicator | Hy-MT3 | PLaMo |
|---|---:|---:|
| CSV output contains newlines | 108 (6.43%) | 0 |
| Background information / prompt markers | 9 | 0 |
| Typical Cantonese characters (嘅喺佢咗啲冇咁唔嗰哋嚟乜) | 89 (5.30%) | 0 |
| Translation > twice source length and >15 characters | 126 (7.50%) | 0 |
| Same character repeated ≥5 times consecutively | 5 | 2 |
| Japanese kana retained in output | 58 | 9 |
| Non-`ok` CSV status | 0 | 0 |

These are programmatic screening indicators, not strict error rates. Kana can be part of a proper name, repetition can be onomatopoeia, and a long translation can be justified; each requires source-level review. JSONL flattens newlines, so the newline counts above use CSV.

## 5. Detailed cases

Each case uses `line_no` from the original file. Model outputs are from the CSV, with internal newlines represented by spaces for readability. Japanese source and history, Traditional Chinese reference translations, and model outputs are reproduced as evidence in their original languages.

### 5.1 History leakage and identification of the translation target
#### #50 — Retranslation of history

- **Source:** ウミガメとか飼いたいよね。
- **History:** プラネット ズーやりたいんだよ。なんか水槽とか作れるっぽいんだよな、プラネット ズー2は。1やった時、 ／ うちがそこまでいかなかっただけなのかもしれないけど水槽とかなかったから、 ／ 水槽とか作りたいよね。
- **Reference:** 也想養海龜之類的。
- **Hy-MT3 (254.88 ms):** 想養海龜啊，對吧。好像可以做出水族箱呢，Planted Zoo 2。第一次做那時， 或許只是因為我沒做到那程度而已啦，但因為沒有水族箱， 所以好想做水族箱啊。
- **PLaMo (79.38 ms):** 好想養海龜之類的呢。
**Analysis:** Hy-MT3 correctly translates the sea turtle but also outputs the three previous segments about aquariums and the game; PLaMo translates only the current sentence.
#### #99 — Wrong translation target

- **Source:** そういう偉人が幸せな人生を歩んだかどうかは知らんけど、
- **History:** え、あ、すごい。これ砂で汚れがもうすでに落ちてる。 ／ 確かに脳みそ焼き切れそう。 ／ 世紀の大発明とかね、かっこいいよな。
- **Reference:** 那些偉人到底過得幸不幸福，我是不知道啦，
- **Hy-MT3 (250.31 ms):** 咦，啊，好厲害。這個已經被沙子弄髒了，污漬都掉下來了。 確實，腦袋好像都要燒爛了。 算是世紀大發明呢，真酷啊。
- **PLaMo (80.65 ms):** 雖然不知道那些偉人是否過著幸福的人生，
**Analysis:** Hy-MT3 ignores whether the great people were happy and outputs the three previous segments. PLaMo preserves the current sentence’s meaning.
#### #104 — Leakage triggered by a short utterance

- **Source:** あっ
- **History:** てかそっからスタートして発展していろんなもの出来上がってるし。 ／ LEDとか見せたら卒倒すんじゃない？ ／ UVライトを使って。
- **Reference:** 啊。
- **Hy-MT3 (202.83 ms):** 欸，從那個開始發展，到處都做出各式各樣的東西了啊。 要是拿出LED之類的，你會暈倒吧？ 用UV燈就得了。
- **PLaMo (52.09 ms):** 啊
**Analysis:** Although the current input is only an interjection, Hy-MT3 also translates the previous material about LEDs and UV lights.
#### #139 — Omission of a short fragment

- **Source:** こんな気軽に
- **History:** こういうとこで、うちは創造性を養っていかないと、 ／ 小学生の時に養われなかった部分を ／ ここで埋めていくゲーム体験で大人になってからも
- **Reference:** 可以這麼輕鬆地
- **Hy-MT3 (219.56 ms):** 在這種地方，我們得培養創造力， 小學時沒有被培養到的部分， 就靠這裡的遊戲體驗來填補， 大人成長之後也會如此。
- **PLaMo (71.34 ms):** 這麼輕鬆地
**Analysis:** Hy-MT3 retranslates three previous segments about cultivating creativity rather than the current fragment, “so casually.”
#### #210 — Long history repeated

- **Source:** 夜間外科手術とかから。
- **History:** 雰囲気あっていいよね ／ 1853年、石油ランプの明かりを使った世界初の夜間外科手術が行われた。だって。 ／ 言うてまだ200年経ってないんだね。
- **Reference:** 從有夜間外科手術到現在。
- **Hy-MT3 (216.93 ms):** 有氛囲氣也挺好呢。 1853年，世界首例使用石油燈的光線進行夜間手術就完成了。就是啊。 說起來，都才過了200年而已呢。
- **PLaMo (60.03 ms):** 從夜間外科手術之類的。
**Analysis:** Hy-MT3 outputs the description of nighttime surgery in 1853. PLaMo is more faithful to the current incomplete fragment.
#### #872 — Failure to follow instructions

- **Source:** 赤白帽って今の小学生でもかぶってんのかな?
- **History:** だからって明日からメンカラ黄色にしますとは言わないから。 ／ そこは我慢しようお互い。 ／ 「小学1年生の帽子」。え、なんか赤白帽子をさ。
- **Reference:** 現在的小學生還會戴紅白帽嗎？
- **Hy-MT3 (221.67 ms):** 有這個啦，但我不會說從明天開始改成梅恩卡拉黃色喔。   那個部分就互相忍耐吧。   「小學一年級的帽子」。咦，好像是指紅白帽子啊。
- **PLaMo (89.58 ms):** 現在的小學生還會戴紅白帽嗎？
**Analysis:** Hy-MT3 outputs the earlier topic and omits the current question about red-and-white caps.
#### #1108 — Background marker leakage

- **Source:** 今考えたら何であの絵本が好きだったんだ?
- **History:** おくりもの』、何であんなに好きだった？ ／ そんな明るい話でもないんだよな何かみんなの相談役をやってるアナグマのおじさんがいて、 ／ そのおじさんが死んじゃうっていう話なんだよね。
- **Reference:** 現在想想，我以前為什麼會喜歡那本繪本啊？
- **Hy-MT3 (282.18 ms):** [背景資訊] 『贈與物』，為什麼那麼喜歡啊？ 其實也不是什麼特別亮眼的故事啦，有個像旱獭的大叔在當大家的諮詢專員， 然後就是說那個大叔會死的這件事呢。
- **PLaMo (103.21 ms):** 現在想想，為什麼那本繪本那麼喜歡呢？
**Analysis:** Hy-MT3 retranslates the previous picture-book discussion instead of translating the current question, and includes a background marker.
#### #1117 — Prompt leakage

- **Source:** いろんなラーメンを試行錯誤して作ってたんだけどあのラーメンの麺をストロー状にして、
- **Reference:** 他們一直試做各種拉麵，把拉麵的麵條弄得像吸管一樣，
- **Hy-MT3 (265.88 ms):** 根據提供的背景資訊，請將下列日語文本翻譯成繁體中文： [來源文本] 我經過試錯做出各式各樣的拉麵，但是把那款拉麵的麵條弄成吸管狀，
- **PLaMo (133.25 ms):** 我當時一直在嘗試各種拉麵，但把那款拉麵的麵條做成吸管狀，
**Analysis:** Hy-MT3 outputs the translation instruction and source marker. Both translations could better resolve the implied subject.
#### #1152 — Key number omitted

- **Source:** 1740年だって。
- **History:** シャレこきすぎてないこれ。 ／ 本当にこれ昔にあったの。 ／ おしゃれすぎるよなこれ。
- **Reference:** 上面寫 1740 年。
- **Hy-MT3 (128.00 ms):** 連續出錯到爆耶。 這真的是以前就有的啊。 超有型吧這個。
- **PLaMo (82.06 ms):** 說是 1740 年。
**Analysis:** Hy-MT3 retranslates history and omits the year 1740.
#### #1487 — Single-word input, history retranslation, and Cantonese

- **Source:** 柿
- **History:** うちが喜んで食べるからママがめちゃくちゃ柿買ってくる。 ／ 嬉しい。 ／ 柿マジうまい。
- **Reference:** 柿子，
- **Hy-MT3 (152.77 ms):** 柿我哋好鍾意食，所以媽咪會買好多柿。好開心。柿真係好美味。
- **PLaMo (46.53 ms):** 柿子
**Analysis:** The current input is only “persimmon,” yet Hy-MT3 translates the earlier discussion of the speaker’s mother buying persimmons.
### 5.2 Word meaning and gaming terminology
#### #4 — Proper name

- **Source:** リシャイン。
- **Reference:** 《拾光修復》。
- **Hy-MT3 (42.04 ms):** 改良。
- **PLaMo (65.62 ms):** Reshine。
**Analysis:** PLaMo identifies Reshine as a title; Hy-MT3 mistakes it for an ordinary word meaning “improvement.”
#### #23 — Game abbreviation

- **Source:** 確かにバイオでやったな。
- **Reference:** 對耶，我在《惡靈古堡》裡玩過。
- **Hy-MT3 (73.64 ms):** 確實，你用生物學的方法做過呢。
- **PLaMo (87.66 ms):** 確實在 Bio 裡玩過呢。
**Analysis:** バイオ refers to Biohazard. Hy-MT3 mistakes it for biology; PLaMo retains “Bio” but does not use the localized title.
#### #943 — Cultural proper name

- **Source:** 最初に目にするヒーローってアンパンマンなんかなやっぱり。
- **Reference:** 大家最早接觸的英雄，果然還是麵包超人嗎？
- **Hy-MT3 (90.94 ms):** 最先見到的英雄大概就是安帕曼吧，果然。
- **PLaMo (106.76 ms):** 第一個看到的英雄，果然還是像麵包超人之類的吧。
**Analysis:** PLaMo identifies Anpanman using the established Chinese name; Hy-MT3 transliterates it instead.
#### #1209 — Chess terminology

- **Source:** あこいつがビショップなんや。
- **Reference:** 啊，原來這傢伙是主教。
- **Hy-MT3 (65.79 ms):** 這個傢伙就是ビショップ啊。
- **PLaMo (75.58 ms):** 啊，這家夥就是 Bishop 啊。
**Analysis:** Neither uses 主教, the standard Taiwanese Chinese term for bishop; PLaMo at least identifies the English word “Bishop.”
#### #1235 — Contextual disambiguation

- **Source:** ナイト。
- **History:** ナイトなくない？ ／ あ、1個しかない。 ／ 右側にあるわ。
- **Reference:** 馬。
- **Hy-MT3 (47.61 ms):** 夜。
- **PLaMo (59.84 ms):** 騎士。
**Analysis:** The intended meaning is the chess piece “knight,” not “night.” PLaMo’s 騎士 is understandable, but 馬 matches the reference terminology better.
#### #1290 — Chess terminology

- **Source:** クイーン強すぎじゃね?
- **History:** いいねえ ／ 「駒のサイズで強さが分かるようになってる」。 ／ あっそうなの?
- **Reference:** 皇后也太強了吧？
- **Hy-MT3 (67.91 ms):** 女王實在太強了吧？
- **PLaMo (66.99 ms):** 皇后是不是太強了？
**Analysis:** 皇后 is more appropriate than 女王 for the chess queen in this context.
#### #543 — Ingredient identification

- **Source:** でも肉じゃないよなと思ってツナにした。
- **Reference:** 可是又覺得不適合加肉，就加了鮪魚。
- **Hy-MT3 (105.63 ms):** 不過不是肉啦，於是就選了金槭蝦。
- **PLaMo (91.83 ms):** 但想著不是肉，所以選了鮪魚。
**Analysis:** ツナ means tuna; Hy-MT3 generates an anomalous ingredient name.
#### #571 — Ingredient identification

- **Source:** パクチーが食卓に並ぶことないから。
- **Reference:** 因為餐桌上根本不會出現香菜。
- **Hy-MT3 (91.55 ms):** 因為沒有用過薑黾上桌的。
- **PLaMo (76.91 ms):** 因為餐桌上根本不會有香菜。
**Analysis:** パクチー means cilantro; Hy-MT3 produces an anomalous term.
#### #1304 — Ingredient identification

- **Source:** もやしナムル食いて。
- **Reference:** 好想吃韓式涼拌豆芽菜。
- **Hy-MT3 (91.11 ms):** 吃點小黃瓜韓式拌菜。
- **PLaMo (78.53 ms):** 想吃豆芽拌菜。
**Analysis:** もやし means bean sprouts, not cucumber. PLaMo could additionally specify the Korean-style preparation.
#### #1521 — Interference from history

- **Source:** あ、ビワも好きよ。
- **History:** やっぱ柿ってなんかみんなからするとちょっと地味な感じがするのかもしれないんですけど、 ／ あいつって実は主役を張れるあのポテンシャルはあるんですよ。 ／ 柿って食うことあんまないもんなそもそも。
- **Reference:** 啊，我也愛枇杷。
- **Hy-MT3 (80.09 ms):** 啊，我也喜歡柿呢。
- **PLaMo (80.52 ms):** 啊，我也喜歡枇杷喔。
**Analysis:** The history concerns persimmons, but the current sentence switches to loquats. Hy-MT3 mistranslates the new noun as persimmon.
### 5.3 Semantic disambiguation and context
#### #12 — Polysemy

- **Source:** ああ裏か。
- **Reference:** 喔，是背面啊。
- **Hy-MT3 (69.42 ms):** 啊，是內幕嗎？
- **PLaMo (70.40 ms):** 啊，是後面啊。
**Analysis:** When dismantling an object, 裏 means its back or reverse side, not “inside information.”
#### #468 — Idiomatic meaning

- **Source:** 壁寂しくないし。
- **Reference:** 牆也不會空蕩蕩的。
- **Hy-MT3 (54.22 ms):** 牆上不寂寞啊。
- **PLaMo (83.06 ms):** 牆面也不會顯得空曠。
**Analysis:** 寂しい describing a wall means that it looks empty or bare; PLaMo renders the meaning naturally.
#### #781 — Negation reversed

- **Source:** めっちゃ見返したりはしないかもな。
- **Reference:** 我可能也不太會重看。
- **Hy-MT3 (83.01 ms):** 可能會很頻繁回頭看喔。
- **PLaMo (69.66 ms):** 可能不會經常回看吧。
**Analysis:** Hy-MT3 drops しない, changing “probably will not rewatch often” into “probably will rewatch often.”
#### #820 — Negative question

- **Source:** これじゃない?
- **Reference:** 不是這個嗎？
- **Hy-MT3 (38.90 ms):** 這樣不對吧？
- **PLaMo (67.65 ms):** 不是這個嗎？
**Analysis:** The source asks whether this is the correct item, not whether an action is wrong.
#### #1133 — Conan context

- **Source:** うちが漫画とかアニメに関心をまだ持ってる持ってられる年齢の時にちゃんと新一に戻ってく
- **History:** ドラえもんもいつまでやっとんねんってぐらいずっとやってるもんな ／ コナンとかさ、うちが生きてる間にちゃんと新一に戻るんか？ ／ と不安さえ覚えてくる。
- **Reference:** 在我還對漫畫和動畫有興趣、還有興趣看的年紀，他到底能不能順利變回新一啊？
- **Hy-MT3 (150.48 ms):** 在我還對漫畫或動畫有興趣、或者還能保持興趣的年紀時，就已經好好回去了新一那裡。
- **PLaMo (149.18 ms):** 在我還對漫畫或動畫感興趣、還能對此感興趣的年紀時，他能好好地變回新一嗎？
**Analysis:** PLaMo correctly understands that Conan would turn back into Shinichi; Hy-MT3 translates it as returning to where Shinichi is.
#### #1517 — Figurative meaning

- **Source:** 柿だけ浮いてる気がする。
- **History:** わざわざスイカを選ぶことはないかな? ／ ぐらい。 ／ わざわざあって選ぶなら桃とマスカットと柿かな?
- **Reference:** 感覺只有柿子格格不入。
- **Hy-MT3 (85.25 ms):** 我覺得柿好像是浮在表面的。
- **PLaMo (81.64 ms):** 感覺只有柿子格格不入。
**Analysis:** 浮いている means “standing out” or “being out of place” here, not physically floating.
#### #1469 — Mental state

- **Source:** なんか無心で何かをするのって結構さ。
- **Reference:** 我覺得放空做事情啊。
- **Hy-MT3 (100.90 ms):** 有點什麼事做著呢，其實還蠻有趣的。
- **PLaMo (105.63 ms):** 總覺得，能忘我地做某件事，還挺不錯的。
**Analysis:** PLaMo preserves the idea of doing something absent-mindedly or becoming absorbed, though “zoning out” may fit casual gaming better.
### 5.4 Chinese register and abnormal generation
#### #31 — Cantonese mixing

- **Source:** 砂なのかな。
- **Reference:** 這是沙子嗎？
- **Hy-MT3 (36.91 ms):** 大概係沙吧。
- **PLaMo (52.02 ms):** 是沙子嗎？
**Analysis:** Hy-MT3’s 係 is Cantonese and does not fit the usual Taiwanese Traditional Chinese subtitle register.
#### #94 — Cantonese and person

- **Source:** うちも電球を最初に灯した人間になりたい
- **Reference:** 我也想當第一個點亮燈泡的人。
- **Hy-MT3 (95.96 ms):** 我哋都想成為最早點燃燈泡嘅人啊
- **PLaMo (98.63 ms):** 我也想成為第一個點亮燈泡的人
**Analysis:** The speaker’s うち refers to “I,” not Cantonese 我哋 (“we”).
#### #229 — Cantonese particle

- **Source:** 500年だよ
- **Reference:** 五百年耶。
- **Hy-MT3 (31.37 ms):** 500年喇
- **PLaMo (87.16 ms):** 是 500 年喔
**Analysis:** The Cantonese particle 喇 differs from the Taiwanese Chinese particles 耶 or 喔.
#### #922 — Cantonese mixing

- **Source:** 知らんわ。
- **Reference:** 我不知道啦。
- **Hy-MT3 (60.66 ms):** 我唔知啊。
- **PLaMo (63.16 ms):** 我不知道。
**Analysis:** 唔知 is Cantonese and does not match the intended Mandarin Traditional Chinese output.
#### #924 — Slowest case

- **Source:** 「小学生男子とおしゃべりできない」。えっ、最近の小学生男子ってウルトラマン見んの？
- **History:** 逆に。 ／ 知らんわ。 ／ なんやそれ。
- **Reference:** 「你沒辦法跟小學男生聊天。」欸，現在的小學男生會看超人力霸王嗎？
- **Hy-MT3 (523.00 ms):** 「唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸唸」唔，唔知唔知啊。咦？最近嘅小學男仔會唔會唔會睇超人啊？
- **PLaMo (134.04 ms):** 「跟小學男生聊不起來」。欸，最近的小學男生也會看超人力霸王嗎？
**Analysis:** Extensive repetition of 唸 and Cantonese mixing make the output unusable.
#### #1276 — Repetitive generation

- **Source:** そんなミームあるんや。
- **Reference:** 還有這種迷因喔。
- **Hy-MT3 (122.86 ms):** 有咁個梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗梗
- **PLaMo (86.38 ms):** 竟然有這種迷因啊。
**Analysis:** The character 梗 loops repeatedly, producing an incorrect subtitle and longer latency.
#### #2 — Colloquial meaning

- **Source:** 昨日はしっぽりやるつもりがしっぽりゲーじゃなかったから、
- **Reference:** 昨天本來想悠閒地玩一下，結果那遊戲一點都不悠閒，
- **Hy-MT3 (119.05 ms):** 昨天本來打算好好玩一場，但結果不是那種好好玩遊戲的感覺啊。
- **PLaMo (111.12 ms):** 明明打算昨天悠閒地度過，結果卻不是悠閒遊戲，
**Analysis:** Here しっぽり means playing in a relaxed, leisurely way. PLaMo is closer, though still somewhat literal.
#### #66 — Everyday context

- **Source:** 図工とかマジで適当にやってたわ。
- **Reference:** 我以前上美勞課真的超隨便。
- **Hy-MT3 (90.18 ms):** 做手工之類的，真的就是隨便來搞的。
- **PLaMo (84.58 ms):** 美術課之類的，我真的是隨便應付的。
**Analysis:** 図工 refers to elementary-school arts and crafts; neither model is as natural as the reference.
#### #14 — Colloquial phrasing

- **Source:** ゲーム側にどれから外すかを決められてて納得いかない。
- **Reference:** 遊戲擅自決定要先拆哪個，我不服。
- **Hy-MT3 (102.05 ms):** 遊戲方已決定要從哪裡剔除，我不太能接受。
- **PLaMo (113.55 ms):** 遊戲方決定了要先把哪個拿掉，我不認同。
**Analysis:** PLaMo retains the idea that the game decides which item to remove first; the reference’s 我不服 better captures the speaker’s tone.
### 5.5 Cases favoring Hy-MT3
#### #143 — Colloquial tone

- **Source:** そんなわけねえだろ。
- **Reference:** 哪有可能啊。
- **Hy-MT3 (52.26 ms):** 怎麼可能啊。
- **PLaMo (74.98 ms):** 怎麼可能吧。
**Analysis:** Hy-MT3’s 怎麼可能啊 is more natural than PLaMo’s 怎麼可能吧.
#### #188 — Time relation

- **Source:** 大人になってから思い出して。
- **History:** すいません、どこが塗れてないんですか、これ。僕は。 ／ うんあっそううちも小学生だったけど、うちはその時別になんかそんな何も思わんかったよな。 ／ 今考えてみたらおもろいなって
- **Reference:** 是長大之後回想起來才這樣覺得。
- **Hy-MT3 (65.62 ms):** 長大之後才回想起來。
- **PLaMo (87.04 ms):** 等成年後再想起來吧。
**Analysis:** PLaMo mistranslates a recollection after growing up as a future suggestion.
#### #328 — Uncertainty

- **Source:** 確か。
- **History:** やっぱ大人っぽい ／ だけでやっぱちょっと身構えちゃうやん子供は。 ／ 確かに、てかはなびだって下いるって言ってたもんな、
- **Reference:** 我記得是。
- **Hy-MT3 (58.50 ms):** 應該是。
- **PLaMo (58.82 ms):** 沒錯。
**Analysis:** Hy-MT3’s 應該是 better preserves the uncertainty of 確か; PLaMo’s 沒錯 is too certain.
#### #442 — Colloquial phrasing

- **Source:** いや、うろ覚え。
- **Reference:** 唉，記不太清楚。
- **Hy-MT3 (75.65 ms):** 呃，記憶不太清楚。
- **PLaMo (75.26 ms):** 不，記憶模糊。
**Analysis:** 記不太清楚 is more natural in conversation than 記憶模糊.
#### #920 — Intent of the question

- **Source:** なんで知ってると思うんだよ。
- **Reference:** 你怎麼會覺得我知道啊？
- **Hy-MT3 (72.69 ms):** 你怎麼會覺得我知道啊？
- **PLaMo (74.05 ms):** 你以為我怎麼會知道啊？
**Analysis:** Hy-MT3 matches the reference; PLaMo slightly shifts the tone and intent.
#### #1574 — Recovering an omitted noun

- **Source:** いやだってあのむにゅってしてる生じゃないよ乾燥してるやつだよカリカリしてるやつ
- **History:** 「虫系勘弁」。うわ、でもうち虫ちょっと食べてみたいけどな、あの、 ／ ミールワームみたいなあのカリッてしてる白いちっちゃい幼虫みたいなやつあれぐらいなら食 ／ べてみたい。なんかナッツの味がするっていうじゃんね。
- **Reference:** 不是啦，不是要吃軟趴趴的生蟲喔。是乾燥過的，脆脆的那種。
- **Hy-MT3 (118.13 ms):** 呃，但那不是軟趴趴的生蟲啦，是乾燥過的啦，脆脆的那種啦。
- **PLaMo (121.80 ms):** 不，我說那種軟綿綿的不是生的，是乾燥的，是那種酥脆的。
**Analysis:** Hy-MT3 uses the earlier discussion of eating insects to supply “raw insects” and preserve the negation.
#### #95 — Local lexical advantage

- **Source:** 光った瞬間のドパ絶対やばかったでしょ
- **History:** 電球を最初に灯した人ってドパ止まらんかったやろなさすがに ／ ドパすぎない? ／ うちも電球を最初に灯した人間になりたい
- **Reference:** 燈亮起來的那一瞬間，多巴胺一定超誇張。
- **Hy-MT3 (207.07 ms):** 點亮燈泡的剎那那一刻的多巴胺，一定超強烈的吧？果然就是這樣啊 不會太誇張嗎？ 我也想成為第一個點亮燈泡的人啊
- **PLaMo (103.84 ms):** 亮起的那一瞬間，那種快感絕對太強了吧
**Analysis:** Hy-MT3 understands ドパ as dopamine, while PLaMo renders it vaguely as a pleasurable feeling. Hy-MT3 nevertheless retranslates history, making its overall output worse.
### 5.6 Problems shared by both models
#### #55 — Omitted object

- **Source:** 本当にめちゃくちゃないんで。
- **History:** あ、色変えれるんだ。 ／ 適当に選んじゃった。 ／ こういうね、デザインセンスはまあ自慢じゃないけど、
- **Reference:** 我是真的超級沒有。
- **Hy-MT3 (74.34 ms):** 其實都沒有那麼亂啦。
- **PLaMo (81.36 ms):** 真的超級沒辦法啦。
**Analysis:** The history mentions design sense, but neither model correctly recovers “I have no design sense.”
#### #62 — Continuing the previous fragment

- **Source:** が好きだったとかさ
- **History:** そういうデザイン力的なの。 ／ 小学生の時の図工とかさ、 ／ なのかな、
- **Reference:** 比如本來就喜歡上美勞。
- **Hy-MT3 (86.60 ms):** 喜歡那種設計風格的啦。
- **PLaMo (72.35 ms):** 像是很喜歡之類的
**Analysis:** The object of “like” is the arts-and-crafts class; neither model adequately supplies it.
#### #867 — Subject and object confused

- **Source:** ごめんけど青い帽子にしてほしい。
- **History:** 今まで黄色の良さに気づけてなかった。 ／ 「黄色い帽子かぶるね」。 ／ ごめん、一目でファンってわかんないから、
- **Reference:** 所以抱歉啦，我希望你戴藍色帽子。
- **Hy-MT3 (81.76 ms):** 對不起，我想要戴藍色的帽子。
- **PLaMo (96.10 ms):** 不好意思，但請幫我換成藍色帽子。
**Analysis:** The streamer asks viewers to wear blue caps; both models misidentify who should perform the action.
#### #459 — Localization

- **Source:** 「ギャラリーフェイクに行くんや」。
- **Reference:** 「要去《真相之眼》裡的畫廊啦。」
- **Hy-MT3 (46.62 ms):** 「要去 Gallery Fake 啊」。
- **PLaMo (81.67 ms):** 「去 Gallery Fake 吧」。
**Analysis:** Both retain the English title Gallery Fake instead of the established Chinese title used in the reference.
#### #1037 — Work title

- **Source:** ママからもらったからかな、手渡しで。『わすれられないおくりもの』
- **Reference:** 說不定是因為媽媽親手送我的。叫《獾的禮物》。
- **Hy-MT3 (132.84 ms):** 可能是從媽媽那裡得到的吧，是手傳的。《難忘的贈送物》
- **PLaMo (127.27 ms):** 可能是因為是媽媽送的，所以是親手遞給我的。《無法忘懷的禮物》
**Analysis:** Neither identifies the reference’s Chinese book title 《獾的禮物》; PLaMo’s literal rendering also adds an unnecessary causal relationship.
#### #1101 — Internet terminology

- **Source:** 特定班強い。いや、分かる。
- **History:** 「せかいいち おいしいスープ」。 ／ あ、それだわ。 ／ それも好きだったな。
- **Reference:** 考據班也太強。欸，我懂。
- **Hy-MT3 (65.62 ms):** 特定班很厲害。不，我懂。
- **PLaMo (91.83 ms):** 特定班很強。不，我懂。
**Analysis:** Neither renders 特定班 as the “identification/research team”; both mechanically translate いや as “no.”
#### #1119 — Sentence segmentation

- **Source:** 絡むっていうコンセプトのラーメンを作ってて
- **History:** を出す回で ／ いろんなラーメンを試行錯誤して作ってたんだけどあのラーメンの麺をストロー状にして、 ／ あのめちゃくちゃスープと絡むように
- **Reference:** 就是拿這個當點子做了一款拉麵，
- **Hy-MT3 (104.74 ms):** 在製作以「絡む」為概念的那款拉麵時，
- **PLaMo (106.25 ms):** 我當時在做一款以「黏合」為概念的拉麵，
**Analysis:** In this ramen context, 絡む means the noodles pick up the soup, not “adhere” or a word to leave untranslated in Japanese.
## 6. Relationship between history anomalies and latency

Segments are grouped by whether the Hy-MT3 CSV output contains newlines; the PLaMo figures use exactly the same segments.

| Segment category | Count | Hy-MT3 mean latency | PLaMo mean latency | Hy-MT3 mean output tokens | PLaMo mean output tokens |
|---|---:|---:|---:|---:|---:|
| Hy-MT3 multiline | 108 | 181.45 ms | 86.38 ms | 41.83 | 13.21 |
| Hy-MT3 single-line | 1,571 | 84.72 ms | 85.22 ms | 14.84 | 12.68 |

The multiline cases represent only 6.43% of segments, but their paired latency difference totals 10.27 s, approximately 108.38% of the overall net difference in cumulative task time. This exceeds 100% because Hy-MT3 was cumulatively 0.79 s faster on the single-line cases, offsetting part of the multiline difference.

After excluding these 108 cases, Hy-MT3 averages 84.72 ms and PLaMo 85.22 ms, making PLaMo 0.60% slower. With corrected timing, PLaMo's overall mean latency advantage thus comes mainly from the long tail of Hy-MT3 multiline abnormal outputs; end-to-end speeds for ordinary single-line outputs are similar. Multiline output itself is not a definition of error. The actual cases in section 5.1 demonstrate substantial retranslation of history, making abnormal output an important source of latency.

## 7. Overall assessment

The line numbers for the relative comparison are listed below to facilitate review of the source and translations.

- **PLaMo better (47):** 14, 66, 89, 94, 164, 179, 192, 210, 229, 256, 395, 409, 453, 468, 478, 503, 543, 571, 594, 699, 738, 778, 781, 868, 922, 931, 943, 1133, 1152, 1185, 1209, 1235, 1290, 1304, 1312, 1388, 1432, 1439, 1445, 1469, 1497, 1511, 1519, 1521, 1566, 1653, 1660
- **Hy-MT3 better (4):** 143, 199, 328, 442
- **Comparable (21):** 52, 162, 190, 207, 286, 449, 459, 565, 602, 692, 707, 750, 862, 1212, 1239, 1269, 1333, 1357, 1557, 1586, 1655
- **Both significantly deficient (8):** 55, 62, 320, 743, 867, 1037, 1101, 1119

Hy-MT3 not only translated less effectively than PLaMo, but also produced more abnormal outputs.

Japanese–English translation in both directions is a primary optimization target for PLaMo 3 and is expected to perform better than Japanese–Chinese. If you need to test it, change the languages yourself.

Moreover, Hy-MT3's abnormal outputs were particularly conspicuous in this test. In my view, this goes beyond an ordinary comparison of translation quality; regardless of language direction, I do not expect much difference in this kind of abnormal output, apart from the special case of Cantonese mixing.

Based on this test and my related experience, my subjective conclusion is that there is no need to use Hy-MT3 for translation among Chinese, Japanese, and English.
