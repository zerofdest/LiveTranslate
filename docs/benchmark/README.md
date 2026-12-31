# Translation, speech recognition and subtitle segmentation benchmarks

LiveTranslate's benchmark reports evaluate segment-by-segment translation of Japanese livestream ASR text into Traditional Chinese and the ASR segmentation parameters used before translation. The Settings → Benchmark tab provides localized summaries and opens the project report directory. The ASR comparison examines possible omissions, repeated text, punctuation and subtitle boundaries in a Japanese livestream.

| Report | What it tests | Result in this workload |
| --- | --- | --- |
| [`hy_mt3_plamo_vs`](hy_mt3_plamo_vs.en.md) | PLaMo 3 Translate 2B and Hy-MT3 1.8B on the same 1,679 segments with up to three prior Japanese source segments. | PLaMo produced more reliable translations in the manual sample and had lower mean and P95 per-task latency. Median latency was slightly higher. |
| [`plamo_history_strategies`](plamo_history_strategies.en.md) | Source-only, previous translations, and bilingual history for PLaMo 3, with a history-free baseline. | Source-only was recommended as a practical default. It gives the model earlier context without feeding prior translation mistakes back into its next prompt. |
| [`plamo_history_values`](plamo_history_values.en.md) | Source-only history capped at 0, 3, 6 or 8 prior segments for PLaMo 3. | Three previous segments were recommended for this workload. |
| [`split_parameters`](split_parameters.en.md) | Japanese ASR comma splitting and minimum remaining length, with a 42-character cap. | A preceding threshold of 18 and minimum remaining length of 5 content characters were recommended. The text simulation produced 498 comma splits and 46 length-limit splits, compared with 631 and 48 for the original 20-character condition. |
| [`plamo_empty_context`](plamo_empty_context.en.md) | An empty context field versus omitting the field for PLaMo 3 on input #1446. | The model looped in all six trials with the empty field and in none with the field omitted. |
| [`idI9Ovc5I2A_Haas_Cohere_review`](idI9Ovc5I2A_Haas_Cohere_review.en.md) | Haas-ja v1.5 and Cohere 2 on 7 hours of Japanese livestream subtitles, covering 15,862 cues. | Strict screening flagged 106 possible omissions in Haas and 58 in Cohere. Among cues of at least 30 characters, 29 in Haas and 484 in Cohere had no common punctuation. |

The [benchmark tab](../../desktop/src/settings/reports.js) lists six reports in English, Traditional Chinese, Simplified Chinese and Japanese. The filename suffixes are `.en.md`, `.zh-TW.md`, `.zh.md` and `.ja.md`. The Traditional Chinese edition of `split_parameters` uses `.zh-tw.md`.

In the model comparison, mean translation task time was 85.30 ms for PLaMo and 90.94 ms for Hy-MT3. P95 was 133.27 ms and 186.52 ms, respectively. In a manual comparison of 80 segments, PLaMo was favored in 47 and Hy-MT3 in 4. The other 29 were comparable or both outputs had significant problems.

The model comparison uses each model's own prompt, quantization and inference settings. Its task latency measures the translation request path, including PLaMo tokenization, and excludes audio capture, ASR and subtitle rendering. Use the findings as a starting point for similar live subtitle work. Different language pairs, models, source audio and runtime settings can change the results.

The ASR segmentation report is based on reconstructed text blocks and qualitative review of meaning changes after splitting. Its results do not measure actual model translation error rates or end-to-end latency. The proposed 18 / 5 / 42 configuration is a starting point for Japanese live translation.

The review Haas-ja v1.5 vs. Cohere 2 documents 900 differences and 263 independently flagged events. These two sets may overlap. Potential omissions were identified through subtitle alignment without audio verification. Appendix E lists the original subtitle cues by minute.