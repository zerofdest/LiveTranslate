```text
├── history_context
├── hy_mt3_plamo_vs.en.md
├── hy_mt3_plamo_vs.ja.md
├── hy_mt3_plamo_vs.zh.md
├── hy_mt3_plamo_vs.zh-TW.md
├── plamo_history_strategies.en.md
├── plamo_history_strategies.ja.md
├── plamo_history_strategies.zh.md
├── plamo_history_strategies.zh-TW.md
├── plamo_history_values.en.md
├── plamo_history_values.ja.md
├── plamo_history_values.zh.md
├── plamo_history_values.zh-TW.md
```

A total of three tests are included:

- `hy_mt3_plamo_vs` compares the translation quality of hy_mt3 (1.8B) and plamo3 (2B).
- `plamo_history_strategies` compares three history context formats for plamo3.
- `plamo_history_values` compares translation quality using four different history context sizes: 0, 3, 6, and 8.

Each test includes reports in four languages: zh, zh-TW, en, and ja.

See the corresponding Markdown files for testing methodology and details.

The results show that hy_mt3 (1.8B) produces significantly more anomalous outputs and translation errors.

For plamo3, **only source with 3 history entries** is the recommended configuration.

```text
<|plamo:bos|>
<|plamo:tag|>dataset<|plamo:msg|>translation
<|plamo:tag|>context<|plamo:msg|>
{history}
<|plamo:tag|>glossary<|plamo:index|><|plamo:item|>
<|plamo:tag|>input<|plamo:key|>lang<|plamo:val|><|plamo:msg|>{text}
<|plamo:tag|>output<|plamo:key|>lang<|plamo:val|><|plamo:msg|>
```