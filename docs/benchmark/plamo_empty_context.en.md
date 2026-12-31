# Should the `context` field be omitted when it is empty?

**PLaMo 3 Translate 2B · #1446** Japanese → Traditional Chinese · Single-variable PFML3 comparison

**Omit the field when the combined scene description and source history form an empty string.** We compared six pairs of requests across two batches using one Japanese input. With the empty field present, all six outputs looped until they reached the 384-token limit. With the field omitted, all six stopped on their own after 64 tokens.

| Metric | A · Empty field | B · Field omitted |
| --- | ---: | ---: |
| Input tokens | 53 | 50 |
| Requests with a long loop | 6/6 | 0/6 |
| Output tokens per request | 384 | 64 |
| Total time for six requests | 7,020.62 ms | 1,267.61 ms |

Omitting the field reduced total time for the six requests by **81.94%**. All six pairs used the same sentence. They establish repeatability for this case but cannot predict the time saved on other inputs.

## 1. The only difference between the requests

Both requests had an empty scene description and no source history. A (`H0`) included `<|plamo:tag|>context<|plamo:msg|>` immediately before the `input` tag. B (`OMIT`) went directly from `dataset` to `input`. Removing just those markers from A made the request bodies identical in all six pairs.

**A · Empty field**

```text
<|plamo:bos|><|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>context<|plamo:msg|><|plamo:tag|>input…
```

**B · Field omitted**

```text
<|plamo:bos|><|plamo:tag|>dataset<|plamo:msg|>translation<|plamo:tag|>input…
```

Both prompts convey the same amount of context. The empty field adds three tokens and shifts every subsequent token. This comparison isolates the effect of including the field, but it cannot separate the effect of the markers from that of the position shift.

**Japanese source** · All 76 characters are reproduced exactly as transcribed by the ASR system.

> このライフいつもギリギリやみつきになってく日に日にクリティカルヒラストカツキット普通にカツキムリダッツするスピードビーチなほどにビットしとけビットジョー

**Inference settings** PLaMo 3 Translate 2B Q4_K_M on llama.cpp `b13368-7b923e60a`, temperature 0, one slot, a 768-token context window and a 384-token output limit. Every included request set `cache_prompt=false` and reported `cache_n=0`. No context truncation occurred.

## 2. The outputs diverged at character 36

The first 35 characters match, ending in `簡直像是卡`. At position 36, A continues with `通` and later repeats `，快把它刷到極限` 48 times in full. B continues with `茨金里達茲` and returns `stop` after 64 tokens.

Character positions start at 1 and count Unicode code points, including punctuation. Each arm produced identical text in all six runs. The notation `〔phrase〕× count` abbreviates the repeated span in A. Character counts and the first eight digits of the SHA-256 hashes refer to the full outputs.

**A · Empty field** 384 tokens · `length` · 431 characters · SHA-256 `2bde5bc5`

> 這生活總是處於臨界邊緣，越來越上癮，日復一日地陷入臨界狀態，簡直像是卡通般的快節奏〔，快把它刷到極限〕× 48，快把它刷到

**B · Field omitted** 64 tokens · `stop` · 83 characters · SHA-256 `a14f2c42`

> 這生活總是處於臨界邊緣，越來越上癮，日復一日地陷入臨界狀態，簡直像是卡茨金里達茲，快到快到像是 Speed Beach 一樣，就這樣一直 Bit 下去，Bit Joe

B still contains the short repetition `快到快到` and questionable transliterations. Without the audio or a reference translation, the accuracy of the second half remains unknown.

### Most of the time savings came from generation

| Median time (ms) | A · Empty field | B · Field omitted |
| --- | ---: | ---: |
| Full request | 1,166.53 | 210.82 |
| Prompt processing | 15.24 | 14.81 |
| Output generation | 1,132.92 | 184.93 |

The prompt shrank from 53 to 50 tokens, with only a 0.43 ms difference in median prompt processing time. B generated 320 fewer tokens, cutting median generation time by about 948 ms. Subtracting B from A within each pair gave a median saving of **956.28 ms**.

The client measured full request time. Prompt processing and generation times come from the server’s `timings` field. Each row reports its own median. The measurements exclude ASR, server startup and subtitle rendering.

### Timings for all six pairs

Omitting the empty field saved 925.25–1,002.38 ms in every pair. Request IDs retain their original numbering within each batch.

| Batch · round | Request IDs A / B | A (ms) | B (ms) | A − B (ms) |
| --- | :---: | ---: | ---: | ---: |
| 1 · 1 | `01 / 08` | 1,202.42 | 200.04 | 1,002.38 |
| 1 · 2 | `27 / 15` | 1,161.22 | 208.16 | 953.06 |
| 1 · 3 | `42 / 40` | 1,162.60 | 210.68 | 951.92 |
| 2 · 1 | `08 / 02` | 1,141.26 | 216.01 | 925.25 |
| 2 · 2 | `34 / 40` | 1,170.45 | 210.96 | 959.49 |
| 2 · 3 | `45 / 52` | 1,182.67 | 221.76 | 960.91 |

Request A in the first pair of batch 1 was the first inference after server startup. Excluding that pair left five pairs in which A always looped and B always stopped on its own. Total request time still fell by **81.65%**.

### Running the reproduction script

Extract the archive and open CMD or PowerShell in the script folder. Use Python 3.10 or later. The script uses only the standard library, includes the original sentence and starts a local llama.cpp server.

```cmd
py plamo_empty_context.py
```

**The default run sends six translation requests in three pairs.** Only A (H0) and B (OMIT) are compared, in the order A/B, B/A, A/B. There are no extra warm-up requests, retries or early cancellations. The six pairs in this report come from two earlier batches of three rounds each.

These options override the default paths.

| Option | Default path |
| --- | --- |
| `--exe` | `I:\llama.cpp\llama.exe` |
| `--model` | `I:\_models\plamo-3-translate-2b-Q4_K_M.gguf` |

Use `--runs 6` for six pairs (12 requests) in a single run. Use `--plan` to export only the request schedule. A timestamped folder next to the script contains the individual outputs in `results.csv` and loop counts and median times in `summary.csv`.

**Offline verification of all six recorded pairs** uses the bundled CSV without starting the model or measuring new timings.

```cmd
py plamo_empty_context.py --audit plamo_empty_context_pairs.csv
```
