# Haas-ja v1.5 and Cohere 2 — Missed dialogue, punctuation and subtitle segmentation

**idI9Ovc5I2A**　·　07:03:07.94　·　Haas-ja v1.5 × Cohere 2

This review compares both subtitle tracks in full, covering **7 hours, 3 minutes and 8 seconds** and a combined **15,862 subtitle cues**. The search for omissions in each direction focuses on Japanese dialogue. The punctuation and segmentation statistics cover the entire recording.

**Haas showed substantially more apparent omissions. Cohere was more prone to long stretches without punctuation and to repetitions that displaced other dialogue.**

<a id="review-top" name="review-top"></a>

## Contents

- [Source files](#source-files)
- [1. Possible omissions in both directions](#s1)
- [2. Dialogue present in Cohere and apparently missing from Haas](#s2)
- [3. Dialogue present in Haas and apparently missing from Cohere](#s3)
- [4. Repetition in Cohere can displace other dialogue](#s4)
- [5. Punctuation counts](#s5)
- [6. Subtitle segmentation in detail](#s6)
- [7. Cohere’s main segmentation problem — Long stretches without punctuation](#s7)
- [8. Comparing boundaries at matching text positions](#s8)
- [9. Implications for real-time translation in LiveTranslate](#s9)

- [Appendix A · Method, classification and limitations](#a-index)
- [Appendix B · Priority listening and boundary comparisons (19)](#b-index)
- [Appendix C · All differences in both directions (900)](#c-index)
- [Appendix D · Repetitions and segmentation anomalies (263)](#d-index)
- [Appendix E · Original subtitle timeline (15,862)](#e-index)

> Japanese excerpts retain the original recognition output. Select a time range to jump to the corresponding minute. If your reader disables internal links, search for the minute heading (e.g. `T01:23`) or a cue ID (e.g. `C1514`).

<a id="source-files" name="source-files"></a>

## Source files

The four files are in the `cohere2_vs_haas1.5/` subdirectory beside this report. The statistics use the two SRT files. The JSON files provide additional recognition output for inspection.

| File | Contents and use |
| --- | --- |
| [idI9Ovc5I2A.cohere2.json](cohere2_vs_haas1.5/idI9Ovc5I2A.cohere2.json) | Cohere 2 recognition output in JSON for checking individual passages against the corresponding SRT. |
| [idI9Ovc5I2A.cohere2.srt](cohere2_vs_haas1.5/idI9Ovc5I2A.cohere2.srt) | Cohere 2 subtitles with original text and timestamps. The 7,687 cues appear under `C` in Appendix E. |
| [idI9Ovc5I2A.haas1.5.json](cohere2_vs_haas1.5/idI9Ovc5I2A.haas1.5.json) | Haas-ja v1.5 recognition output in JSON for checking individual passages against the corresponding SRT. |
| [idI9Ovc5I2A.haas1.5.srt](cohere2_vs_haas1.5/idI9Ovc5I2A.haas1.5.srt) | Haas-ja v1.5 subtitles with original text and timestamps. The 8,175 cues appear under `H` in Appendix E. |

<a id="s1" name="s1"></a>

## 1. Possible omissions in both directions

| Metric | Missing from Haas | Missing from Cohere |
|---|---:|---:|
| **Likely omissions under the strict criteria** | **106** | **58** |
| Of those, cases with no subtitle coverage at all | 89 | 47 |
| Cases spanning at least two complete cues | 52 | 17 |
| Net shortfall of ≥12 characters | 64 | 34 |
| Net shortfall of ≥20 characters | 29 | 9 |
| Net shortfall of ≥30 characters | 10 | 4 |
| Total net character shortfall | 1,784 | 842 |
| Candidates under relaxed criteria, including a looser time coverage threshold | 213 | 131 |

Under the strict criteria, the figures for Haas relative to Cohere were as follows.

- **1.83 times** as many possible omissions.
- **2.12 times** the total net character shortfall.
- **3.22 times** as many severe omissions of at least 20 characters.
- **3.06 times** as many omissions spanning multiple complete cues.

The difference is especially pronounced for **long stretches of consecutive dialogue**.

The analysis aligned the text at character level, compensated for timing offsets, collapsed consecutive repetitions and checked the matches with a second alignment pass. To qualify under the strict criteria, the two tracks had to differ by at least 8 characters after processing, the shorter side could retain at most 2 characters, and its cues could cover at most 20% of the corresponding complete cues’ duration.

The original audio was unavailable. These are possible omissions relative to the other transcript. Some differences could reflect hallucinations or recognition errors in the other model, or overlapping speech. The counts cannot establish an absolute omission rate.

### Distribution by hour

| Time range | Possible Haas omissions | Possible Cohere omissions |
|---|---:|---:|
| 00:00–01:00 | 7 | 4 |
| 01:00–02:00 | 15 | 9 |
| 02:00–03:00 | 9 | 11 |
| 03:00–04:00 | 13 | 9 |
| 04:00–05:00 | 12 | 7 |
| 05:00–06:00 | **25** | 10 |
| 06:00–07:00 | **25** | 8 |

The last two full hours account for **47.2%** of all strict Haas candidates.

[↑ Contents](#review-top)

<a id="s2" name="s2"></a>

## 2. Dialogue present in Cohere and apparently missing from Haas

These passages merit priority in a manual review.

| Time | Excerpt from Cohere | Haas output |
|---|---|---|
| [01:04:11–01:04:28](#t0104) | 左が上戸さん14が決まったガレージが… | Only fragments such as 「これ」 remain |
| **[01:23:03–01:23:15](#t0123)** | で、ここから金回収。で、ここからいろいろあり… | Only 「普通。」 |
| [01:24:28–01:24:33](#t0124) | あっこれやこれ、あっ簡単にちょっと一回乗ってこれ… | Missing |
| Around [01:34:54](#t0134) | パルさんもの渡します。はい、あ、ちょっと名前出しとく… | Missing |
| **Early in [01:37:11–01:37:40](#t0137)** | これセリーいる？いますよ。セリーをガレージにしてラークを14にするわ… | Entire exchange about assigning roles missing |
| [01:39:17–01:39:27](#t0139) | OKです、OKです、了解です。水と屋上着きました… | Missing |
| **[02:04:34–02:04:59](#t0204)** | 今回これ…ここめっちゃいる…下200なんだけどマジで… | A single digit, 「4。」, lasts 24 seconds |
| [05:29:16–05:29:31](#t0529) | 俺これもうバイク乗っても大丈夫ですか？現場撤収… | Large portion missing |
| [05:39:35–05:39:42](#t0539) | しょっぴきって、うん、逮捕することをしょっぴくって… | Missing |
| [05:49:57–05:50:10](#t0549) | 彼は8級から落下死しました。すみませんでした… | Only fragments remain |
| **[06:32:15–06:32:25](#t0632)** | もしもし。ちょっと折り返す。あ、かなかな？… | Ten consecutive cues missing |
| [06:40:50–06:41:00](#t0640) | ビーズギャング。もういいの、パシ。ありがとうございます… | Missing |

### Case A — [01:23:03–01:23:15](#t0123)

**Haas**

```text
01:22:53.010  この近距離で道に迷った。
01:23:13.890  普通。
```

**Cohere**

```text
01:22:52.780  この近距離で道に迷った。
01:23:03.420  で、ここから金回収。
01:23:05.500  で、ここからいろいろあり、ウープもあり、
01:23:08.860  ポケモン終わったら出れるようになったら、
01:23:11.340  ここにあるトラックが。
01:23:12.780  高いそうだな、普通に。
01:23:14.620  めっちゃ強くね。
```

This is a typical example of a long apparent omission in Haas, with a net difference of **68 characters**. The preceding line matches exactly. Haas then retains only 「普通」.

### Case B — [06:32:15–06:32:25](#t0632)

**Haas**

```text
06:32:13.300  犯人探しが始まった。
06:32:26.010  あ、ちょっと待って、今時間1回から上がってくるらしいから、
```

**Additional dialogue in Cohere between those two lines**

```text
あ、あ、そうなの?
あ、OK、OK、OK。
もしもし。
あ、オッケーオッケーオッケー。
ちょっと折り返す。
あ、かなかな?
うん?
探した探した。
誰だ?
誰だ?
```

The transcripts match on either side of the gap. Ten consecutive cues disappear in the middle. This is a useful test case for omissions that occur even when Haas returns a nonempty result.

### Case C — One character displayed for tens of seconds

The following Haas cues have unusually long durations.

| Time | Text | Duration |
|---|---|---:|
| [00:52:13–00:52:26](#t0052) | よ | 13.24 s |
| [00:52:26–00:52:39](#t0052) | ね。 | 13.24 s |
| [01:50:58–01:51:24](#t0150) | ょ。 | 26.48 s |
| **[02:04:34–02:04:58](#t0204)** | **4。** | **24.32 s** |
| [05:20:39–05:20:55](#t0520) | ー? | 15.68 s |
| [06:24:47–06:24:53](#t0624) | で | 5.72 s |
| [06:24:53–06:24:59](#t0624) | す。 | 5.72 s |

Cohere had no cues with just one character of text, excluding punctuation, that lasted more than 5 seconds.

Around **[02:04:34](#t0204) and [06:24:47](#t0624)**, Cohere also transcribed substantial additional dialogue.

A detector in CrispASR or LiveTranslate that checks only for empty ASR responses or gaps in subtitle coverage would miss this type of omission.

[↑ Contents](#review-top)

<a id="s3" name="s3"></a>

## 3. Dialogue present in Haas and apparently missing from Cohere

Cohere also appears to skip entire utterances.

| Time | Excerpt from Haas | Cohere output |
|---|---|---|
| [00:54:19–00:54:22](#t0054) | 屋上からぶん投げられるのかな? | Missing |
| Around [01:30:11](#t0130) | イブキもう1人ってヘリ誰ですか | Only 「あっ」 |
| **[02:09:08–02:09:12](#t0209)** | ベースバンクどこ守ってるの？さっきで死んで… | Two consecutive cues missing |
| Around [02:13:02](#t0213) | 使いたいんだったら1台でも結構いけそう | Missing |
| Around [02:21:05](#t0221) | はい、そうです。ストレートのとこでしか出せないんで… | Almost entirely missing |
| [03:16:55–03:17:00](#t0316) | 私がギミック担当だから持って。 | Missing |
| Around [03:18:31](#t0318) | ストレスのやつでごまかしごまかしやって | Missing |
| **[04:34:25–04:34:44](#t0434)** | ホテルからのパワーはもらった方がいい。もう車線切って… | Long gap in coverage |
| [05:05:21–05:05:38](#t0505) | バイク触りたくねバグりそう。これラムチ？… | Mostly missing |
| **[05:10:58–05:11:04](#t0510)** | もう1回言うんだけどさ。かいさん、聞ける今って。 | Missing |
| **[05:11:12–05:11:15](#t0511)** | まず最初にサウさんに出てもらおうと思ってて… | Two consecutive cues missing |
| Around [06:28:47](#t0628) | 話したいことあって…グレごめんね危なかった | Missing |

### Example — [05:11:12–05:11:15](#t0511)

**Haas**

```text
なおさら緊張する。
まず最初にサウさんに出てもらおうと思ってて、
その後に出る感じにする。
予想外のミスとか起こすからさ
慣れてないと。
```

**Cohere**

```text
なおさら緊張する。
予
想外のミスとか起こすからさ、慣れてないと。
```

Cohere skips two complete lines about who will appear first, then picks up the same conversation again. This resembles the mid-conversation gaps seen in Haas.

[↑ Contents](#review-top)

<a id="s4" name="s4"></a>

## 4. Repetition in Cohere can displace other dialogue

These cases need separate treatment. Repeated text can inflate the character count and conceal how much information is missing.

| Time | Cohere | Corresponding Haas content |
|---|---|---|
| [00:35:23–00:35:34](#t0035) | メルヘム ×9 | Several lines about characters and the plot |
| **[01:28:50–01:29:10](#t0128)** | **行くよ ×21** | Unlocking, handing over a helicopter and watching a truck |
| **[02:01:36–02:01:42](#t0201)** | **待って ×18** | ガレージ行く、行ってる、投げてる |
| [05:24:00–05:24:09](#t0524) | オッケー ×7 | 一旦離脱してるから報告ターンもらってもいい |
| [05:46:52–05:47:02](#t0546) | ありがとうございます ×6 | Several different replies |
| **[06:01:40–06:01:51](#t0601)** | **了解 ×25** | A report on heading south toward an upscale residential area |
| [06:22:57–06:23:02](#t0622) | それ違う ×8 | 違う違う、優しい言葉が来てた |

The counts measure consecutive occurrences after removing punctuation and joining adjacent cues.

### A particularly clear example — [01:28:50–01:29:10](#t0128)

**Cohere**

```text
はい、行くよ、行くよ、行くよ、行くよ、行くよ、
行くよ、行くよ、
行くよ、行くよ、行くよ、行くよ、行くよ、
行
くよ、行くよ、行くよ、
行くよ、行くよ、行くよ、行くよ、行くよ、
行くよ。
```

**Excerpts from Haas over the same interval**

```text
鍵開けといてもらうことって可能
をか?
あのヘリの受け渡しある。
傭兵の人
トラック見といてほしいな、消えるな、これ全員いなくなるとね。
私見とくよ。
```

The previously discussed limit of three consecutive occurrences can make the subtitles easier to read. It **cannot recover the dialogue displaced by the repetition**.

This interval is particularly useful for testing Cohere’s `repetitive decode` behavior.

[↑ Contents](#review-top)

<a id="s5" name="s5"></a>

## 5. Punctuation counts

### 5.1 Raw counts

| Punctuation | Haas | Cohere | Haas relative to Cohere |
|---|---:|---:|---:|
| Japanese comma `、` | **5,407** | 3,196 | +69.2% |
| Japanese full stop `。` | 3,991 | **4,359** | −8.4% |
| Question mark `?` | **898** | 854 | +5.2% |
| Exclamation mark `!` | 26 | **37** | −29.7% |
| ASCII period `.` | 4 | 8 | — |
| ASCII comma `,` | 0 | 4 | — |
| Japanese quotation marks `「」` | 0 | 12 | — |
| **Sentence-final marks `。?!`** | **4,915** | **5,250** | **−6.4%** |
| **Common punctuation marks** | **10,326** | **8,458** | **+22.1%** |
| All Unicode punctuation | 10,329 | 8,474 | +21.9% |

Japanese commas `、` account for nearly all of the extra punctuation in Haas.

### 5.2 Rates adjusted for transcript length

| Metric | Haas | Cohere |
|---|---:|---:|
| Text characters, excluding punctuation | 102,506 | 105,692 |
| Japanese commas per 100 characters | **5.27** | 3.02 |
| Japanese full stops per 100 characters | 3.89 | **4.12** |
| Sentence-final marks per 100 characters | 4.79 | **4.97** |
| Common punctuation marks per 100 characters | **10.07** | 8.00 |
| Mean characters per common punctuation mark | **9.93** | 12.50 |
| Mean characters per sentence-final mark | 20.86 | 20.13 |

**The two models produced sentence-final punctuation at very similar rates.** Cohere’s rate was only about 3.6% higher than Haas’s. Haas used Japanese commas about 74% more frequently.

[↑ Contents](#review-top)

<a id="s6" name="s6"></a>

## 6. Subtitle segmentation in detail

### 6.1 SRT cue length

| Metric | Haas | Cohere |
|---|---:|---:|
| Cues | **8,175** | 7,687 |
| Mean characters per cue | 12.54 | 13.75 |
| Median characters per cue | 11 | 11 |
| 95th percentile, characters | 28 | 35 |
| Maximum characters | 42 | 45 |
| ≤3 characters | 949 | **1,019** |
| ≤5 characters | 1,842 | 1,830 |
| ≥20 characters | 1,645 | 1,983 |
| ≥30 characters | 341 | **769** |
| ≥40 characters | 28 | **161** |
| No common punctuation | 1,612 | 1,876 |
| **≥30 characters with no common punctuation** | **29** | **484** |

The last row shows a particularly large difference. Cohere produced **16.7 times** as many long cues without common punctuation as Haas.

Among cues of at least 30 characters, the proportions with no common punctuation were as follows.

- Haas — 8.5%.
- Cohere — 62.9%.

### 6.2 Cue display duration

| Metric | Haas | Cohere |
|---|---:|---:|
| Mean duration | 1.85 s | 1.97 s |
| Median duration | 1.60 s | 1.44 s |
| 95th percentile | 4.24 s | 5.36 s |
| Under 1 second | 2,395 | 2,687 |
| ≥5 seconds | 178 | 507 |
| ≥10 seconds | 5 | 0 |

Cohere produced more very short cues and more long cues, with a greater concentration at both ends of the distribution.

### 6.3 Punctuation at cue boundaries

| Cue ending | Haas | Cohere |
|---|---:|---:|
| Japanese full stop | 3,991 | 4,359 |
| Question mark | 898 | 853 |
| Exclamation mark | 26 | 36 |
| Japanese comma | 906 | 464 |
| **Share ending in a sentence-final mark** | **60.12%** | **68.27%** |
| Share ending without common punctuation | 28.76% | 25.61% |

Breaking the cues down by length helps explain the difference.

| Cues ending in a sentence-final mark | Haas | Cohere |
|---|---:|---:|
| ≤5 characters | 959 | **1,415** |
| >5 characters | **3,956** | 3,833 |

This helps explain why Cohere can seem better at recognizing conversational turns. **Cohere more often treats a short reply as a complete sentence in its own cue.** Haas also supplies plenty of sentence-final punctuation for longer utterances.

[↑ Contents](#review-top)

<a id="s7" name="s7"></a>

## 7. Cohere’s main segmentation problem — Long stretches without punctuation

One of the clearest differences emerged when the recording was divided into fixed windows. The analysis retained only windows in which both models produced at least 100 characters each.

| Metric | Haas | Cohere |
|---|---:|---:|
| 30-second windows with no common punctuation | **0/564** | **45/564** |
| 30-second windows with no sentence-final marks | 5/564 | 59/564 |
| 60-second windows with no common punctuation | **0/406** | **7/406** |
| 60-second windows with no sentence-final marks | 0/406 | 11/406 |

The table lists all seven qualifying full minutes during which Cohere produced no common punctuation.

| Time range | Haas characters | Haas marks | Cohere characters | Cohere marks |
|---|---:|---:|---:|---:|
| [00:24:00–00:25:00](#t0024) | 145 | 22 | 154 | **0** |
| [01:24:00–01:25:00](#t0124) | 278 | 29 | 299 | **0** |
| [02:06:00–02:07:00](#t0206) | 254 | 11 | 248 | **0** |
| [02:25:00–02:26:00](#t0225) | 237 | 17 | 223 | **0** |
| [02:37:00–02:38:00](#t0237) | 342 | 33 | 342 | **0** |
| [04:13:00–04:14:00](#t0413) | 335 | 36 | 355 | **0** |
| **[04:18:00–04:19:00](#t0418)** | **367** | **28** | **367** | **0** |

Each cue was assigned to the window containing its start time.

The last row is particularly revealing. Both transcripts contained exactly 367 characters of text. Haas supplied 28 punctuation marks and Cohere supplied none.

### Length of uninterrupted runs without punctuation

To avoid joining text across long silences, consecutive cues were grouped only when the gap between them was under 1 second.

| Run length without punctuation | Haas | Cohere |
|---|---:|---:|
| ≥50 characters | 5 | **192** |
| ≥100 characters | 0 | **36** |
| ≥150 characters | 0 | **13** |
| ≥200 characters | 0 | **1** |
| Longest run | 75 characters | **242 characters** |

The following Cohere passages are especially useful for investigation.

| Time range | Consecutive characters without punctuation |
|---|---:|
| **[03:09:08–03:09:49](#t0309)** | **242** |
| [04:17:52–04:18:21](#t0417) | 179 |
| [06:09:07–06:09:34](#t0609) | 178 |
| [01:23:38–01:24:04](#t0123) | 178 |
| [05:48:05–05:48:32](#t0548) | 177 |
| [05:29:21–05:29:52](#t0529) | 169 |

### Example — [03:09:08–03:09:49](#t0309)

**Consecutive Cohere cues**

```text
後でこうなんかえ次のってなんだっけど
どうなんだっけみたいな会話が何度も発生するみたいなのがめっちゃ多いなってすごい
思っててなんかそういうのとかもすごいなんか
時間をしたりとかする原因になったりするからなんかせめてその
はるくんとかなえさんと耳たやがしゃべってる時は何かかぶせないとかと
りあえずいったんしゃべるまで待つしゃべり終わるまで待つとか
統率が取れてないと結構厳しいそうみたいな何かこう
何かこう別のこと確認したいとかも結構割とみんなあると思うんですけど何か
しゃべってる時に別の人とかに
```

> The final 「何か」 in cue C3532 was missing from the earlier excerpt. It has been restored from the Cohere SRT. The counts are unchanged.

**Haas over the same interval**

```text
後でこうなんか、え、次のってなんだっけど、
どう、どうなんだっけみたいな会話が何度も発生するみたいなのがめっちゃ多い
なって、すごい思ってて、なんかそういうのとことかもすごいなんか、
こう、時間を押したりとかする原因になったりするから。
なんか、せめてそのハルくんとかなえさんと耳たが喋ってる時は、
こう、なんか
被せないとか、こう、なんか、とりあえず一旦、
```

Cohere even split 「とりあえず」 across two cues, ending one with 「と」 and beginning the next with 「りあえず」. The SRT continued to introduce cue breaks, but those breaks did not reliably follow units of meaning.

[↑ Contents](#review-top)

<a id="s8" name="s8"></a>

## 8. Comparing boundaries at matching text positions

To reduce the effects of omissions and recognition errors, the analysis selected 68,821 comparable positions where at least three text characters matched on each side of the position in both transcripts.

### SRT cue breaks

| Outcome | Positions |
|---|---:|
| Both started a new cue | 2,895 |
| Only Haas started a new cue | **1,315** |
| Only Cohere started a new cue | 792 |
| Neither started a new cue | 63,819 |

### Punctuation at matching positions

Rows represent Haas. Columns represent Cohere.

| Haas ↓ / Cohere → | Sentence-final mark | Japanese comma | Neither |
|---|---:|---:|---:|
| Sentence-final mark | 1,676 | 47 | 933 |
| Japanese comma | 284 | 1,267 | 1,728 |
| Neither | 593 | 488 | 61,805 |

At **284 positions, Haas used a Japanese comma and Cohere used a sentence-final mark**. The reverse occurred at only 47 positions.

### Examples where Cohere’s boundaries read more naturally

**Around [03:02:34](#t0302)**

Haas

```text
言われてた場所ちょっと待ってね。
```

Cohere

```text
言われてた場所。
ちょっと待ってね。
```

**Around [02:26:53](#t0226)**

Haas

```text
ちっちゃくなったあるあるよね
```

Cohere

```text
ちっちゃくなった。
あるあるよね。
```

### An example where Haas’s boundary reads more naturally

**Around [04:26:27](#t0426)**

Haas

```text
うん、グレとかなんかスモークとか来るかもしんないから、
グレーを投げ返してもいいし、入ってくるタイミングで。
```

Cohere

```text
うん、グレとかなんかスモークとか来るかもしんない。
から、グレを投げ返してもいいし、入ってくるタイミングで。
```

Cohere separated the causal connective 「から」 from the clause it belongs to and left it at the start of the next sentence. The resulting break reads awkwardly.

The SRT files allow us to judge how natural the text boundaries sound. Confirming whether a different speaker actually took over would require more evidence.

[↑ Contents](#review-top)

<a id="s9" name="s9"></a>

## 9. Implications for real-time translation in LiveTranslate

LiveTranslate currently uses punctuation, including Japanese commas, and timestamps to choose where to split the transcript. The following assessment reflects how the two models performed on this sample under that approach.

| Capability | Haas v1.5 | Cohere 2 |
|---|---|---|
| Coverage of Japanese dialogue | Weaker | **Better** |
| Avoiding long omissions | Weaker | **Better** |
| Controlling repetition | **Better** | Weaker |
| Treating short replies as separate sentences | Mixed | **Better** |
| Inserting Japanese commas within sentences | **Much better** | Mixed |
| Consistency of punctuation | **Much better** | Weaker |
| Avoiding long stretches without punctuation | **Much better** | Weaker |
| Avoiding unusually long timestamps for single characters | Clear anomalies | **Better** |
| Incrementally sending text for translation based on punctuation | **More stable** | More variable |

The following priorities would be useful for further investigation.

**Haas v1.5**

1. Long gaps in dialogue despite nonempty ASR responses.
2. Unusually long timestamp spans assigned to individual characters.
3. Sentence boundaries in conversations with multiple speakers.

**Cohere 2**

1. Dialogue displaced by `repetitive decode`.
2. Stretches of tens of seconds or even a full minute without punctuation.
3. Mid-conversation omissions that still occur during otherwise normal decoding.

**Cohere’s long stretches without punctuation may warrant as much separate investigation as its repetition problem.** They directly affect when LiveTranslate can send partial transcripts for translation, how long users wait for the translation and how much context remains intact. They also occurred frequently in this sample.

[↑ Contents](#review-top)

<a id="a-index" name="a-index"></a>

## Appendix A · Method, classification and limitations

### Source files and counting rules

The two input files were [idI9Ovc5I2A.haas1.5.srt](cohere2_vs_haas1.5/idI9Ovc5I2A.haas1.5.srt) and [idI9Ovc5I2A.cohere2.srt](cohere2_vs_haas1.5/idI9Ovc5I2A.cohere2.srt). Together they contain 15,862 cues and cover 07:03:07.94. The omission analysis focuses on Japanese dialogue. Punctuation and segmentation were assessed over the full recording.

Text was normalized with Unicode NFKC. English letters were converted to lowercase, and only letters, numbers and the iteration mark `々` were retained. Katakana was converted to hiragana for alignment.

Punctuation was counted in the original SRT text. Common punctuation includes `。?!、.,` and the corresponding fullwidth forms. Unicode category P also includes quotation marks, percent signs, `&`, apostrophes and other punctuation. It excludes the multiplication sign. Sentence-final counts use only `。?!` to avoid ambiguity from ASCII periods in decimals, abbreviations and item numbers.

### Character alignment and time ranges

Each cue’s duration was divided evenly among its characters to estimate their timing. Haas timestamps were shifted back by 0.26 seconds. Two character alignments over the full recording used different penalty weights for timing differences and runs of gaps. The primary alignment matched 91,184 character pairs. The median time difference at matched positions before correction was about 0.23 seconds.

A run of at least 3 identical characters in both tracks served as an anchor on each side of a difference. Each entry covers the text between two anchors, which can range from a partial sentence to several sentences. The full list contains 900 differences with a raw net length difference of at least 5 characters. Times cover the full cues involved on the longer side and may include matching material before or after the difference.

### How the four groups were assigned

**Shared criteria for A and B.** The longer text had to contain kana or kanji, with Latin letters accounting for at most 45% of its characters. The shorter text could contain at most 2 characters. On the longer side, a sequence of 1–15 characters repeated at least 3 times in a row was reduced to one occurrence. The resulting length minus the shorter text’s length had to be at least 8 characters. Cases were excluded if the entire longer string already occurred within 4 characters of the difference. The second alignment had to preserve at least 75% of both the longer span and the raw net length difference.

- **A — Strict candidates.** The difference had to include one or more complete cues on the longer side, totaling at least 5 characters. The other track could cover at most 20% of the combined duration of those complete cues.
- **B — Other one-sided differences.** All remaining cases that met the shared criteria. Combining A and B relaxes the requirements for whole cues and time coverage.
- **C — Shorter passages or disagreements.** Japanese passages that were shorter, aligned inconsistently or contained substantial text on both sides.
- **D — Lower-priority cases.** Nearby repetitions, passages whose language needs checking, or differences of fewer than 5 characters after repetitions were collapsed.

The groups indicate which cases merit review. None has been verified against the audio.

**Sensitivity to timing offsets.** With the character alignment held fixed, changing only the offset used to calculate time coverage gave these group A counts, in Haas / Cohere order.

- 0 seconds — 102 / 55.
- 0.26 seconds — 106 / 58.
- 0.45 seconds — 104 / 58.

### Hourly distribution and listening priorities

Each difference was assigned to the hour containing the estimated time of its first character. Neither model had a group A candidate in the final 3 minutes or so. The amount of speech varies by hour.

For Haas, start with **05:25–05:30 and 06:30–06:40**. For Cohere, also check the passages where repetitions of 「行くよ」, 「待って」 or 「了解」 may have displaced dialogue. Differences in the way numbers and kana are written, overlapping voices and extra text generated by either model can all affect candidate counts and character shortfalls. Neither measure yields a true omission rate.

### Punctuation, cue boundaries and timing

When estimating how often real-time translation would be triggered, count sentence-final marks, Japanese commas and SRT cue breaks separately. Of the 906 Haas cues ending in `、`, **610** had no gap before the next cue. The corresponding counts for Cohere were 464 and **215**. A cue break can reflect formatting or timing alone. The subtitles cannot establish how the model itself segments speech or how accurately it detects speaker changes.

To compare a boundary, at least 3 consecutive text characters had to match on each side. Both ends were checked against the second alignment. The estimated time difference between the two tracks had to be at most 1.5 seconds for the character immediately before the boundary and for the one immediately after it. That left 68,821 comparable positions.

The punctuation matrix in section 8 considers only `。?!` and `、`. Multiple sentence-final marks at a single position count once. Matching text tends to come from passages that are easier to recognize, so this subset cannot stand in for the full-recording totals.

Cues were assigned by start time to fixed 30-second or 60-second windows. Only windows with at least 100 characters in each track counted. For the separate analysis of continuous runs, any common punctuation mark or a gap of at least 1 second between cues ended the run.

### Separate checks for anomalies and limits of the evidence

Anomalies were detected independently. Some coincide with possible omissions, so the two lists cannot be added together.

- **Consecutive repetitions.** After punctuation was removed, the shortest matching unit was counted. A run is shown if it spans at least 16 characters in total or contains at least 8 occurrences. The unit may start in the middle of a word or cross a word boundary.
- **Long single-character cues.** A cue contains exactly 1 text character and lasts more than 5 seconds.
- **Disagreements of similar length.** The longer passage contains at least 15 characters and the two lengths differ by fewer than 5 characters.

The comparison cannot detect speech omitted by both models. With no original audio or human reference transcript, it is also impossible to tell reliably whether additional text was generated in error, a speaker really repeated a phrase, or different speakers were talking.

[↑ Contents](#review-top)

<a id="b-index" name="b-index"></a>

## Appendix B · Priority listening and boundary comparisons (19)

### Possible omissions and repetition

| Time range | What to check |
| --- | --- |
| [01:23:03.42–01:23:15.26](#t0123) | Haas retains only 「普通」. Cohere has 6 cues about collecting money, a truck and related details. |
| [01:37:11.26–01:37:19.82](#t0137) | Between a question and the next passage, Haas misses a call by name, a reply and a discussion of assignments. |
| [02:04:34.36–02:04:58.68](#t0204) | A single Haas cue, 「4。」, lasts 24.32 seconds. Cohere also repeats part of the passage. |
| [05:29:16.22–05:29:23.34](#t0529) | Haas misses a question about getting on the vehicle and instructions to withdraw. |
| [06:24:47.84–06:24:59.28](#t0624) | Haas splits 「です」 into two single-character cues. Cohere includes new dialogue. |
| [06:32:15.34–06:32:25.48](#t0632) | Cohere has 10 cues from a phone conversation during a gap in Haas. |
| [00:54:19.80–00:54:21.88](#t0054) | Cohere retains the later question about distance but misses the earlier one about throwing something from the roof. |
| [02:09:08.16–02:09:11.76](#t0209) | Cohere misses two cues between passages that match in both tracks. |
| [04:34:25.31–04:34:44.07](#t0434) | Haas continues the discussion about positioning during a long gap in Cohere. |
| [05:10:58.45–05:11:15.46](#t0510) | Cohere misses two exchanges in about 17 seconds but retains the shared text between them. |
| [01:28:50.04–01:29:09.96](#t0128) | Cohere repeats 「行くよ」 21 times in a row. Haas mentions unlocking, a helicopter and a truck. |
| [02:01:36.38–02:01:42.05](#t0201) | Cohere repeats 「待って」 18 times in a row. Haas mentions a garage and throwing something. |
| [05:24:00.88–05:24:09.20](#t0524) | Cohere repeats 「オッケー」 7 times in a row. Haas includes a request to give a status update. |
| [06:01:40.18–06:01:51.46](#t0601) | Cohere repeats 「了解」 25 times in a row. Haas reports heading south toward a residential area. |

### Punctuation and cue boundaries

| Time range | What to check |
| --- | --- |
| [00:36:34.48–00:36:45.50](#t0036) | Haas has 75 characters without punctuation across 3 consecutive cues. Cohere uses 7 cues, separating short replies. |
| [03:09:08.40–03:09:49.30](#t0309) | Cohere has 242 characters without punctuation across 9 consecutive cues and splits 「とりあえず」 across two cues. |
| [04:18:00.00–04:19:00.00](#t0418) | Cues starting in this minute contain 367 characters in each track. Haas has 28 common punctuation marks and Cohere has 0. |
| [00:02:30.00–00:02:33.00](#t0002) | Haas adds a full stop after 「短い期間なのが」. Cohere runs the phrase into 「いいところもあるから」. |
| [04:26:26.00–04:26:29.00](#t0426) | Cohere ends the sentence after 「かもしんない」 and leaves 「から」 at the start of the next cue. |

[↑ Contents](#review-top)

<a id="c-index" name="c-index"></a>

## Appendix C · All differences in both directions (900)

The direction indicates the shorter side before repetition was collapsed. Entries are chronological within each group. Group A contains 164 strict candidates. Groups A and B together contain 344 cases. Groups C and D record other differences that may have explanations besides omitted speech.

| Group | Shorter in Haas | Shorter in Cohere | Total |
| --- | --- | --- | --- |
| A · Strict candidates | [106](#g-a-h) | [58](#g-a-c) | 164 |
| B · Other one-sided differences | [107](#g-b-h) | [73](#g-b-c) | 180 |
| C · Short passages or disagreements | [269](#g-c-h) | [225](#g-c-c) | 494 |
| D · Lower-priority cases | [42](#g-d-h) | [20](#g-d-c) | 62 |

**Reading the tables.** Raw → net gives the character difference before and after collapsing repetitions on the longer side. The net value can be negative. Whole cues are those fully inside the difference on the longer side. Coverage measures overlap with their combined duration. A dash indicates an unavailable percentage or no corresponding text. The excerpts omit punctuation. Cue IDs identify the original lines and surrounding context in Appendix E.

<a id="g-a-h" name="g-a-h"></a>

### A · Strict candidates · Shorter in Haas (106)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:21:03.24–00:21:06.26](#t0021) | 18 → 18 | 3 | 0.0% | — | `C0368–C0370` ありがとうありがとうthankyou | — |
| [00:35:48.16–00:35:50.80](#t0035) | 18 → 18 | 2 | 6.3% | `H0615` 面白 | `C0566–C0568` グリーンアイランドグリーンアイランドねあ | — |
| [00:41:21.92–00:41:23.92](#t0041) | 16 → 16 | 2 | 0.0% | — | `C0708–C0709` 待ってマジで覚えてないこの人いた | — |
| [00:44:28.90–00:44:32.10](#t0044) | 15 → 15 | 1 | 0.0% | `H0802` か | `C0795–C0796` タリオ海外カタカナ以外でタリオ書 | — |
| [00:50:15.52–00:50:20.08](#t0050) | 9 → 9 | 1 | 13.5% | `H0935–H0936` じ早 | `C0944–C0946` なるほどえじゃ迅速早え | — |
| [00:50:36.06–00:50:38.46](#t0050) | 15 → 15 | 1 | 0.0% | — | `C0958` 用意できるのは前を塞ぐトラック | — |
| [00:52:57.84–00:52:58.72](#t0052) | 11 → 11 | 1 | 0.0% | — | `C0989` そんなにいっぱいあるの | — |
| [01:00:34.47–01:00:36.78](#t0100) | 20 → 20 | 2 | 0.0% | `H1135` の | `C1132–C1133` あごめんなさいエニーがこれ1位にしてたから | — |
| [01:04:07.79–01:04:27.88](#t0104) | 44 → 44 | 3 | 0.0% | `H1176` これ | `C1173–C1177` 左が上戸さん14が決まったガレージがメイズウェイがエンジンガレージがないないとかになるかもな | — |
| [01:16:44.24–01:16:49.20](#t0116) | 13 → 13 | 2 | 5.6% | — | `C1396–C1397` えっとユニオンよりはないね | — |
| [01:17:05.19–01:17:09.68](#t0117) | 18 → 18 | 2 | 6.5% | `H1438` この | `C1402–C1403` 地下逃げならだけど地下逃げならなるほどね | — |
| [01:17:32.68–01:17:33.96](#t0117) | 14 → 14 | 1 | 0.0% | — | `C1414` あオッケーじゃあ聞いてみよう | — |
| [01:18:04.44–01:18:05.56](#t0118) | 9 → 9 | 1 | 0.0% | — | `C1430–C1431` ちょっといないなく | — |
| [01:18:24.92–01:18:27.88](#t0118) | 11 → 11 | 1 | 0.0% | — | `C1443–C1444` ちょうだい人に盗人のを | — |
| [01:23:03.42–01:23:15.26](#t0123) | 68 → 68 | 6 | 4.3% | `H1559` 普通 | `C1514–C1519` でここから金回収でここからいろいろありウープもありポケモン終わったら出れるようになったらここにあるトラックが高いそうだな普通にめっちゃ強くね | — |
| [01:24:24.34–01:24:31.54](#t0124) | 25 → 25 | 1 | 0.0% | — | `C1531–C1532` あっこれやこれあっ簡単にちょっと一回乗ってこれはい | — |
| [01:27:02.52–01:27:05.17](#t0127) | 9 → 9 | 2 | 0.0% | — | `C1563–C1564` 今ね時給で言ったら | — |
| [01:34:54.10–01:34:58.02](#t0134) | 26 → 26 | 4 | 0.0% | — | `C1712–C1715` パルさんもの渡しますはいあちょっと名前出しとく着せる | — |
| [01:36:33.40–01:36:46.68](#t0136) | 14 → 14 | 1 | 0.0% | — | `C1744–C1746` プリッツちゃんリモセン怖いな | — |
| [01:37:11.26–01:37:23.90](#t0137) | 34 → 34 | 2 | 0.0% | — | `C1752–C1754` これセリーいるいますよセリーをガレージにしてラークを14にするわ了解 | — |
| [01:37:55.42–01:37:59.10](#t0137) | 19 → 19 | 2 | 15.3% | `H1831` うん | `C1770–C1772` ちょっと待って今なんか喋ってうんじゃあまあ | — |
| [01:39:17.42–01:39:26.94](#t0139) | 34 → 30 | 4 | 0.0% | — | `C1792–C1796` okですokです了解です水と屋上着きましたはいはいはいあの正面入り口 | Consecutive repetition |
| [02:03:18.78–02:03:27.58](#t0203) | 23 → 23 | 1 | 0.0% | — | `C2212–C2213` もう一台いってるやめそうだめやちゃんめやちゃん | — |
| [02:07:10.28–02:07:13.88](#t0207) | 10 → 10 | 3 | 0.0% | — | `C2257–C2259` うんセリーもらいええ | — |
| [02:07:52.78–02:07:57.10](#t0207) | 15 → 15 | 2 | 0.0% | — | `C2277–C2278` チェックしますえっとリモネ先生 | — |
| [02:10:39.40–02:10:51.16](#t0210) | 22 → 22 | 3 | 0.0% | — | `C2332–C2334` はい大丈夫です送ってくださいお願いしますはい | — |
| [02:18:16.86–02:18:17.98](#t0218) | 10 → 10 | 1 | 6.2% | — | `C2457` ありがとうございます | — |
| [02:32:08.48–02:32:09.44](#t0232) | 10 → 10 | 1 | 0.0% | — | `C2727` の部分はあるんだよね | — |
| [02:42:10.68–02:42:12.68](#t0242) | 10 → 10 | 1 | 0.0% | — | `C2944–C2945` 4段目かこれ僕が見て | — |
| [02:42:29.80–02:42:31.78](#t0242) | 9 → 9 | 2 | 0.0% | — | `C2959–C2960` 僕誰だお願いします | — |
| [02:52:27.28–02:52:28.56](#t0252) | 12 → 12 | 1 | 0.0% | — | `C3153` パシやってから決めようか | — |
| [03:02:18.34–03:02:19.54](#t0302) | 14 → 14 | 1 | 0.0% | — | `C3380` パシでいいと思うんだよなもう | — |
| [03:03:43.84–03:03:47.84](#t0303) | 22 → 22 | 2 | 4.5% | `H3494` ね | `C3425–C3426` 帰れるとキャンセルができるからあ今ねミミさんが | — |
| [03:13:57.78–03:13:59.38](#t0313) | 14 → 14 | 1 | 0.0% | — | `C3598` 僕一緒にやったことがあるって | — |
| [03:18:13.22–03:18:13.86](#t0318) | 8 → 8 | 1 | 0.0% | — | `C3680` エニがいないのか | — |
| [03:23:43.12–03:23:45.28](#t0323) | 13 → 13 | 2 | 0.0% | — | `C3819–C3820` あうちにあスタッシュあれか | — |
| [03:32:06.56–03:32:06.88](#t0332) | 10 → 10 | 1 | 0.0% | — | `C3955` ありがとうございます | — |
| [03:32:13.60–03:32:17.28](#t0332) | 23 → 23 | 2 | 1.6% | `H4045` か | `C3957–C3959` そうそうだからやりやすいっていう助かるんですけど | — |
| [03:37:33.22–03:37:42.74](#t0337) | 14 → 14 | 2 | 0.0% | — | `C4080–C4082` よける神経がやったやつだこれ | — |
| [03:38:59.88–03:39:06.28](#t0338) | 19 → 19 | 2 | 0.0% | — | `C4101–C4103` 一段上ですあっここに行けたでそういえば | — |
| [03:45:59.10–03:46:00.22](#t0345) | 10 → 10 | 1 | 0.0% | — | `C4207` パンパン詰めてくんか | — |
| [03:46:39.78–03:46:59.30](#t0346) | 11 → 11 | 2 | 0.0% | — | `C4215–C4217` じゃあじゃあこいつああ | — |
| [03:47:17.54–03:47:18.26](#t0347) | 9 → 9 | 1 | 0.0% | — | `C4226` 乗りやすそうじゃね | — |
| [03:54:23.64–03:54:26.92](#t0354) | 16 → 16 | 2 | 0.0% | — | `C4345–C4346` 一応置いとくいらなかったら返して | — |
| [04:05:39.28–04:05:43.20](#t0405) | 19 → 19 | 2 | 0.0% | `H4661` はい | `C4498–C4499` 移動するってなったら一応同じことしてますね | — |
| [04:06:15.92–04:06:17.60](#t0406) | 20 → 20 | 1 | 0.0% | — | `C4508` 僕もこっちのタイプはあんまやったことない | — |
| [04:06:37.48–04:06:39.24](#t0406) | 9 → 9 | 2 | 0.0% | — | `C4516–C4517` のんちゃんこれから | — |
| [04:08:06.64–04:08:11.28](#t0408) | 9 → 9 | 1 | 0.0% | `H4711` 2 | `C4543–C4545` ツーありがとうああで | — |
| [04:17:01.24–04:17:05.88](#t0417) | 29 → 29 | 4 | 0.0% | — | `C4693–C4696` このゲームさこの辺から見えて死にそう生きててラムも生きてて | — |
| [04:17:16.76–04:17:26.12](#t0417) | 14 → 14 | 1 | 0.0% | — | `C4701–C4702` ああガレージが突破されたらっ | — |
| [04:29:00.44–04:29:06.32](#t0429) | 20 → 20 | 1 | 0.0% | — | `C4928–C4930` そう1人かけぐらいだったらいいよちゃんと | — |
| [04:37:00.54–04:37:08.70](#t0437) | 15 → 9 | 2 | 0.0% | — | `C5051–C5053` うんうんうんうん玉なくなるあっ | Consecutive repetition |
| [04:38:52.80–04:39:00.66](#t0438) | 15 → 15 | 2 | 0.0% | — | `C5070–C5072` あっ救急隊を呼ぶチンチンそうっ | — |
| [04:41:33.04–04:41:34.32](#t0441) | 13 → 13 | 1 | 0.0% | — | `C5105` すみません俺ら一応トラック | — |
| [04:46:50.52–04:46:53.32](#t0446) | 14 → 14 | 3 | 0.0% | — | `C5187–C5189` はいお手洗い行ってきますはい | — |
| [04:53:54.08–04:53:55.76](#t0453) | 11 → 11 | 1 | 0.0% | — | `C5300` ああやべえやつにすまる | — |
| [05:20:21.82–05:20:22.94](#t0520) | 11 → 11 | 1 | 0.0% | — | `C5648` ああokお願いしますね | — |
| [05:25:49.76–05:25:51.12](#t0525) | 14 → 14 | 1 | 0.0% | — | `C5735` 地下から出れる場所あるじゃん | — |
| [05:25:54.64–05:26:00.80](#t0525) | 27 → 27 | 3 | 1.4% | — | `C5738–C5740` 穴開けるとこ穴開けてるところを確認そこでバイク止まって | — |
| [05:27:31.86–05:27:37.30](#t0527) | 8 → 8 | 1 | 12.5% | `H6225` いた | `C5769–C5770` 乗ってはいってじゃあ | — |
| [05:28:40.74–05:28:41.46](#t0528) | 9 → 9 | 1 | 0.0% | — | `C5786` ホワイト乗ったのよ | — |
| [05:29:16.22–05:29:31.10](#t0529) | 57 → 51 | 2 | 0.0% | `H6265` これ | `C5805–C5807` それちょっと追うねそれちょっと追うね俺これもうバイク乗っても大丈夫ですか現場撤収現場撤収出れる人からokokokok俺 | Consecutive repetition |
| [05:32:23.14–05:32:27.06](#t0532) | 8 → 8 | 2 | 0.0% | — | `C5845–C5846` やべパンク入りや | — |
| [05:33:54.48–05:33:56.48](#t0533) | 9 → 9 | 3 | 9.1% | — | `C5876–C5878` さっきお願いします | — |
| [05:36:49.10–05:36:50.06](#t0536) | 11 → 11 | 1 | 0.0% | — | `C5932` おありがとうございます | — |
| [05:37:24.19–05:37:30.50](#t0537) | 25 → 25 | 4 | 0.0% | — | `C5946–C5949` うわ一人殺せると思ったのに俺はどうかな影さん頑張れ | — |
| [05:39:19.12–05:39:24.88](#t0539) | 15 → 15 | 2 | 0.0% | — | `C6000–C6003` あひどいあ僕ですかはいあ初カネ | — |
| [05:39:35.76–05:39:42.00](#t0539) | 35 → 35 | 5 | 0.0% | — | `C6008–C6012` しょっぴきってうん逮捕することをしょっぴくってお願いしますお願いします | — |
| [05:40:45.50–05:40:49.26](#t0540) | 16 → 16 | 2 | 0.0% | — | `C6041–C6042` ありがとうございました何の役にも | — |
| [05:41:23.00–05:41:24.04](#t0541) | 11 → 11 | 1 | 0.0% | — | `C6056` あそうそうあると帰るね | — |
| [05:41:40.52–05:41:41.64](#t0541) | 9 → 9 | 1 | 14.3% | — | `C6061` あ逃げ切れてるはず | — |
| [05:47:35.64–05:47:39.80](#t0547) | 25 → 25 | 4 | 0.3% | — | `C6137–C6140` あるぞありがとうございますお願いしますお願いします | — |
| [05:49:57.78–05:50:10.58](#t0549) | 37 → 37 | 2 | 0.0% | `H6662` 本当 | `C6176–C6178` gはあれ彼は8級から落下死しましたすみませんでした落下しだったんだねあのほんと | — |
| [05:52:03.62–05:52:04.74](#t0552) | 11 → 11 | 1 | 0.0% | — | `C6223` 無線できてたよねみんな | — |
| [05:52:06.02–05:52:08.02](#t0552) | 9 → 9 | 1 | 0.0% | — | `C6225–C6226` もどうせ失わないし | — |
| [05:52:22.92–05:52:26.60](#t0552) | 14 → 14 | 1 | 0.0% | — | `C6235–C6236` ねえ取りに行こう取りに行こう | — |
| [05:54:20.40–05:54:28.32](#t0554) | 16 → 16 | 1 | 0.0% | — | `C6256–C6257` 西から北回ろうと思う南から北回る | — |
| [05:58:47.94–05:58:50.10](#t0558) | 8 → 8 | 1 | 0.0% | — | `C6315–C6316` えっとどこだもう | — |
| [05:58:51.38–05:58:52.01](#t0558) | 8 → 8 | 1 | 0.0% | — | `C6317` これ行けんのそれ | — |
| [05:59:09.94–05:59:11.22](#t0559) | 9 → 9 | 1 | 0.0% | — | `C6325` あ全然信じてますよ | — |
| [05:59:18.96–05:59:21.92](#t0559) | 21 → 21 | 1 | 0.0% | — | `C6330–C6331` ここは大丈夫青いグラスでいけるか分かんない | — |
| [06:04:27.88–06:04:32.92](#t0604) | 12 → 12 | 1 | 0.0% | — | `C6421–C6423` のそんなことないの鉱石系 | — |
| [06:07:17.40–06:07:19.96](#t0607) | 12 → 12 | 1 | 15.6% | — | `C6486` うーんきっとお金なのかな | — |
| [06:10:16.46–06:10:25.26](#t0610) | 21 → 21 | 3 | 0.0% | — | `C6543–C6546` 次に行きたいですねはい次はどこなんだろう今 | — |
| [06:18:16.64–06:18:21.44](#t0618) | 9 → 9 | 1 | 0.0% | — | `C6727–C6728` 一発ずつ渡してねで | — |
| [06:21:19.50–06:21:20.30](#t0621) | 8 → 8 | 1 | 0.0% | — | `C6797` 僕もしょうもない | — |
| [06:21:35.38–06:21:38.34](#t0621) | 25 → 9 | 1 | 0.0% | — | `C6801` リュウミーシェンリュウミーシェンリュウミーシェンね | Consecutive repetition |
| [06:25:15.68–06:25:19.36](#t0625) | 24 → 18 | 1 | 0.0% | — | `C6907–C6908` あの外いないのに外の状況分かったはいはいはいはい | Consecutive repetition |
| [06:27:23.04–06:27:24.24](#t0627) | 12 → 12 | 2 | 0.0% | — | `C6939–C6940` 電話かけちゃっていいうん | — |
| [06:28:21.76–06:28:23.12](#t0628) | 9 → 9 | 1 | 0.0% | — | `C6962` え見に行っていいの | — |
| [06:28:27.25–06:28:30.62](#t0628) | 8 → 8 | 4 | 0.0% | — | `C6964–C6967` ごめんねあ待って | — |
| [06:29:04.64–06:29:05.60](#t0629) | 14 → 14 | 1 | 0.0% | — | `C6981` 乗ってていいよ乗ってていいよ | — |
| [06:30:20.76–06:30:21.96](#t0630) | 13 → 13 | 1 | 0.0% | — | `C7002` ちょっと待って今俺行ってる | — |
| [06:31:47.42–06:31:52.30](#t0631) | 12 → 10 | 1 | 1.8% | — | `C7038–C7039` かっこいいかっこいいいや | Consecutive repetition |
| [06:32:15.34–06:32:25.48](#t0632) | 55 → 43 | 10 | 0.0% | — | `C7053–C7062` ああそうなのあokokokもしもしあオッケーオッケーオッケーちょっと折り返すあかなかなうん探した探した誰だ誰だ | Consecutive repetition |
| [06:32:41.08–06:32:45.56](#t0632) | 17 → 17 | 2 | 5.1% | — | `C7076–C7078` すみませんかわいそうこの被害者あの | — |
| [06:34:42.70–06:34:44.62](#t0634) | 10 → 10 | 1 | 0.0% | — | `C7112–C7113` これはさいりますけど | — |
| [06:34:52.46–06:34:54.14](#t0634) | 9 → 9 | 1 | 0.0% | — | `C7118–C7119` 乗ってるよ乗ってる | — |
| [06:37:42.42–06:37:58.88](#t0637) | 52 → 28 | 4 | 0.0% | — | `C7174–C7177` あっbgm消すのせいだごめんごめんリーヌさんチェアの綴りチェアの綴りチェアの綴りチェアの綴りチェアの綴り | Consecutive repetition |
| [06:38:38.65–06:38:40.81](#t0638) | 20 → 20 | 2 | 0.0% | — | `C7193–C7194` あ音符モードなんだ皆さんお待たせしました | — |
| [06:38:51.37–06:38:57.22](#t0638) | 28 → 28 | 2 | 0.0% | — | `C7200–C7202` いそれを絶対楽しみにしてる一番最前線にボスにラプレゼント | — |
| [06:39:47.66–06:39:58.14](#t0639) | 25 → 25 | 4 | 0.0% | — | `C7221–C7225` そうなんだよボスさんすごい写真撮ろう写真撮ろうはっ | — |
| [06:40:50.16–06:40:59.84](#t0640) | 41 → 41 | 4 | 0.0% | — | `C7242–C7246` ビーズギャングもういいのパシもういいのパシありがとうございますそれでは確かにうちら | — |
| [06:46:09.53–06:46:10.33](#t0646) | 9 → 9 | 1 | 0.0% | — | `C7343` みんな見れますしね | — |
| [06:46:52.06–06:47:09.54](#t0646) | 56 → 32 | 8 | 0.0% | `H7840` うー | `C7356–C7364` よろしくお願いしますありがとうございましたすいませんでしたすいませんでしたすいませんでしたすいませんでしたちゃんえう | Consecutive repetition |
| [06:47:10.82–06:47:12.26](#t0647) | 8 → 8 | 2 | 0.0% | — | `C7366–C7367` かわいかったうん | — |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-a-c" name="g-a-c"></a>

### A · Strict candidates · Shorter in Cohere (58)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:12:16.26–00:12:19.46](#t0012) | 9 → 9 | 1 | 0.0% | `H0215–H0216` ずっと言えてなかった嬉 | `C0200` うれ | — |
| [00:35:03.35–00:35:07.11](#t0035) | 13 → 13 | 1 | 0.0% | `H0597–H0599` 将棋軍機だっけなんだっけあ | — | — |
| [00:54:19.80–00:54:21.88](#t0054) | 14 → 14 | 1 | 4.8% | `H1013` 屋上からぶん投げられるのかな | — | — |
| [00:54:23.72–00:54:24.92](#t0054) | 9 → 9 | 1 | 0.0% | `H1015` 僕ガレガレージとか | — | — |
| [01:00:09.09–01:00:10.45](#t0100) | 10 → 10 | 1 | 0.0% | `H1127` 今日は持ってってる俺 | — | — |
| [01:13:24.72–01:13:25.52](#t0113) | 8 → 8 | 1 | 0.0% | `H1378` 展開になっちまう | — | — |
| [01:13:28.80–01:13:34.16](#t0113) | 15 → 15 | 1 | 15.0% | `H1380–H1381` お前らひりつきてんだろなんでも | — | — |
| [01:27:12.24–01:27:13.68](#t0127) | 11 → 11 | 1 | 0.0% | `H1633` えーじゃだいぶ来てんね | — | — |
| [01:28:12.04–01:28:13.64](#t0128) | 8 → 8 | 1 | 0.0% | `H1659` 意外と見えないとこで | `C1597` ああ | — |
| [01:30:11.30–01:30:18.90](#t0130) | 14 → 14 | 2 | 0.0% | `H1699–H1701` イブキもう1人ってヘリ誰ですかあ | `C1631` あっ | — |
| [01:40:34.22–01:40:35.18](#t0140) | 10 → 10 | 1 | 0.0% | `H1876` グナスになっただけで | — | — |
| [01:43:47.97–01:43:50.77](#t0143) | 18 → 18 | 1 | 0.0% | `H1933` だと思うこの画像えこの画像の通りにえ | — | — |
| [01:46:45.12–01:46:49.36](#t0146) | 9 → 9 | 3 | 0.0% | `H1991–H1993` オッケーよせどうしたの | `C1925` うん | — |
| [02:05:32.78–02:05:33.58](#t0205) | 8 → 8 | 1 | 0.0% | `H2324` とんでもないの来たら | `C2239` えっ | — |
| [02:06:11.16–02:06:13.00](#t0206) | 10 → 10 | 1 | 0.0% | `H2335` 車が簡単にどかせんの | — | — |
| [02:08:02.66–02:08:03.78](#t0208) | 13 → 13 | 1 | 0.0% | `H2368` りけさんウーアちゃん切った | — | — |
| [02:08:55.64–02:08:59.40](#t0208) | 11 → 11 | 2 | 0.0% | `H2389–H2391` してるんだよありがとう | — | — |
| [02:09:08.16–02:09:11.76](#t0209) | 35 → 35 | 2 | 0.0% | `H2397–H2398` ベースバンクどこ守ってるのさっきで死んでさっきの死んで叫ぶのやめなきゃ | — | — |
| [02:13:01.88–02:13:11.66](#t0213) | 18 → 18 | 2 | 0.6% | `H2467–H2469` 使いたいんだったら1台でも結構いけそうま | `C2371` まあ | — |
| [02:19:41.83–02:19:43.11](#t0219) | 13 → 13 | 1 | 0.0% | `H2594` ちょっとどこ行くか悩んでる | — | — |
| [02:21:04.92–02:21:09.72](#t0221) | 21 → 21 | 2 | 0.0% | `H2622–H2624` はいそうでストレートのとこでしか出せないんでえ | `C2502` えっ | — |
| [02:24:02.94–02:24:04.38](#t0224) | 9 → 9 | 1 | 0.0% | `H2686` 後出しじゃんけんか | — | — |
| [02:26:39.21–02:26:41.37](#t0226) | 9 → 9 | 1 | 12.5% | `H2737–H2738` すみませんああもう | — | — |
| [02:41:27.19–02:41:29.83](#t0241) | 17 → 17 | 2 | 0.0% | `H3037–H3038` マジみんなが撮り終わったから撮ろう | — | — |
| [03:16:55.99–03:17:00.79](#t0316) | 17 → 17 | 1 | 0.0% | `H3759–H3760` 私がギミック担当だから持って40分 | — | — |
| [03:18:31.34–03:18:32.94](#t0318) | 19 → 19 | 1 | 0.0% | `H3790` ストレスのやつでごまかしごまかしやって | — | — |
| [03:23:59.83–03:24:01.35](#t0323) | 11 → 11 | 1 | 0.0% | `H3917` 転送とかじゃないんだよ | — | — |
| [03:41:51.44–03:41:57.60](#t0341) | 13 → 13 | 3 | 7.7% | `H4237–H4240` 待って行けそうこれあこれあ | — | — |
| [03:48:49.10–03:48:56.30](#t0348) | 14 → 14 | 1 | 0.0% | `H4372–H4373` 入んないかも高さが拾ったけど | — | — |
| [03:50:50.12–03:50:52.04](#t0350) | 15 → 15 | 1 | 0.0% | `H4411` なんかちょっとちょっと高いやつ | — | — |
| [03:52:40.95–03:52:41.59](#t0352) | 10 → 10 | 1 | 0.0% | `H4450` ありがとうございます | — | — |
| [03:52:52.23–03:52:54.07](#t0352) | 12 → 12 | 1 | 0.0% | `H4453` それ連絡しようと思ってて | — | — |
| [03:58:33.56–03:58:35.00](#t0358) | 9 → 9 | 1 | 0.0% | `H4542` いいんだよなこの車 | — | — |
| [04:16:22.28–04:16:27.16](#t0416) | 10 → 10 | 2 | 0.0% | `H4895–H4897` 死んだしんわ死んだえ | — | — |
| [04:27:24.91–04:27:26.43](#t0427) | 14 → 14 | 1 | 0.0% | `H5130` ちょっと説明をするんですけど | — | — |
| [04:34:25.31–04:34:44.07](#t0434) | 36 → 36 | 2 | 0.0% | `H5287–H5289` ホテルからのパワーはもらった方がいいもう車線切ってこっち側に集中ってこと | — | — |
| [04:36:26.84–04:36:31.24](#t0436) | 8 → 8 | 1 | 0.0% | `H5313–H5314` 落とすもう大丈夫そう | `C5041` 音す | — |
| [04:38:39.54–04:38:40.66](#t0438) | 14 → 14 | 1 | 7.1% | `H5344` これ500なんだけどちょっと | — | — |
| [04:48:30.32–04:48:36.80](#t0448) | 19 → 19 | 3 | 0.0% | `H5498–H5501` エイトだよしなるんだいい人すぎるなんか | — | — |
| [04:48:52.04–04:48:53.56](#t0448) | 14 → 14 | 1 | 3.9% | `H5507` 置いちゃっていいと思いますよ | — | — |
| [05:05:21.48–05:05:38.36](#t0505) | 30 → 30 | 4 | 9.9% | `H5802–H5805` バイク触りたくねバグりそうこれラムチはい私がさ受注場所行ったらさ | `C5454` はい | — |
| [05:10:47.17–05:10:48.13](#t0510) | 13 → 13 | 1 | 0.0% | `H5887` ピックしたいってことだよね | — | — |
| [05:10:58.45–05:11:04.74](#t0510) | 21 → 21 | 2 | 0.0% | `H5892–H5893` もう1回言うんだけどさかいさん聞ける今って | — | — |
| [05:11:12.10–05:11:15.46](#t0511) | 32 → 32 | 2 | 11.9% | `H5896–H5897` まず最初にサウさんに出てもらおうと思っててその後に出る感じにする | — | — |
| [05:22:00.41–05:22:05.77](#t0522) | 15 → 15 | 1 | 0.0% | `H6090–H6091` 俺さ入った2人でゆっくり入った | — | — |
| [05:23:02.72–05:23:07.28](#t0523) | 9 → 9 | 1 | 14.6% | `H6113–H6114` ごめん正面出るでも | — | — |
| [05:35:30.02–05:35:34.66](#t0535) | 15 → 15 | 2 | 0.0% | `H6386–H6387` 5分で5分でない5分にしてます | — | — |
| [05:38:38.47–05:38:38.87](#t0538) | 8 → 8 | 1 | 0.0% | `H6446` めっちゃかわいい | — | — |
| [05:49:30.06–05:49:35.42](#t0549) | 23 → 23 | 1 | 0.0% | `H6653–H6654` お金をいっぱい渡すよ金持ちって10発をいっぱい | — | — |
| [05:53:41.08–05:53:41.88](#t0553) | 8 → 8 | 1 | 0.0% | `H6730` ラークいるんで気をつ | `C6246–C6247` 気を | — |
| [06:15:10.99–06:15:12.67](#t0615) | 12 → 12 | 1 | 0.0% | `H7202` お願い1回1回声かけてみて | `C6653` の | — |
| [06:20:56.79–06:21:02.79](#t0620) | 15 → 15 | 1 | 0.0% | `H7331–H7332` いいって今やんなくてプリントに | — | — |
| [06:23:09.25–06:23:10.61](#t0623) | 12 → 8 | 1 | 0.0% | `H7375–H7376` いいやつやんそうそうそう | — | Consecutive repetition |
| [06:28:47.32–06:28:52.60](#t0628) | 23 → 23 | 2 | 0.0% | `H7486–H7487` 話したいことあってロさんグレごめんね危なかった | — | — |
| [06:31:38.33–06:31:38.89](#t0631) | 8 → 8 | 1 | 0.0% | `H7539` 頑張ってください | — | — |
| [06:49:45.98–06:49:46.86](#t0649) | 11 → 11 | 1 | 0.0% | `H7898` ああそうだったごめんね | — | — |
| [06:50:10.77–06:50:16.13](#t0650) | 26 → 26 | 2 | 10.7% | `H7907–H7909` 意味わかんないなんでうち起きてんだろうこれやめろこれ | — | — |
| [06:53:17.79–06:53:22.03](#t0653) | 18 → 18 | 1 | 0.0% | `H7978–H7979` でみんなちらっとこうか僕ね明日早くて | — | — |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-b-h" name="g-b-h"></a>

### B · Other one-sided differences · Shorter in Haas (107)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:04:14.18–00:04:19.30](#t0004) | 15 → 15 | 1 | 0.0% | — | `C0048–C0049` あれどれぐらいあったらうれしい | — |
| [00:07:05.90–00:07:09.18](#t0007) | 11 → 11 | 0 | — | `H0104` て | `C0108` たらいつでも行けなくなる | — |
| [00:08:44.40–00:08:49.36](#t0008) | 9 → 9 | 0 | — | `H0145` ます | `C0143` 残りは全部分かりました | — |
| [00:09:22.88–00:09:27.28](#t0009) | 10 → 10 | 0 | — | — | `C0151` どうしようどうしよう | — |
| [00:16:23.16–00:16:29.16](#t0016) | 8 → 8 | 0 | — | — | `C0278–C0279` があってああもう | — |
| [00:16:38.28–00:16:39.72](#t0016) | 9 → 9 | 0 | — | `H0306` は | `C0284` ぜひ遊びに来てくださ | — |
| [00:32:10.74–00:32:19.38](#t0032) | 19 → 19 | 0 | — | `H0528` おも | `C0477–C0478` なるほどなるほどディスコードにも書いてるぜ | — |
| [00:35:52.56–00:35:54.00](#t0035) | 8 → 8 | 2 | 21.1% | — | `C0570–C0571` うんでも正直俺も | — |
| [00:36:30.32–00:36:32.48](#t0036) | 8 → 8 | 0 | — | `H0629` 爆弾 | `C0590–C0591` うよ爆弾やろうボマー | — |
| [00:37:22.11–00:37:34.68](#t0037) | 10 → 10 | 0 | — | `H0647` ん | `C0607–C0608` 芋繊完全にしてようわ何 | — |
| [00:42:33.40–00:42:34.84](#t0042) | 11 → 11 | 1 | 100.0% | — | `C0748` そう本当にそうなんだよ | — |
| [00:44:04.04–00:44:15.64](#t0044) | 15 → 15 | 0 | — | — | `C0787–C0788` それはさ何国何国の武将なのあの | — |
| [00:57:34.26–00:57:38.42](#t0057) | 8 → 8 | 0 | — | — | `C1074–C1075` いう話をしてたあ | — |
| [01:03:53.68–01:04:00.64](#t0103) | 16 → 16 | 1 | 0.0% | `H1174` 東塔 | `C1170–C1171` エディが1枚レース党がエディさん西党 | — |
| [01:05:39.12–01:05:47.60](#t0105) | 15 → 15 | 0 | — | `H1204` 星7 | `C1196–C1197` らこっちの方で理解したこっちの名前 | — |
| [01:06:55.40–01:06:59.88](#t0106) | 13 → 13 | 0 | — | — | `C1214` だよね確かに書いてないよね | — |
| [01:16:38.40–01:16:44.24](#t0116) | 14 → 14 | 0 | — | — | `C1394–C1395` あっえっうんネルさんネルさん | — |
| [01:27:27.94–01:27:29.06](#t0127) | 8 → 8 | 0 | — | — | `C1576` ですそうですそう | — |
| [01:28:19.68–01:28:27.60](#t0128) | 9 → 9 | 0 | — | — | `C1598` あっそうでもこれは | — |
| [01:31:13.22–01:31:17.94](#t0131) | 12 → 12 | 0 | — | `H1723` です | `C1656–C1657` 232の7の左側みたいなこの | — |
| [01:31:29.94–01:31:36.90](#t0131) | 22 → 18 | 0 | — | — | `C1663` あったあったありましたはいはいはいすいません | Consecutive repetition |
| [01:33:18.64–01:33:24.40](#t0133) | 12 → 12 | 0 | — | — | `C1685` 車とかを正面に詰めようか | — |
| [01:34:49.22–01:34:53.06](#t0134) | 9 → 9 | 0 | — | — | `C1710–C1711` い人ちょっと待って | — |
| [01:35:30.42–01:35:31.14](#t0135) | 8 → 8 | 1 | 100.0% | — | `C1726` あれいなくなった | — |
| [01:36:19.40–01:36:25.00](#t0136) | 10 → 10 | 1 | 0.0% | — | `C1740–C1741` あっプリッツリモセン | — |
| [01:37:00.14–01:37:03.26](#t0137) | 8 → 8 | 0 | — | — | `C1750` プリちゃんが70 | — |
| [01:38:09.82–01:38:16.86](#t0138) | 18 → 18 | 0 | — | `H1834` 2層 | `C1775` 7171とクロスめっちゃ離れた位置に西東 | — |
| [01:38:45.56–01:38:49.96](#t0138) | 12 → 12 | 0 | — | `H1846` でも | `C1782` 青木を切って貼り付いてるよね | — |
| [01:38:52.92–01:39:02.78](#t0138) | 14 → 14 | 0 | — | — | `C1784–C1785` 打てるここら辺の鉄道があると | — |
| [01:38:58.44–01:39:03.66](#t0138) | 13 → 13 | 0 | — | `H1849` に | `C1785–C1786` 心に入るからそれまではそれで | — |
| [01:39:13.10–01:39:17.42](#t0139) | 12 → 8 | 0 | — | — | `C1790–C1791` そうそうそうじゃあ2班は | Consecutive repetition |
| [01:39:56.96–01:40:01.84](#t0139) | 10 → 10 | 0 | — | — | `C1806` そうじゃないと山上の | — |
| [01:42:23.38–01:42:25.38](#t0142) | 9 → 9 | 0 | — | — | `C1846` イグナスの人2台で | — |
| [01:43:35.68–01:43:42.48](#t0143) | 9 → 9 | 0 | — | — | `C1862` ああオッケーあれ何 | — |
| [01:49:08.94–01:49:15.02](#t0149) | 8 → 8 | 1 | 0.0% | — | `C1974–C1976` いないうんだって | — |
| [01:49:16.30–01:49:21.82](#t0149) | 16 → 16 | 0 | — | — | `C1977` いけるようにはなったけどね救急も | — |
| [01:49:23.90–01:49:29.82](#t0149) | 8 → 8 | 0 | — | — | `C1978` ってるのに普通に | — |
| [01:49:31.10–01:49:35.42](#t0149) | 11 → 11 | 0 | — | `H2053` 西塔 | `C1979` そんなに入ってないんだ2層 | — |
| [01:49:35.82–01:49:48.44](#t0149) | 16 → 16 | 0 | — | `H2055` 一望 | `C1980–C1981` 最初余裕ある時多めに撃ち込みます1号 | — |
| [01:50:01.40–01:50:07.08](#t0150) | 11 → 11 | 0 | — | — | `C1985` あっ死んだじゃんだって | — |
| [01:58:59.24–01:59:01.48](#t0158) | 13 → 13 | 0 | — | — | `C2117` トラックどかされてるからね | — |
| [02:02:08.44–02:02:11.80](#t0202) | 16 → 16 | 0 | — | `H2285` 前 | `C2200` ただグレあったらグレ投げてもいいよ | — |
| [02:04:28.02–02:05:03.98](#t0204) | 87 → 63 | 5 | 100.0% | `H2314` 4 | `C2226–C2232` 47今回これいけすよレインここめっちゃいるレインブレインやばいやめっちゃいるめっちゃいるめっちゃいるめっちゃいるめっちゃいるあの誤送します下200なんだけどマジでグレーありすぎ | Consecutive repetition |
| [02:05:43.82–02:05:49.10](#t0205) | 20 → 20 | 0 | — | — | `C2241` ジャニーバイクで1回無敵判定で消えるから | — |
| [02:08:46.28–02:08:47.48](#t0208) | 8 → 8 | 0 | — | — | `C2295` 会いに行きますわ | — |
| [02:10:12.52–02:10:15.88](#t0210) | 9 → 9 | 0 | — | — | `C2321` マゼタさんごはんに | — |
| [02:13:50.12–02:13:56.92](#t0213) | 35 → 35 | 0 | — | — | `C2381–C2382` 言うてスライディングできる場所がないっていうかこけちゃうんですよねうん | — |
| [02:14:48.19–02:14:58.52](#t0214) | 18 → 18 | 0 | — | — | `C2393–C2394` な確かにダウンした警察ちょっとうるさ | — |
| [02:17:30.40–02:17:41.68](#t0217) | 8 → 8 | 0 | — | `H2558–H2559` なん | `C2443–C2444` 分かんない怪しいね何 | — |
| [02:21:44.64–02:21:48.72](#t0221) | 8 → 8 | 0 | — | — | `C2515` 誰かメイブバンク | — |
| [02:40:13.90–02:40:19.18](#t0240) | 21 → 21 | 2 | 25.8% | — | `C2892–C2894` 行って終わったけどどういうことどういうこと | — |
| [02:42:25.96–02:42:28.60](#t0242) | 9 → 9 | 0 | — | — | `C2957` やることはいけない | — |
| [02:43:37.12–02:43:54.32](#t0243) | 9 → 9 | 0 | — | `H3092` ま | `C2992–C2993` うんということでまあ | — |
| [03:05:21.72–03:05:26.76](#t0305) | 22 → 22 | 2 | 59.1% | `H3529` え | `C3461–C3463` まあ一回もやってないもんねまあまあ確かにじゃあ | — |
| [03:06:09.66–03:06:16.12](#t0306) | 13 → 13 | 0 | — | — | `C3479` の交換ああ時間の交換向こう | — |
| [03:14:20.04–03:14:23.80](#t0314) | 24 → 24 | 0 | — | — | `C3605` 一旦電話しちゃおうかちょっと待って野瀬さんのその | — |
| [03:18:45.06–03:18:47.46](#t0318) | 9 → 9 | 2 | 87.7% | — | `C3697–C3699` だはいお願いします | — |
| [03:22:01.44–03:22:07.52](#t0322) | 8 → 8 | 0 | — | `H3875` ます | `C3778–C3779` くる待ってこれってさ | — |
| [03:23:49.84–03:23:52.40](#t0323) | 14 → 14 | 0 | — | — | `C3823` 2個しかうん今もう出来上がっ | — |
| [03:25:37.16–03:25:42.92](#t0325) | 9 → 9 | 0 | — | — | `C3866` ダイヤビビさん今日 | — |
| [03:33:04.62–03:33:05.26](#t0333) | 8 → 8 | 0 | — | — | `C3988` ちょっと待ってね | — |
| [03:39:35.90–03:39:39.02](#t0339) | 11 → 11 | 0 | — | — | `C4113` りがとうございますあっ | — |
| [03:48:31.86–03:48:38.50](#t0348) | 20 → 20 | 0 | — | — | `C4242–C4243` ある1である1である誰かそれをかけ詰める | — |
| [03:48:48.60–03:48:54.20](#t0348) | 9 → 9 | 0 | — | `H4372` よね | `C4247–C4248` うまいと思うのせのほう | — |
| [03:50:57.98–03:50:59.10](#t0350) | 14 → 14 | 1 | 28.6% | — | `C4277` どうやってみんなこれ詰めるの | — |
| [03:52:05.80–03:52:13.72](#t0352) | 8 → 8 | 0 | — | `H4439` て | `C4312–C4313` といてちょっと待っ | — |
| [03:53:28.44–03:53:33.72](#t0353) | 14 → 14 | 1 | 0.0% | — | `C4333–C4335` スーパーさんえっスーパーさん | — |
| [03:57:57.44–03:57:59.36](#t0357) | 8 → 8 | 0 | — | — | `C4393` まあ俺らの実力が | — |
| [04:04:55.04–04:05:00.88](#t0404) | 9 → 9 | 1 | 0.0% | — | `C4489–C4490` えっとまあほんとに | — |
| [04:06:41.24–04:06:48.60](#t0406) | 12 → 12 | 0 | — | — | `C4518–C4519` パルクールできるあってか | — |
| [04:19:18.94–04:19:24.14](#t0419) | 9 → 9 | 0 | — | — | `C4725` へえスモークなんだ | — |
| [04:24:31.76–04:24:32.56](#t0424) | 8 → 8 | 1 | 100.0% | — | `C4816` 変えたりもできる | — |
| [04:25:20.70–04:25:29.82](#t0425) | 24 → 24 | 1 | 98.0% | `H5081` ます | `C4831–C4833` ます確かに全然時間あれだったら全然あとで大丈夫ですあ | — |
| [04:25:57.62–04:26:00.02](#t0425) | 11 → 11 | 0 | — | — | `C4848` お母さん一つ聞いていい | — |
| [04:27:30.36–04:27:33.72](#t0427) | 9 → 9 | 0 | — | — | `C4891` ヘリピンクでここに | — |
| [04:33:20.56–04:33:25.44](#t0433) | 10 → 10 | 0 | — | `H5267` ぞ | `C5011` と思ったねそうだね今の | — |
| [04:34:01.72–04:34:06.66](#t0434) | 8 → 8 | 0 | — | `H5281` な | `C5022` 聞く聞くききくきく | — |
| [04:47:05.64–04:47:07.80](#t0447) | 11 → 11 | 0 | — | — | `C5194–C5195` うございましたありがと | — |
| [05:19:59.74–05:20:04.14](#t0519) | 22 → 22 | 0 | — | — | `C5643` パラシュートパラシュート89パラシュート89 | — |
| [05:21:32.14–05:21:41.18](#t0521) | 8 → 8 | 0 | — | `H6075` て | `C5661–C5662` た正面来た正面来た | — |
| [05:22:10.38–05:22:13.58](#t0522) | 11 → 11 | 0 | — | — | `C5669` 今死んだんじゃねえ頭で | — |
| [05:23:24.68–05:23:35.96](#t0523) | 10 → 10 | 0 | — | — | `C5683–C5684` 屋上が落ちてないから | — |
| [05:23:49.76–05:23:55.36](#t0523) | 8 → 8 | 0 | — | — | `C5688` オッケーオッケー | — |
| [05:27:27.54–05:27:31.38](#t0527) | 8 → 8 | 0 | — | `H6220` 89 | `C5768` 右張り付いてるよルハ | — |
| [05:28:54.82–05:28:57.70](#t0528) | 11 → 11 | 0 | — | — | `C5797–C5798` マル邪魔するよホワイト | — |
| [05:35:14.12–05:35:18.76](#t0535) | 11 → 11 | 0 | — | `H6381` え | `C5909` ありがとうございますえっ | — |
| [05:36:05.44–05:36:13.84](#t0536) | 13 → 13 | 0 | — | `H6401` そら | `C5919–C5920` 待ってるわけじゃないからそりゃ | — |
| [05:37:39.54–05:37:40.50](#t0537) | 8 → 8 | 1 | 100.0% | — | `C5952` いや頑張ったぞよ | — |
| [05:48:29.54–05:48:31.78](#t0548) | 11 → 11 | 0 | — | — | `C6154` だから必要なかったんだ | — |
| [05:50:50.54–05:50:59.82](#t0550) | 10 → 10 | 1 | 0.0% | — | `C6194–C6195` 待って確かにトラック | — |
| [06:01:36.66–06:01:40.18](#t0601) | 15 → 15 | 0 | — | `H6887` すよ | `C6380` 向こうでこのアイコンの方向かってる | — |
| [06:08:51.70–06:08:57.86](#t0608) | 8 → 8 | 0 | — | — | `C6522–C6523` ね普通にもうもう | — |
| [06:11:33.00–06:11:36.92](#t0611) | 16 → 16 | 0 | — | — | `C6567` おったんですけどおったんですけど | — |
| [06:21:16.62–06:21:19.34](#t0621) | 8 → 8 | 0 | — | — | `C6796` いやごめんなさい | — |
| [06:22:44.64–06:22:47.23](#t0622) | 10 → 10 | 1 | 0.0% | — | `C6829–C6830` でもカレーさん途中の | — |
| [06:24:46.86–06:24:58.70](#t0624) | 39 → 35 | 5 | 100.0% | `H7420` す | `C6894–C6899` す誰だダイヤのウーバーに来ましたあああああウーバーダイヤウーバー届けてくれたんだ | Consecutive repetition |
| [06:25:09.44–06:25:11.52](#t0625) | 12 → 12 | 0 | — | — | `C6904` なんかギャングボス会議を | — |
| [06:25:22.80–06:25:27.04](#t0625) | 8 → 8 | 0 | — | `H7428` 分配 | `C6910` これあの報酬分配あの | — |
| [06:27:11.60–06:27:18.96](#t0627) | 11 → 11 | 0 | — | `H7460` 問題 | `C6936–C6937` このダイヤの2つだからいや | — |
| [06:28:59.60–06:29:00.72](#t0628) | 8 → 8 | 0 | — | — | `C6979` めっちゃめっちゃ | — |
| [06:30:41.04–06:30:45.68](#t0630) | 20 → 20 | 3 | 48.3% | — | `C7011–C7013` あ今来たラスの部屋から入ると分かりやすい | — |
| [06:30:55.20–06:30:59.28](#t0630) | 9 → 9 | 1 | 0.0% | — | `C7017–C7018` 男だじゃあ成瀬さん | — |
| [06:37:05.52–06:37:07.68](#t0637) | 11 → 11 | 0 | — | — | `C7163` でもまだ紫来てなくない | — |
| [06:45:56.20–06:45:58.20](#t0645) | 10 → 10 | 1 | 36.5% | `H7821` こと | `C7338` それだけ言っちゃダメです | — |
| [06:46:01.64–06:46:05.00](#t0646) | 8 → 8 | 0 | — | — | `C7340–C7341` じゃないですかね | — |
| [06:51:33.80–06:51:39.48](#t0651) | 13 → 13 | 1 | 100.0% | — | `C7467–C7468` いやいや生き返ってますもう | — |
| [06:52:43.00–06:52:48.52](#t0652) | 9 → 9 | 1 | 100.0% | `H7963` けど | `C7491–C7493` んだよビビりすぎていや | — |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-b-c" name="g-b-c"></a>

### B · Other one-sided differences · Shorter in Cohere (73)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:34:48.75–00:34:51.55](#t0034) | 8 → 8 | 0 | — | `H0590–H0591` 持ってくんの忘れ1 | `C0531` 一 | — |
| [00:38:51.32–00:38:56.28](#t0038) | 10 → 10 | 0 | — | `H0682–H0683` ハンターみたいな突然 | — | — |
| [00:38:59.64–00:39:06.36](#t0038) | 13 → 13 | 0 | — | `H0685` 死ぬのみたいなさ山の中ざっくり | `C0651` 雑に | — |
| [00:39:13.29–00:39:15.53](#t0039) | 9 → 9 | 0 | — | `H0689` 死に方すんだっけ名前忘 | `C0655–C0656` ねあ | — |
| [00:42:38.32–00:42:43.28](#t0042) | 10 → 10 | 0 | — | `H0763` そうかわかんないから | — | — |
| [00:43:17.63–00:43:20.35](#t0043) | 8 → 8 | 0 | — | `H0777` ラムキングダムは | — | — |
| [00:45:06.21–00:45:09.01](#t0045) | 10 → 10 | 0 | — | `H0814` 何の話してんだよお前 | — | — |
| [00:45:19.89–00:45:23.57](#t0045) | 9 → 9 | 0 | — | `H0819` お前だから違う違う | — | — |
| [00:49:17.02–00:49:20.62](#t0049) | 9 → 9 | 0 | — | `H0908–H0909` らみたいな感じでえ | — | — |
| [01:05:04.39–01:05:07.11](#t0105) | 15 → 15 | 0 | — | `H1192` ねこれガレージ逃げじゃないんだ | — | — |
| [01:07:33.21–01:07:35.13](#t0107) | 9 → 9 | 0 | — | `H1250–H1251` 人もやれば嬉しいな1 | `C1230` 一 | — |
| [01:13:59.03–01:14:04.31](#t0113) | 11 → 11 | 0 | — | `H1389–H1390` カさんが来てくれたらシカ | `C1342` ク | — |
| [01:35:13.70–01:35:18.34](#t0135) | 17 → 17 | 0 | — | `H1787–H1788` エミタイさんって車何で行ってます今 | — | — |
| [01:42:33.26–01:42:36.70](#t0142) | 8 → 8 | 0 | — | `H1910` 街じゃないとこセリー | `C1849` セリ | — |
| [01:43:35.89–01:43:38.77](#t0143) | 12 → 12 | 0 | — | `H1930` パラゴンでぶっ飛ばすだけ | — | — |
| [01:46:55.99–01:46:59.35](#t0146) | 15 → 15 | 0 | — | `H1996` この特に聞くのやめてほしいんだよな | `C1928` 特に | — |
| [01:48:48.63–01:48:51.83](#t0148) | 17 → 17 | 1 | 100.0% | `H2039–H2041` やったっていいけどねそれうんあとは | — | — |
| [01:58:07.24–01:58:08.04](#t0158) | 8 → 8 | 1 | 38.7% | `H2182` ジャニーを車戻す | — | — |
| [02:08:06.02–02:08:07.30](#t0208) | 10 → 10 | 1 | 48.4% | `H2370` 切ってないなら切るよ | — | — |
| [02:11:42.72–02:11:44.64](#t0211) | 10 → 10 | 0 | — | `H2436` いないと2人降りてま | — | — |
| [02:12:19.66–02:12:20.62](#t0212) | 9 → 9 | 0 | — | `H2448` 水下がらないといけない | `C2359` 三つ | — |
| [02:12:26.54–02:12:32.62](#t0212) | 8 → 8 | 1 | 0.0% | `H2451–H2453` ない部分よなそうまく | `C2362–C2363` 誘惑 | — |
| [02:18:23.43–02:18:26.55](#t0218) | 11 → 11 | 0 | — | `H2574–H2575` ございましたありがとう | — | — |
| [02:19:38.23–02:19:40.15](#t0219) | 8 → 8 | 0 | — | `H2591–H2592` そうあいいですよ | — | — |
| [02:21:09.80–02:21:15.00](#t0221) | 8 → 8 | 0 | — | `H2625–H2626` れなんですけどあ | — | — |
| [02:21:33.57–02:21:37.33](#t0221) | 13 → 13 | 0 | — | `H2637–H2638` かさすがに借りた車でやっぱ | — | — |
| [02:31:56.69–02:32:05.33](#t0231) | 13 → 13 | 1 | 23.1% | `H2838–H2840` 上屋上取られてたのだから屋 | — | — |
| [02:33:31.66–02:33:42.06](#t0233) | 14 → 14 | 0 | — | `H2874–H2875` に乗ってさすがに無理だよね塀 | — | — |
| [02:38:41.58–02:38:45.02](#t0238) | 17 → 17 | 0 | — | `H2980` 1個だけでもいいからっていうのだっ | — | — |
| [02:43:36.28–02:43:38.44](#t0243) | 18 → 18 | 1 | 51.9% | `H3089` 休みだと思ってたから予定入れちゃった | — | — |
| [02:57:12.38–02:57:15.26](#t0257) | 9 → 9 | 0 | — | `H3352` そうか確定で取れんのか | `C3269` ない | — |
| [02:58:06.24–02:58:13.52](#t0258) | 19 → 19 | 1 | 25.0% | `H3376–H3377` 万能接合剤4個を犯罪用大型パッター3つえー | `C3295` 3つ | — |
| [02:58:55.70–02:58:58.90](#t0258) | 12 → 12 | 0 | — | `H3392` ちょっと申し訳ないんですけど | `C3312–C3313` いや | — |
| [03:12:37.62–03:12:41.30](#t0312) | 8 → 8 | 0 | — | `H3671` 昨日やってなかったし | `C3573` よう | — |
| [03:19:19.58–03:19:22.06](#t0319) | 8 → 8 | 0 | — | `H3812` なんだそうなんだ | — | — |
| [03:20:03.48–03:20:07.56](#t0320) | 11 → 11 | 1 | 0.0% | `H3829–H3831` ビルはあるでしょこれあの | `C3734` あ | — |
| [03:24:06.31–03:24:09.03](#t0324) | 10 → 10 | 0 | — | `H3919–H3920` でいいのこれグレ転送 | — | — |
| [03:24:17.91–03:24:22.39](#t0324) | 15 → 11 | 0 | — | `H3926–H3927` んのこれできるのかなえねえねえねえ | `C3834` るの | Consecutive repetition |
| [03:24:23.07–03:24:29.79](#t0324) | 8 → 8 | 0 | — | `H3928` る最悪だそうなんか | `C3837` た | — |
| [03:24:45.55–03:24:49.07](#t0324) | 11 → 11 | 0 | — | `H3935–H3936` ってもうミミさんが今持 | — | — |
| [03:25:46.82–03:25:48.66](#t0325) | 12 → 12 | 2 | 60.7% | `H3955–H3956` ねダイヤみたいなもんだから | `C3869` も | — |
| [03:27:10.18–03:27:15.14](#t0327) | 14 → 14 | 0 | — | `H3984` 中にクリー全部入れといたんで | — | — |
| [03:31:46.22–03:31:50.46](#t0331) | 8 → 8 | 1 | 0.0% | `H4038–H4039` 意外ともうちょっとえ | `C3951` えっ | — |
| [03:51:25.60–03:51:28.48](#t0351) | 13 → 13 | 0 | — | `H4426` ともう確実に乗せれる車を今 | — | — |
| [03:59:40.81–03:59:41.93](#t0359) | 8 → 8 | 0 | — | `H4567–H4568` すこれで終わりで | — | — |
| [04:23:40.07–04:23:41.27](#t0423) | 9 → 9 | 1 | 100.0% | `H5050` 聞かないのかこれは | — | — |
| [04:32:54.68–04:32:56.84](#t0432) | 8 → 8 | 0 | — | `H5257` 持ってるけどいる | — | — |
| [04:34:15.87–04:34:18.59](#t0434) | 8 → 8 | 0 | — | `H5283` 多分設定してないやえ | `C5025` えっ | — |
| [04:42:42.79–04:42:44.87](#t0442) | 10 → 10 | 0 | — | `H5410` ありがとうございます | — | — |
| [04:48:49.80–04:48:51.96](#t0448) | 9 → 9 | 0 | — | `H5506` て置くよねもう置い | — | — |
| [04:55:23.82–04:55:29.10](#t0455) | 11 → 11 | 1 | 0.0% | `H5644–H5645` うわ確かになそれもそうさん | `C5324` そう | — |
| [05:15:11.04–05:15:16.48](#t0515) | 10 → 10 | 1 | 57.1% | `H5958–H5959` の監督きた後練習した | — | — |
| [05:22:35.36–05:22:36.64](#t0522) | 8 → 8 | 0 | — | `H6105` オッケーオッケー | — | — |
| [05:23:34.89–05:23:40.33](#t0523) | 8 → 8 | 0 | — | `H6126–H6127` 墜落1機終わった | — | — |
| [05:27:59.76–05:28:01.28](#t0527) | 8 → 8 | 0 | — | `H6236` 鍵開けるタイプと | — | — |
| [05:32:50.38–05:32:52.14](#t0532) | 18 → 18 | 2 | 36.4% | `H6330–H6331` 丸1そろそろつけよう丸1そろそろつけよう | `C5854` いつ | — |
| [05:40:18.46–05:40:20.70](#t0540) | 8 → 8 | 0 | — | `H6485` ラスト緊張するよ | — | — |
| [05:50:37.40–05:50:39.32](#t0550) | 12 → 12 | 0 | — | `H6677` これは絶対に取りましょう | — | — |
| [05:52:14.35–05:52:15.55](#t0552) | 9 → 9 | 0 | — | `H6708` 確かにいけるもんな | — | — |
| [05:53:48.36–05:53:53.08](#t0553) | 8 → 8 | 0 | — | `H6732` でも参加してくれ | — | — |
| [05:56:13.64–05:56:15.40](#t0556) | 9 → 9 | 0 | — | `H6787` たメカニック出たから | `C6281` く | — |
| [06:00:13.26–06:00:15.90](#t0600) | 12 → 12 | 0 | — | `H6861` 心できたらいいのになこれ | — | — |
| [06:00:27.50–06:00:33.82](#t0600) | 21 → 21 | 1 | 29.2% | `H6866–H6867` 行くって早くないもう私たちが曲がってきてる | — | — |
| [06:06:45.79–06:06:50.43](#t0606) | 11 → 11 | 2 | 27.1% | `H7020–H7021` そうなんで終わんねこれ | — | — |
| [06:08:25.58–06:08:29.58](#t0608) | 8 → 8 | 0 | — | `H7059` じゃあ何のために | — | — |
| [06:08:56.37–06:09:00.45](#t0608) | 10 → 10 | 0 | — | `H7070` 見てたってことずっと | — | — |
| [06:22:17.76–06:22:19.20](#t0622) | 9 → 9 | 0 | — | `H7355` 呪われてんだよあそこ | `C6816` の | — |
| [06:23:27.49–06:23:28.45](#t0623) | 11 → 11 | 2 | 72.7% | `H7385–H7386` お帰りなさいありがとう | — | — |
| [06:24:16.54–06:24:19.26](#t0624) | 11 → 11 | 0 | — | `H7408` これ引っかかったからさ | — | — |
| [06:25:29.49–06:25:33.81](#t0625) | 18 → 18 | 1 | 0.0% | `H7431–H7432` お願いしていいですか半分を取ればいいから | `C6913` 半分 | — |
| [06:44:06.24–06:44:14.76](#t0644) | 13 → 13 | 0 | — | `H7778–H7779` ってあったりしますかおうち | — | — |
| [06:45:13.06–06:45:20.90](#t0645) | 38 → 38 | 1 | 100.0% | `H7805–H7806` はい変な僕らだから追い詰められてる状況ありがとうございますじゃあ把握したので | — | — |
| [06:52:04.63–06:52:06.95](#t0652) | 9 → 9 | 0 | — | `H7952` スルーでいいのかな | — | — |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-c-h" name="g-c-h"></a>

### C · Short passages or disagreements · Shorter in Haas (269)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:01:43.04–00:02:02.48](#t0001) | 5 → 5 | 1 | 0.0% | `H0010` 嘘 | `C0010–C0011` うんいやそう | — |
| [00:06:06.56–00:06:07.61](#t0006) | 6 → 6 | 1 | 18.1% | — | `C0086` ああそうそう | — |
| [00:06:30.50–00:06:37.38](#t0006) | 7 → 7 | 0 | — | — | `C0096–C0097` ってああ皆さん | — |
| [00:09:28.40–00:09:33.20](#t0009) | 5 → 5 | 0 | — | `H0159` かも | `C0152` こだったじゃあ | — |
| [00:12:36.80–00:12:38.64](#t0012) | 7 → 7 | 1 | 0.0% | `H0220` はー | `C0206–C0207` やっぱりそうだわは | — |
| [00:12:49.92–00:12:50.80](#t0012) | 6 → 6 | 1 | 20.5% | — | `C0210` あそうなんだ | — |
| [00:15:25.44–00:15:27.76](#t0015) | 7 → 7 | 0 | — | — | `C0259` としてちょっと | — |
| [00:18:53.64–00:18:55.40](#t0018) | 6 → 6 | 0 | — | — | `C0320` 僕はギミック | — |
| [00:20:12.84–00:20:16.20](#t0020) | 6 → 6 | 0 | — | — | `C0352` メインの配置 | — |
| [00:20:58.44–00:21:02.04](#t0020) | 10 → 10 | 0 | — | `H0389` 案内者が | `C0365–C0366` ボイス終わったら案内しながら | Text on both sides |
| [00:24:42.64–00:24:47.68](#t0024) | 6 → 6 | 0 | — | `H0432` ま場所 | `C0404` あっ場所も何だっけ | Text on both sides |
| [00:29:38.90–00:29:41.22](#t0029) | 8 → 8 | 1 | 0.0% | `H0488` あok | `C0446–C0447` 終わりましたあオッケー | Text on both sides |
| [00:31:50.42–00:31:55.38](#t0031) | 5 → 5 | 0 | — | — | `C0476` でしたっけ | — |
| [00:35:59.52–00:36:02.40](#t0035) | 5 → 5 | 1 | 0.0% | — | `C0576–C0577` グリーンド | — |
| [00:36:26.96–00:36:29.76](#t0036) | 7 → 7 | 1 | 33.3% | `H0627–H0628` ね現する | `C0588–C0589` ゲンスルーねゲンスルー | Text on both sides |
| [00:36:36.56–00:36:38.56](#t0036) | 6 → 6 | 0 | — | `H0631` あれだけお得な人 | `C0594` えなんだけどドッジボールの話 | Text on both sides |
| [00:36:46.48–00:36:50.48](#t0036) | 5 → 5 | 0 | — | `H0633` ねえ | `C0600` それはひそかね | — |
| [00:36:59.44–00:37:06.08](#t0036) | 6 → 6 | 0 | — | — | `C0603` うあのうわ最 | — |
| [00:37:58.52–00:38:00.76](#t0037) | 5 → 5 | 0 | — | — | `C0619–C0620` じゃないグ | — |
| [00:39:53.30–00:39:56.66](#t0039) | 11 → 5 | 0 | — | `H0702` け | `C0672` まあまあまあまあどっちも | Consecutive repetition |
| [00:42:01.64–00:42:04.04](#t0042) | 5 → 5 | 0 | — | — | `C0730` してるの何 | — |
| [00:42:04.92–00:42:06.92](#t0042) | 5 → 5 | 0 | — | — | `C0732` 暗黒大陸編 | — |
| [00:44:04.04–00:44:09.80](#t0044) | 7 → 7 | 0 | — | — | `C0787` タリオタリオタ | — |
| [00:44:44.66–00:44:46.18](#t0044) | 9 → 9 | 2 | 47.2% | `H0805–H0806` なるやつ | `C0800–C0801` 何どこから生まれたやつなの | Text on both sides |
| [00:45:15.29–00:45:19.76](#t0045) | 6 → 6 | 2 | 0.0% | — | `C0814–C0816` いや違う明治 | — |
| [00:49:45.64–00:49:48.52](#t0049) | 5 → 5 | 0 | — | `H0923` でも | `C0931–C0932` 的にじゃあもう | — |
| [00:52:37.52–00:52:40.96](#t0052) | 5 → 5 | 0 | — | `H0978–H0981` そうだよねジャ | `C0987` うちはガレージ配置ジャー | Text on both sides |
| [00:56:28.08–00:56:31.60](#t0056) | 5 → 5 | 1 | 0.0% | `H1052` あそう | `C1052–C1053` お前あえちょっと | Text on both sides |
| [00:59:44.16–00:59:50.80](#t0059) | 5 → 5 | 3 | 36.1% | `H1120–H1121` なんでこれ | `C1117–C1120` 何でやるよこれで転送 | Text on both sides |
| [01:02:28.76–01:02:30.92](#t0102) | 5 → 5 | 0 | — | `H1167` そこに | `C1163` ファストグリーン | Text on both sides |
| [01:06:06.32–01:06:13.76](#t0106) | 7 → 7 | 1 | 0.0% | — | `C1202–C1203` うんラウドああ | — |
| [01:06:23.20–01:06:27.60](#t0106) | 5 → 5 | 0 | — | — | `C1207` 回って1回 | — |
| [01:09:43.22–01:09:48.02](#t0109) | 7 → 7 | 0 | — | `H1296` あ | `C1261` えっあっいいです | — |
| [01:10:08.60–01:10:14.04](#t0110) | 6 → 6 | 0 | — | — | `C1266` る向こう寄り | — |
| [01:10:08.60–01:10:14.04](#t0110) | 5 → 5 | 0 | — | `H1307` が | `C1266` だと思ってた | — |
| [01:12:05.02–01:12:12.70](#t0112) | 5 → 5 | 0 | — | — | `C1298` あたりかな | — |
| [01:15:33.70–01:15:37.86](#t0115) | 5 → 5 | 0 | — | — | `C1377` うまかった | — |
| [01:16:09.66–01:16:18.64](#t0116) | 6 → 6 | 0 | — | — | `C1386–C1387` 何かうんまあ | — |
| [01:16:25.36–01:16:31.04](#t0116) | 6 → 6 | 2 | 0.0% | — | `C1390–C1391` 銃をうんはあ | — |
| [01:17:28.28–01:17:29.00](#t0117) | 6 → 6 | 1 | 0.0% | — | `C1411` 聞いてる途中 | — |
| [01:17:49.40–01:17:52.44](#t0117) | 7 → 7 | 1 | 0.0% | `H1453` ちょっとプリン | `C1423–C1424` そういうことですあじゃあプリ | Text on both sides |
| [01:18:00.76–01:18:03.64](#t0118) | 6 → 6 | 0 | — | — | `C1428–C1429` 青木さんあの | — |
| [01:18:12.44–01:18:12.84](#t0118) | 5 → 5 | 1 | 0.0% | — | `C1435` ヘリみたい | — |
| [01:18:17.72–01:18:23.08](#t0118) | 22 → 7 | 1 | 0.0% | — | `C1440–C1441` うちちょうだいちょうだいちょうだいちょうだい | Consecutive repetition |
| [01:18:36.12–01:18:38.44](#t0118) | 8 → 8 | 0 | — | `H1472` okok | `C1451–C1452` 救急隊オッケーあオッケー | Text on both sides |
| [01:19:52.74–01:19:57.78](#t0119) | 5 → 5 | 0 | — | — | `C1475` かけてくれ | — |
| [01:20:30.26–01:20:34.90](#t0120) | 5 → 5 | 0 | — | `H1516` クて | `C1483` タックっていう | — |
| [01:21:51.54–01:21:59.54](#t0121) | 6 → 6 | 0 | — | `H1543–H1544` できない私 | `C1502–C1503` 持ってきてないあっうち | Text on both sides |
| [01:24:05.62–01:24:12.66](#t0124) | 5 → 5 | 0 | — | — | `C1527–C1528` ええっとね | — |
| [01:30:56.10–01:30:58.82](#t0130) | 8 → 8 | 3 | 7.1% | `H1717` えっと | `C1644–C1646` 一番一番下最低限一番下 | Text on both sides |
| [01:31:22.58–01:31:23.22](#t0131) | 5 → 5 | 1 | 0.0% | — | `C1659` チャンネル | — |
| [01:33:02.06–01:33:07.74](#t0133) | 6 → 6 | 0 | — | — | `C1682` ですよねヘリ | — |
| [01:33:30.80–01:33:37.76](#t0133) | 5 → 5 | 0 | — | — | `C1688` はいレッド | — |
| [01:33:40.68–01:33:44.84](#t0133) | 5 → 5 | 0 | — | — | `C1690` 屋上入って | — |
| [01:34:15.62–01:34:18.50](#t0134) | 5 → 5 | 0 | — | — | `C1699` かなえさん | — |
| [01:34:42.66–01:34:44.98](#t0134) | 7 → 7 | 1 | 0.0% | — | `C1706–C1707` あっメイズパル | — |
| [01:34:44.42–01:34:46.82](#t0134) | 5 → 5 | 1 | 0.0% | — | `C1707–C1708` のいきます | — |
| [01:35:02.26–01:35:05.14](#t0135) | 5 → 5 | 0 | — | `H1784` okok | `C1718–C1719` オッケーオッケーあ | Text on both sides |
| [01:38:09.82–01:38:16.86](#t0138) | 7 → 7 | 0 | — | — | `C1775` あるそうですね | — |
| [01:39:02.78–01:39:10.86](#t0139) | 12 → 8 | 1 | 0.0% | `H1850–H1851` よヘイ打ったりした | `C1786–C1788` ろうそうそうそう現地組のチームで行ったら下 | Consecutive repetition · Text on both sides |
| [01:39:45.44–01:39:56.32](#t0139) | 6 → 6 | 0 | — | `H1861–H1862` 行き来するから | `C1804–C1805` 金庫に入れないからガレージ | Text on both sides |
| [01:39:56.96–01:40:09.56](#t0139) | 8 → 8 | 1 | 0.0% | `H1865–H1866` 詰めようってなってた金井さん金井 | `C1806–C1808` 行ってグレー投げたりするんですよかなえさんかなえ | Text on both sides |
| [01:40:37.58–01:40:47.34](#t0140) | 7 → 7 | 1 | 100.0% | `H1880` 花がまあ | `C1820–C1822` あうんラーカーあのあっ | Text on both sides |
| [01:46:38.12–01:46:39.32](#t0146) | 5 → 5 | 0 | — | `H1990` セリー | `C1924` 確かにみんなセリ | Text on both sides |
| [01:47:27.84–01:47:28.96](#t0147) | 10 → 6 | 2 | 0.0% | — | `C1944–C1945` 歩兵の人そうそうそう | Consecutive repetition |
| [01:48:07.38–01:48:12.58](#t0148) | 10 → 10 | 0 | — | `H2027` okok | `C1955` っオッケーオッケーじゃあうち | Text on both sides |
| [01:49:04.62–01:49:08.38](#t0149) | 5 → 5 | 0 | — | — | `C1972` もしイチゴ | — |
| [01:50:01.40–01:50:07.08](#t0150) | 8 → 8 | 0 | — | `H2062` 生きてはいる | `C1985` しゃべってたんじゃないですか | Text on both sides |
| [01:54:26.18–01:54:30.34](#t0154) | 17 → 17 | 0 | — | `H2124` 裏方です | `C2040` タイヤ裏でよかったですって言われてる力出る | Text on both sides |
| [01:56:21.36–01:56:24.15](#t0156) | 10 → 10 | 1 | 100.0% | `H2149–H2150` りがとう豆むめも | `C2062–C2064` いや嘘タイヤこれマミンムメンも自分で | Text on both sides |
| [01:56:38.72–01:56:41.92](#t0156) | 9 → 9 | 0 | — | `H2155` ーニー車okok | `C2070` あ最後に車あっオッケーはいオッケー | Text on both sides |
| [01:57:30.54–01:57:35.50](#t0157) | 6 → 6 | 3 | 36.4% | `H2171` ピピ | `C2085–C2089` っあっんピピーピ | — |
| [01:59:47.02–01:59:49.98](#t0159) | 7 → 7 | 0 | — | — | `C2131` でおかえり真上 | — |
| [01:59:47.02–01:59:54.62](#t0159) | 6 → 6 | 0 | — | `H2222` 上 | `C2131–C2132` ヘリブレーキを | — |
| [02:00:30.40–02:00:34.40](#t0200) | 5 → 5 | 0 | — | `H2239` 覗くと | `C2146–C2147` のぞくとパトカー | Text on both sides |
| [02:00:52.64–02:00:53.68](#t0200) | 5 → 5 | 0 | — | `H2245` い | `C2155` 10台もった | — |
| [02:01:10.56–02:01:13.04](#t0201) | 5 → 5 | 1 | 0.0% | `H2256` なあれ | `C2169–C2170` ねファイトになる | Text on both sides |
| [02:01:14.72–02:01:17.76](#t0201) | 8 → 8 | 1 | 0.0% | `H2258` 怖えこれ | `C2172–C2173` 声これ手ぶり出ちゃったわ | Text on both sides |
| [02:01:22.56–02:01:27.12](#t0201) | 5 → 5 | 3 | 15.4% | `H2262–H2263` 1個投げちゃったオッケーオッケー | `C2177–C2179` ファッサンやばかった打ち込みするからセリス | Text on both sides |
| [02:02:15.24–02:02:22.84](#t0202) | 18 → 8 | 2 | 0.0% | `H2286` 上来るよジャーニー | `C2202–C2204` あれスモークで見えない奥くるくるくるくるくるくるよグレ | Consecutive repetition · Text on both sides |
| [02:02:21.16–02:02:53.06](#t0202) | 10 → 10 | 3 | 13.9% | `H2286` ニーズ下側めっちゃ溜まってるよ | `C2204–C2208` ーニーグレくるよジャーニーグレ強っ警察めっちゃいる | Unstable alignment · Text on both sides |
| [02:07:20.44–02:07:29.24](#t0207) | 14 → 14 | 4 | 0.0% | `H2357–H2358` お邪魔しますけど | `C2264–C2267` これ水バンクうん屋上の屋上どうだったんだろう | Text on both sides |
| [02:08:32.50–02:08:34.26](#t0208) | 5 → 5 | 0 | — | — | `C2288` いやでも接 | — |
| [02:09:14.18–02:09:25.46](#t0209) | 25 → 15 | 5 | 5.3% | `H2400` お前それ | `C2305–C2309` 喉からグレ飛んでくるみたいなだるすぎるだるすぎるだるすぎる | Consecutive repetition · Text on both sides |
| [02:09:51.00–02:10:03.88](#t0209) | 27 → 27 | 1 | 0.0% | `H2406` 一生懸命やってんの | `C2316–C2317` うるさい中で志野さんを一生懸命呼んで胸元に呼んだ瞬間に暴れろって言ったら | Unstable alignment · Text on both sides |
| [02:12:29.02–02:12:35.18](#t0212) | 7 → 7 | 0 | — | — | `C2363` はい守る前提で | Unstable alignment |
| [02:14:43.48–02:14:48.19](#t0214) | 7 → 7 | 0 | — | `H2500–H2501` んね | `C2392` う大量に歩いてきて | — |
| [02:18:05.50–02:18:09.90](#t0218) | 5 → 5 | 1 | 100.0% | `H2568` あむずいマジで | `C2452–C2454` むずすぎるありがとうマジ | Text on both sides |
| [02:19:55.12–02:19:57.52](#t0219) | 6 → 6 | 0 | — | — | `C2482` 良くなったと | — |
| [02:21:38.56–02:21:40.24](#t0221) | 7 → 7 | 1 | 0.0% | — | `C2512–C2513` ねあ入ってます | — |
| [02:21:50.56–02:21:54.00](#t0221) | 6 → 6 | 0 | — | — | `C2517` メイブメイブ | — |
| [02:25:05.74–02:25:14.96](#t0225) | 10 → 10 | 0 | — | `H2705–H2707` 行ったら東ずっと左右までそう | `C2583–C2584` いたらそうエニーずっと西と東逆マジでごめんなさい | Unstable alignment · Text on both sides |
| [02:30:45.26–02:30:49.42](#t0230) | 6 → 6 | 1 | 0.0% | `H2811` ぁ | `C2691–C2692` 平面にようこの | — |
| [02:31:45.52–02:31:49.12](#t0231) | 12 → 12 | 1 | 0.0% | `H2835` 様です | `C2719–C2720` さまですなかなかお疲れさまです | Text on both sides |
| [02:33:24.36–02:33:28.52](#t0233) | 16 → 16 | 2 | 27.6% | `H2871` 厄介だった | `C2758–C2760` おはようございますおはようございますグレを | Text on both sides |
| [02:34:45.96–02:34:48.12](#t0234) | 7 → 7 | 3 | 8.9% | — | `C2788–C2790` ああええあそこ | — |
| [02:36:08.44–02:36:09.24](#t0236) | 5 → 5 | 1 | 0.0% | `H2929` ま | `C2824` あれ屋上から | — |
| [02:39:06.04–02:39:11.24](#t0239) | 6 → 6 | 0 | — | `H2988` ん | `C2873` ああどこ行く何 | — |
| [02:40:27.02–02:40:28.78](#t0240) | 5 → 5 | 0 | — | — | `C2901` なんかこれ | — |
| [02:40:31.58–02:40:31.98](#t0240) | 6 → 6 | 1 | 17.5% | — | `C2903` お願いします | — |
| [02:40:43.50–02:40:49.74](#t0240) | 23 → 23 | 5 | 0.0% | `H3027` そっか | `C2911–C2915` 武器はあるのか緑かおまじ好き放題好き放題お願いします | Text on both sides |
| [02:40:54.70–02:41:13.88](#t0240) | 40 → 40 | 5 | 0.0% | `H3028–H3029` あっこで東塔に行っ | `C2917–C2923` ここでごめんねごめんみんな忙しいじゃあラムがあったらあっちに展開があったら聞いて何何東島さ東島にい | Text on both sides |
| [02:41:46.81–02:41:52.10](#t0241) | 10 → 10 | 2 | 9.0% | `H3043–H3044` ビスケかビ | `C2930–C2932` リスケだリスケリスケみたいなリ | Text on both sides |
| [02:42:34.82–02:42:37.62](#t0242) | 7 → 7 | 0 | — | `H3062` ね | `C2962–C2963` ごめんあいやあの | — |
| [02:42:50.74–02:42:52.50](#t0242) | 5 → 5 | 0 | — | `H3069` パス | `C2971` じゃあパッシュ | — |
| [02:45:07.64–02:45:16.76](#t0245) | 5 → 5 | 0 | — | `H3119` 教え | `C3013–C3014` そうだよねうん | — |
| [02:46:00.88–02:46:02.48](#t0246) | 7 → 7 | 0 | — | — | `C3033` そうでもなんか | — |
| [02:47:47.40–02:47:50.20](#t0247) | 7 → 7 | 0 | — | `H3168` てかまぁ本当 | `C3073` みんなっていうかまあほんと | Text on both sides |
| [02:52:23.04–02:52:23.84](#t0252) | 5 → 5 | 0 | — | — | `C3151` パシやって | — |
| [02:52:47.52–02:52:49.20](#t0252) | 6 → 6 | 1 | 0.0% | — | `C3160–C3161` えっと確かに | — |
| [02:52:49.46–02:52:52.50](#t0252) | 6 → 6 | 0 | — | `H3261` けど | `C3162` ら行けるみたいな | — |
| [02:53:21.68–02:53:23.44](#t0253) | 6 → 6 | 2 | 7.9% | — | `C3175–C3176` パシーパシー | — |
| [02:53:23.60–02:53:28.40](#t0253) | 6 → 6 | 1 | 54.2% | `H3274` 車詰 | `C3177–C3179` みんな車詰め屋上 | — |
| [02:54:43.50–02:54:44.46](#t0254) | 6 → 6 | 1 | 91.7% | — | `C3210` 確かに時間が | — |
| [02:55:23.70–02:55:28.96](#t0255) | 8 → 8 | 2 | 11.9% | `H3314` だって歌詞 | `C3234–C3236` ああねでもマジ好きやなマジ | Text on both sides |
| [02:56:25.46–02:56:29.22](#t0256) | 6 → 6 | 0 | — | `H3335` 的な | `C3252` 準備していきます | — |
| [02:57:52.58–02:57:53.86](#t0257) | 5 → 5 | 0 | — | — | `C3288` ダイヤとか | — |
| [02:58:53.92–02:58:55.52](#t0258) | 7 → 7 | 1 | 10.0% | — | `C3310` いやいやごめん | — |
| [03:00:01.54–03:00:08.34](#t0300) | 5 → 5 | 0 | — | `H3413` うん | `C3333` まあちょっとね | — |
| [03:06:38.52–03:06:43.48](#t0306) | 16 → 16 | 1 | 0.0% | `H3556` あの聞いてみる | `C3489–C3490` 大丈夫だと思うけどなペッパーさんいやでもないや | Text on both sides |
| [03:06:54.54–03:06:57.90](#t0306) | 6 → 6 | 0 | — | — | `C3496` かなえさんも | — |
| [03:10:08.99–03:10:11.24](#t0310) | 10 → 10 | 0 | — | `H3620` 以上です | `C3539` フィードバックとかに関しては | Text on both sides |
| [03:10:51.52–03:10:59.20](#t0310) | 6 → 6 | 0 | — | `H3634–H3635` だえ | `C3548–C3549` どうだったのえっ | — |
| [03:13:36.32–03:13:41.36](#t0313) | 5 → 5 | 0 | — | `H3688` はありそう | `C3588–C3589` あるよねペッパーさん | Text on both sides |
| [03:14:24.36–03:14:26.84](#t0314) | 7 → 7 | 0 | — | — | `C3606` ペッパーさんに | — |
| [03:18:01.28–03:18:07.22](#t0318) | 5 → 5 | 0 | — | — | `C3675` あざっす3 | — |
| [03:19:48.50–03:19:50.90](#t0319) | 6 → 6 | 1 | 83.3% | — | `C3725–C3726` セリだけセリ | — |
| [03:21:26.96–03:21:32.48](#t0321) | 8 → 8 | 0 | — | `H3863–H3864` てたちょ | `C3769–C3770` るよブリスターうんじゃあ | Text on both sides |
| [03:21:42.88–03:21:48.88](#t0321) | 16 → 16 | 1 | 11.5% | `H3870–H3872` ははいあ | `C3773–C3774` ーはもう入りきれてるでしょはい大型買った | Text on both sides |
| [03:22:21.92–03:22:24.72](#t0322) | 5 → 5 | 0 | — | — | `C3786` 持っといて | — |
| [03:24:51.80–03:24:58.60](#t0324) | 24 → 24 | 4 | 25.7% | `H3938` もう1回 | `C3851–C3855` ですか手持ちにあるありがとうまとめてもいいってことですか | Text on both sides |
| [03:25:14.12–03:25:19.16](#t0325) | 5 → 5 | 0 | — | — | `C3862` 本当ですね | — |
| [03:25:30.36–03:25:34.84](#t0325) | 6 → 6 | 0 | — | — | `C3865` やっちゃった | — |
| [03:28:20.62–03:28:25.58](#t0328) | 18 → 18 | 0 | — | `H4007` と思う | `C3924` けど俺昔のハングレ犯罪で隠し持ってたダイヤ | Text on both sides |
| [03:33:28.20–03:33:36.68](#t0333) | 7 → 7 | 2 | 14.6% | `H4076` え | `C3994–C3996` 待ってへえだきた | — |
| [03:35:54.50–03:36:04.10](#t0335) | 11 → 11 | 3 | 12.9% | `H4132` ってか | `C4045–C4047` てかうちらな経験値的な意味で | Text on both sides |
| [03:38:22.30–03:38:27.58](#t0338) | 7 → 7 | 0 | — | — | `C4091` うんいいと思う | — |
| [03:46:56.74–03:46:59.30](#t0346) | 6 → 6 | 0 | — | `H4343` okok | `C4217` ああオッケーオッケー | Text on both sides |
| [03:47:29.22–03:47:30.34](#t0347) | 6 → 6 | 1 | 0.0% | — | `C4228` 乗りやすい車 | — |
| [03:51:49.24–03:51:51.72](#t0351) | 5 → 5 | 2 | 3.6% | — | `C4303–C4304` ああやばい | — |
| [03:52:30.92–03:52:33.08](#t0352) | 6 → 6 | 1 | 11.6% | — | `C4321` これいけるか | — |
| [03:53:20.76–03:53:28.44](#t0353) | 7 → 7 | 0 | — | — | `C4332` 直前に集まって | — |
| [03:55:45.32–03:55:47.24](#t0355) | 10 → 10 | 2 | 0.0% | — | `C4369–C4370` ありがとうありがとう | Unstable alignment |
| [04:01:27.72–04:01:30.36](#t0401) | 6 → 6 | 0 | — | — | `C4456` かなえさんが | — |
| [04:04:42.24–04:04:46.24](#t0404) | 5 → 5 | 0 | — | — | `C4486` っオッケー | — |
| [04:05:44.08–04:05:49.92](#t0405) | 5 → 5 | 0 | — | — | `C4500` コロンさん | — |
| [04:05:57.44–04:06:01.12](#t0405) | 6 → 6 | 0 | — | `H4668` 一人路線で多分 | `C4504` たぶん今来てる予選でたぶん | Text on both sides |
| [04:08:15.44–04:08:16.64](#t0408) | 5 → 5 | 1 | 23.3% | — | `C4547` 確かに緑ね | — |
| [04:10:51.86–04:10:56.02](#t0410) | 5 → 5 | 0 | — | — | `C4591` サウさんで | — |
| [04:11:25.26–04:11:28.62](#t0411) | 6 → 6 | 3 | 22.8% | `H4786` 戦う感じ | `C4600–C4602` うんうん強く2段なの | Text on both sides |
| [04:12:20.62–04:12:21.82](#t0412) | 6 → 6 | 0 | — | — | `C4618` こいつガッツ | — |
| [04:13:51.96–04:13:55.64](#t0413) | 10 → 10 | 0 | — | `H4847–H4848` と思うああ | `C4643` 多分ドアがずれてるああオッケー | Text on both sides |
| [04:16:56.76–04:16:57.32](#t0416) | 6 → 6 | 0 | — | — | `C4689` ここだったら | — |
| [04:16:58.84–04:17:00.28](#t0416) | 7 → 7 | 2 | 51.9% | `H4909` かな | `C4690–C4691` ペッパーさんあのさ | — |
| [04:18:16.66–04:18:21.22](#t0418) | 6 → 6 | 0 | — | `H4934` 時 | `C4712` ときああ確かに | — |
| [04:18:51.00–04:18:59.64](#t0418) | 5 → 5 | 0 | — | `H4945` え | `C4719–C4720` ああスモーク | — |
| [04:20:17.98–04:20:23.10](#t0420) | 6 → 6 | 1 | 0.0% | — | `C4738–C4739` 一応見よっか | — |
| [04:24:18.64–04:24:22.16](#t0424) | 14 → 14 | 1 | 0.0% | `H5069` gta | `C4811–C4812` ちょっと待ってくださいチュニティエ | Text on both sides |
| [04:24:57.68–04:25:02.80](#t0424) | 23 → 23 | 2 | 0.0% | `H5074` んだよね | `C4820–C4822` の分かりますかクラウン変わんないよなクラウン変わんない | Text on both sides |
| [04:25:44.54–04:25:48.02](#t0425) | 5 → 5 | 2 | 12.5% | — | `C4840–C4841` オン私です | — |
| [04:27:33.72–04:27:37.88](#t0427) | 7 → 7 | 1 | 100.0% | — | `C4892–C4893` なあとラムチも | — |
| [04:28:49.88–04:28:51.16](#t0428) | 6 → 6 | 0 | — | `H5161` はい | `C4920` そうそうどんどん | — |
| [04:31:01.66–04:31:02.14](#t0431) | 5 → 5 | 1 | 0.0% | — | `C4968` なるほどね | — |
| [04:31:22.00–04:31:27.84](#t0431) | 5 → 5 | 1 | 0.0% | — | `C4980–C4981` ええだから | — |
| [04:32:21.78–04:32:24.50](#t0432) | 6 → 6 | 2 | 0.0% | — | `C4996–C4997` うんいけそう | — |
| [04:41:41.68–04:41:44.16](#t0441) | 7 → 7 | 0 | — | — | `C5108` ねいませんうち | — |
| [04:41:57.28–04:42:01.68](#t0441) | 6 → 6 | 4 | 56.5% | `H5401–H5402` ミック始めたタイミングおそらく | `C5117–C5120` ありがとうございますああオッケーありがとう | Unstable alignment · Text on both sides |
| [04:46:38.04–04:46:38.99](#t0446) | 7 → 7 | 1 | 13.7% | — | `C5180` 何時からですか | — |
| [04:52:40.10–04:52:51.16](#t0452) | 5 → 5 | 1 | 100.0% | `H5594` てね | `C5285–C5287` てねうんホント | Unstable alignment |
| [04:57:35.04–04:57:40.00](#t0457) | 5 → 5 | 0 | — | — | `C5345` っとねああ | — |
| [04:57:57.30–04:58:02.82](#t0457) | 7 → 7 | 1 | 25.0% | `H5688–H5689` え何 | `C5359–C5361` ってはいえっとヘリ | — |
| [04:58:28.48–04:58:33.04](#t0458) | 7 → 7 | 0 | — | `H5699–H5700` 大事なのね | `C5368` いや大事だなはいokです | Text on both sides |
| [05:00:16.86–05:00:22.86](#t0500) | 8 → 8 | 2 | 17.0% | `H5733–H5734` ok神 | `C5395–C5398` す了解ですオッケーえ紙 | Text on both sides |
| [05:01:02.40–05:01:07.04](#t0501) | 5 → 5 | 0 | — | — | `C5406` クラウンが | — |
| [05:08:41.98–05:08:47.34](#t0508) | 5 → 5 | 0 | — | — | `C5489–C5490` ーマンダー | — |
| [05:12:45.28–05:12:46.80](#t0512) | 7 → 7 | 0 | — | — | `C5545` そんなもんしか | — |
| [05:16:12.66–05:16:20.50](#t0516) | 5 → 5 | 0 | — | — | `C5598–C5599` ね多分これ | — |
| [05:16:51.82–05:16:56.14](#t0516) | 5 → 5 | 0 | — | — | `C5603` 裏目ちゃん | — |
| [05:21:49.42–05:21:57.26](#t0521) | 5 → 5 | 0 | — | `H6085` 行っ | `C5665–C5666` ん生きてる生き | — |
| [05:23:49.76–05:23:55.36](#t0523) | 5 → 5 | 0 | — | `H6131` ウム | `C5688` 一旦離脱24上 | — |
| [05:25:42.12–05:25:45.00](#t0525) | 5 → 5 | 2 | 24.5% | — | `C5730–C5731` 了解高めね | — |
| [05:26:34.94–05:26:42.14](#t0526) | 5 → 5 | 0 | — | — | `C5757` 正面無理だ | — |
| [05:26:58.70–05:27:03.74](#t0526) | 6 → 6 | 0 | — | `H6208` 行く | `C5762` まだね24上いる | — |
| [05:27:27.54–05:27:34.26](#t0527) | 6 → 6 | 0 | — | `H6223` 影君 | `C5768–C5769` カゲツ君死んだ右 | — |
| [05:28:53.22–05:28:53.70](#t0528) | 5 → 5 | 1 | 0.0% | — | `C5795` 出てほしい | — |
| [05:28:57.94–05:28:59.62](#t0528) | 5 → 5 | 0 | — | — | `C5799` じゃあ多分 | — |
| [05:29:07.82–05:29:15.18](#t0529) | 14 → 14 | 1 | 23.1% | `H6262–H6263` 34が | `C5802–C5804` 坂34側の坂にいる34側の坂下何か | Text on both sides |
| [05:29:44.12–05:29:48.60](#t0529) | 37 → 37 | 1 | 9.2% | `H6274` オッケー | `C5810` 9ピックする89ピックする89ピック完了したからねみんな脱出脱出ここから脱出ねok | Text on both sides |
| [05:30:10.54–05:30:18.54](#t0530) | 21 → 21 | 0 | — | `H6285` 1人い | `C5816–C5817` これ警察全然いないんだけど2人死んでる1人死んで | Text on both sides |
| [05:34:37.50–05:34:38.30](#t0534) | 6 → 6 | 0 | — | — | `C5898` ッケーですオ | — |
| [05:34:51.23–05:34:55.63](#t0534) | 7 → 7 | 0 | — | — | `C5903–C5904` って言ってたあ | — |
| [05:35:10.68–05:35:13.64](#t0535) | 13 → 7 | 0 | — | `H6379` あれ | `C5908` えっとあれあできたできたできた | Consecutive repetition |
| [05:36:56.46–05:37:04.86](#t0536) | 25 → 25 | 1 | 0.0% | `H6416` 警察官 | `C5936–C5938` 何も見てないなんかまだ助けるスキンシップとかしてる人たち | Text on both sides |
| [05:37:00.54–05:37:12.50](#t0537) | 31 → 31 | 4 | 100.0% | `H6416–H6417` もする人たち | `C5938–C5942` 持ちでそうだよねみんな分かってんだよあれじゃあ一旦収束でみんな帰りましょう | Text on both sides |
| [05:37:15.86–05:37:22.26](#t0537) | 5 → 5 | 0 | — | `H6419` た | `C5943–C5944` であるその方 | — |
| [05:38:52.70–05:38:55.82](#t0538) | 6 → 6 | 1 | 0.0% | `H6452` 実は | `C5985–C5986` アジトに動きすぎ | — |
| [05:39:24.88–05:39:32.08](#t0539) | 11 → 11 | 2 | 17.3% | `H6466` お前様です | `C6004–C6006` すみません性格悪い警察だお前それ | Text on both sides |
| [05:39:54.06–05:39:56.30](#t0539) | 7 → 7 | 0 | — | `H6473` 見てた | `C6017` みたいにされるじゃん | Text on both sides |
| [05:40:08.30–05:40:09.18](#t0540) | 7 → 7 | 1 | 8.0% | — | `C6024` ログログ見るわ | — |
| [05:42:11.26–05:42:17.58](#t0542) | 16 → 16 | 0 | — | `H6517` 多分喋って | `C6072` 前にさあのピオンかなんかしゃべっていいのか | Text on both sides |
| [05:42:36.82–05:42:40.02](#t0542) | 6 → 6 | 0 | — | `H6525` で | `C6078–C6079` 聞いてたごめん | — |
| [05:44:30.88–05:44:36.80](#t0544) | 5 → 5 | 0 | — | `H6558` 絶対 | `C6106` これどうやって | — |
| [05:45:33.00–05:45:41.00](#t0545) | 12 → 12 | 0 | — | `H6570` よこれ | `C6112–C6113` これキャッキャ笑ってくれる多分 | Text on both sides |
| [05:47:43.72–05:47:44.52](#t0547) | 5 → 5 | 1 | 0.0% | — | `C6143` よかったし | — |
| [05:48:05.08–05:48:09.96](#t0548) | 7 → 7 | 0 | — | — | `C6149` 私はラムチそう | — |
| [05:48:58.34–05:49:04.04](#t0548) | 7 → 7 | 0 | — | `H6643` だ | `C6158` 追われてなかった | — |
| [05:52:17.56–05:52:21.72](#t0552) | 5 → 5 | 0 | — | `H6710` じゃないか | `C6234` にいっちゃうから早く | Text on both sides |
| [05:52:51.02–05:52:59.66](#t0552) | 5 → 5 | 0 | — | `H6719–H6720` いや本当にあ2人 | `C6241–C6242` ホントにあっ2人いたいな車 | Text on both sides |
| [05:54:45.66–05:54:47.58](#t0554) | 7 → 7 | 0 | — | — | `C6262` ウルハさんの車 | — |
| [05:54:48.14–05:54:56.86](#t0554) | 5 → 5 | 0 | — | — | `C6263–C6264` そっち側も | — |
| [05:55:10.96–05:55:14.40](#t0555) | 7 → 7 | 0 | — | — | `C6268` 教えてください | — |
| [05:57:48.62–05:57:55.18](#t0557) | 7 → 7 | 0 | — | `H6817` すま | `C6298–C6299` ようといううちも今 | — |
| [05:58:04.06–05:58:07.10](#t0558) | 5 → 5 | 1 | 0.0% | — | `C6302–C6303` エアドロあ | — |
| [05:58:12.78–05:58:15.42](#t0558) | 5 → 5 | 0 | — | — | `C6308` エアドロの | — |
| [05:58:15.88–05:58:19.96](#t0558) | 7 → 7 | 0 | — | `H6825` バカ | `C6309` ん手を挙げて真ん中 | — |
| [05:58:21.16–05:58:33.24](#t0558) | 10 → 10 | 0 | — | `H6827` ちゃった | `C6310–C6311` たんだえっこれからあっ待って | Text on both sides |
| [05:59:04.02–05:59:06.98](#t0559) | 6 → 6 | 0 | — | `H6839` れ | `C6321–C6322` るえなんでえっ | — |
| [05:59:34.56–05:59:41.20](#t0559) | 21 → 21 | 4 | 0.0% | `H6848` ことある | `C6338–C6342` か分かんないヘリピックだヘリピックああヘリかヘリか | Text on both sides |
| [06:00:21.00–06:00:31.46](#t0600) | 7 → 7 | 0 | — | `H6866` 東側行って | `C6355–C6356` 今どっかで見えす東側にい | Text on both sides |
| [06:00:47.06–06:00:49.54](#t0600) | 7 → 7 | 0 | — | `H6873` 01 | `C6360` 砂漠降りた4014 | — |
| [06:05:09.62–06:05:14.02](#t0605) | 7 → 7 | 0 | — | `H6973` 本当 | `C6433` 違うんですよほんと | — |
| [06:05:09.62–06:05:14.02](#t0605) | 5 → 5 | 0 | — | `H6973` 本当だよ | `C6433` ほんとに出たかった | Text on both sides |
| [06:06:16.76–06:06:17.72](#t0606) | 6 → 6 | 1 | 0.0% | — | `C6460` 修理できない | — |
| [06:08:22.28–06:08:25.40](#t0608) | 6 → 6 | 2 | 15.4% | `H7056–H7057` ことさえ頭 | `C6509–C6511` やばい頭悪めてきた静か | Text on both sides |
| [06:09:27.08–06:09:33.96](#t0609) | 15 → 15 | 0 | — | `H7079–H7080` あ素晴 | `C6531–C6532` んじゃんけん勝ったんだすばらしいすば | Text on both sides |
| [06:10:59.44–06:11:04.48](#t0610) | 8 → 8 | 3 | 55.9% | `H7106–H7107` 次いい視線のどこで3 | `C6556–C6559` まあ次インしてるのはい見つけた時に三 | Unstable alignment · Text on both sides |
| [06:11:52.12–06:11:56.36](#t0611) | 5 → 5 | 0 | — | — | `C6573–C6574` ます打たれ | — |
| [06:11:54.60–06:11:56.36](#t0611) | 5 → 5 | 0 | — | — | `C6574` かでもない | — |
| [06:15:20.14–06:15:23.18](#t0615) | 5 → 5 | 2 | 0.0% | `H7204–H7206` そうそうそうだよな | `C6658–C6660` すみませんすみませんあ優しい | Text on both sides |
| [06:15:39.50–06:15:40.62](#t0615) | 5 → 5 | 0 | — | `H7211` いた | `C6669` なんか痛そう痛 | — |
| [06:15:54.54–06:15:57.82](#t0615) | 5 → 5 | 1 | 0.0% | — | `C6678–C6679` ここねおぉ | — |
| [06:17:29.80–06:17:36.12](#t0617) | 6 → 6 | 0 | — | — | `C6715–C6716` 確かに確かに | — |
| [06:17:54.42–06:17:59.22](#t0617) | 5 → 5 | 0 | — | `H7264` 稲 | `C6721` 南からの報告 | — |
| [06:18:52.84–06:18:53.72](#t0618) | 5 → 5 | 1 | 0.0% | — | `C6740` あれ何なの | — |
| [06:22:01.76–06:22:03.84](#t0622) | 5 → 5 | 0 | — | `H7351` ス | `C6808` サーブニョン | — |
| [06:22:22.08–06:22:26.72](#t0622) | 6 → 6 | 0 | — | `H7356` で | `C6818–C6819` なんだけどその | — |
| [06:22:34.16–06:22:37.28](#t0622) | 5 → 5 | 0 | — | — | `C6824` ええじゃあ | — |
| [06:22:54.75–06:23:01.47](#t0622) | 50 → 16 | 9 | 0.0% | — | `C6837–C6845` カレーさん何でもないです何でもないです何でもないですそれ違うそれ違うそれ違うそれ違うそれ違うそれ違う | Consecutive repetition · Unstable alignment |
| [06:25:54.22–06:26:03.50](#t0625) | 10 → 10 | 1 | 0.0% | `H7443` ああなん | `C6921–C6922` 配信外会議ガチすぎるだろあ何 | Text on both sides |
| [06:26:11.26–06:26:22.84](#t0626) | 9 → 9 | 1 | 12.5% | `H7444–H7446` さ止まってあ | `C6925–C6926` うん頭いていってらっしゃいあっ | Text on both sides |
| [06:26:37.88–06:26:45.48](#t0626) | 5 → 5 | 1 | 0.0% | — | `C6930–C6931` えっとあっ | — |
| [06:26:53.04–06:27:08.88](#t0626) | 37 → 37 | 1 | 15.7% | `H7457–H7458` やばそうですね | `C6934–C6935` うんやばっそう1回のボイスでね宣伝それ来たわひなのからだからかあいつ電話かけてきたのお前 | Text on both sides |
| [06:30:35.96–06:30:40.24](#t0630) | 5 → 5 | 1 | 2.8% | `H7520` った人 | `C7006–C7008` た人病院の部屋え | Text on both sides |
| [06:31:42.90–06:31:46.62](#t0631) | 5 → 5 | 0 | — | — | `C7036` 入れて俺は | — |
| [06:31:54.38–06:32:03.10](#t0631) | 32 → 32 | 5 | 100.0% | `H7549–H7550` います | `C7042–C7047` います誰だろうね誰だろうねちょっと待ってうんうんいや行かないのあそこに | Text on both sides |
| [06:32:04.70–06:32:10.30](#t0632) | 5 → 5 | 0 | — | — | `C7049–C7050` かかってあ | — |
| [06:32:10.30–06:32:12.06](#t0632) | 7 → 7 | 0 | — | `H7553` 人い | `C7051` すごい探してくれて | — |
| [06:32:29.32–06:32:32.28](#t0632) | 7 → 7 | 1 | 3.4% | — | `C7066–C7067` あお疲れじいや | — |
| [06:34:04.72–06:34:05.68](#t0634) | 5 → 5 | 1 | 0.0% | — | `C7103` はい行った | — |
| [06:34:39.02–06:34:41.18](#t0634) | 15 → 15 | 1 | 0.0% | — | `C7110` 俺のこの5億円誰かにさせたいな | Unstable alignment |
| [06:34:54.87–06:34:58.22](#t0634) | 9 → 5 | 1 | 0.0% | `H7605` 今か | `C7120–C7121` あ来た来た来たよかった | Consecutive repetition |
| [06:36:40.16–06:36:46.00](#t0636) | 7 → 7 | 0 | — | `H7647` あもう | `C7154` オレンジ色をちょっと | Text on both sides |
| [06:37:18.50–06:37:22.90](#t0637) | 7 → 7 | 0 | — | — | `C7168` いいですかあれ | — |
| [06:39:15.70–06:39:18.50](#t0639) | 15 → 15 | 2 | 9.9% | `H7687` そうすいません | `C7208–C7209` 本当にこんな人数でやる予定じゃなかったよそう | Text on both sides |
| [06:39:31.34–06:39:35.89](#t0639) | 11 → 7 | 2 | 0.0% | — | `C7216–C7217` あそうそうそうあらあら | Consecutive repetition |
| [06:40:35.44–06:40:36.08](#t0640) | 6 → 6 | 1 | 0.0% | — | `C7236` はいあります | — |
| [06:41:07.30–06:41:16.74](#t0641) | 23 → 23 | 3 | 0.0% | `H7714–H7715` にでは | `C7249–C7252` はいみんな気持ち的にどっちか分かりましたせーのじゃあ | Text on both sides |
| [06:42:05.42–06:42:08.52](#t0642) | 6 → 6 | 0 | — | `H7736–H7737` パシーあ | `C7269` っパシあっありがとう | Text on both sides |
| [06:43:47.24–06:43:50.84](#t0643) | 5 → 5 | 0 | — | — | `C7294` はいダーク | — |
| [06:45:39.34–06:45:40.46](#t0645) | 6 → 6 | 1 | 0.0% | — | `C7330` 1228日付 | — |
| [06:46:25.69–06:46:28.41](#t0646) | 5 → 5 | 0 | — | — | `C7350` えっと最後 | — |
| [06:47:39.68–06:47:40.64](#t0647) | 5 → 5 | 1 | 0.0% | — | `C7377` あでも結構 | — |
| [06:48:52.78–06:48:55.26](#t0648) | 5 → 5 | 1 | 0.0% | — | `C7401–C7402` うんいいわ | — |
| [06:48:58.62–06:48:59.34](#t0648) | 5 → 5 | 1 | 0.0% | — | `C7405` ひびつくよ | — |
| [06:52:32.68–06:52:33.80](#t0652) | 7 → 7 | 1 | 68.7% | `H7959` 要は | `C7486` もっとビビりすぎて | — |
| [06:52:38.60–06:52:42.92](#t0652) | 7 → 7 | 1 | 0.0% | — | `C7489–C7490` ああなるほどえ | — |
| [06:55:34.96–06:55:39.44](#t0655) | 5 → 5 | 0 | — | `H8028` ヘ | `C7551` 5あっきのゲ | — |
| [06:56:38.08–06:56:40.16](#t0656) | 12 → 12 | 1 | 66.1% | `H8056` 嬉しい | `C7574–C7575` ーうれしいありがとうございます | Text on both sides |
| [06:57:39.78–06:57:40.58](#t0657) | 7 → 7 | 0 | — | — | `C7599` フィードバック | — |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-c-c" name="g-c-c"></a>

### C · Short passages or disagreements · Shorter in Cohere (225)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:05:20.91–00:05:24.99](#t0005) | 9 → 9 | 1 | 69.2% | `H0062–H0063` 大丈夫ですこんなとこで1 | `C0064` 残り一 | Text on both sides |
| [00:06:11.52–00:06:12.08](#t0006) | 6 → 6 | 1 | 3.6% | `H0083` ごめんなさい | — | — |
| [00:06:41.50–00:06:44.22](#t0006) | 5 → 5 | 0 | — | `H0094` 払います払 | — | — |
| [00:07:33.04–00:07:33.92](#t0007) | 7 → 7 | 1 | 0.0% | `H0119` そうですもんね | — | — |
| [00:09:45.55–00:09:46.35](#t0009) | 5 → 5 | 1 | 0.0% | `H0163` ありがとう | — | — |
| [00:09:59.21–00:10:06.65](#t0009) | 9 → 9 | 0 | — | `H0168–H0169` これじゃなくて無料にしますねを | `C0160–C0161` うんうんおっ | Text on both sides |
| [00:12:04.82–00:12:05.94](#t0012) | 6 → 6 | 0 | — | `H0208` ロハちゃんお | — | — |
| [00:13:27.02–00:13:29.26](#t0013) | 6 → 6 | 0 | — | `H0240` 危ない危ない | — | — |
| [00:33:55.30–00:33:56.18](#t0033) | 5 → 5 | 0 | — | `H0567` って言って | — | — |
| [00:35:09.75–00:35:13.27](#t0035) | 7 → 7 | 0 | — | `H0602` なんだっけあれ | — | — |
| [00:35:22.55–00:35:30.31](#t0035) | 8 → 8 | 1 | 89.7% | `H0606–H0608` ン分かってねえじゃねえかお前あんまバカぐらいで確かに小麦と | `C0550–C0556` ムメルヘムメルヘムメルヘムメルヘムメルヘム | Text on both sides |
| [00:35:55.51–00:35:59.51](#t0035) | 5 → 5 | 0 | — | `H0618` どういうわ | — | — |
| [00:36:06.25–00:36:07.21](#t0036) | 5 → 5 | 0 | — | `H0621` あカンパニーよ | `C0579` その | — |
| [00:38:56.44–00:38:58.52](#t0038) | 6 → 6 | 0 | — | `H0684` 大体突然死ぬ | — | — |
| [00:38:59.64–00:39:11.77](#t0038) | 5 → 5 | 1 | 100.0% | `H0685–H0687` いそうか8であの蛇に殺されて | `C0652–C0654` 蜂の子じゃねえ蜂で | Text on both sides |
| [00:40:12.42–00:40:16.42](#t0040) | 7 → 7 | 0 | — | `H0710` あの姿になってんじゃないの | `C0682–C0683` 女だったそう | Text on both sides |
| [00:41:54.25–00:41:56.57](#t0041) | 5 → 5 | 0 | — | `H0742` 知らねえよ | — | — |
| [00:44:54.88–00:44:55.68](#t0044) | 6 → 6 | 1 | 0.0% | `H0809` 魔法系だよね | — | — |
| [00:45:09.81–00:45:15.09](#t0045) | 11 → 11 | 0 | — | `H0816–H0817` ボールだねお前それだからじゃ | `C0813` じゃあ | Text on both sides |
| [00:46:11.19–00:46:14.79](#t0046) | 5 → 5 | 0 | — | `H0843` 海外最新刊 | — | — |
| [00:47:04.43–00:47:07.39](#t0047) | 5 → 5 | 0 | — | `H0861` は多分そう | — | — |
| [00:49:12.94–00:49:17.02](#t0049) | 5 → 5 | 0 | — | `H0907` なんかこの | — | — |
| [00:54:14.76–00:54:17.00](#t0054) | 5 → 5 | 0 | — | `H1010` オッケー一応マル | `C1012` 一応丸 | Text on both sides |
| [00:57:14.67–00:57:20.03](#t0057) | 5 → 5 | 0 | — | `H1069` で何さんだ | — | — |
| [00:57:44.80–00:57:49.60](#t0057) | 6 → 6 | 0 | — | `H1077` か上から2つ | — | — |
| [00:57:59.84–00:58:02.88](#t0057) | 5 → 5 | 1 | 100.0% | `H1083–H1085` が変わるあでグレン | `C1083` 角がグレ | Text on both sides |
| [00:58:31.60–00:58:34.88](#t0058) | 5 → 5 | 0 | — | `H1098` いいえあれ | — | — |
| [00:59:57.56–00:59:58.12](#t0059) | 6 → 6 | 1 | 100.0% | `H1124` って言ってた | — | — |
| [01:06:31.59–01:06:34.87](#t0106) | 7 → 7 | 0 | — | `H1225` ったよねなんか | — | — |
| [01:07:53.69–01:07:58.17](#t0107) | 5 → 5 | 0 | — | `H1257` しゃあのスカ | `C1234` ガ | — |
| [01:10:59.19–01:11:03.63](#t0110) | 8 → 8 | 1 | 0.0% | `H1324–H1325` なんか聞こえるああやっ | `C1281–C1282` であえ | Text on both sides |
| [01:12:39.86–01:12:40.82](#t0112) | 5 → 5 | 1 | 0.0% | `H1357` だしょうよ | — | — |
| [01:13:20.24–01:13:21.12](#t0113) | 7 → 7 | 1 | 9.1% | `H1375` 一人呼ぼうかよ | — | — |
| [01:13:37.76–01:13:41.12](#t0113) | 6 → 6 | 1 | 17.7% | `H1382–H1383` の傭兵混ぜたです | `C1333` んだ | Unstable alignment |
| [01:14:27.85–01:14:28.41](#t0114) | 7 → 7 | 1 | 0.0% | `H1398` わかんないだろ | — | — |
| [01:15:22.03–01:15:26.83](#t0115) | 6 → 6 | 0 | — | `H1415` そうなんかね | — | — |
| [01:16:59.09–01:17:02.05](#t0116) | 6 → 6 | 0 | — | `H1436` あそうなんか | — | — |
| [01:17:12.29–01:17:19.09](#t0117) | 5 → 5 | 0 | — | `H1440–H1441` なんかスーパーにいないか初か | `C1406` えねえ20日20日 | Text on both sides |
| [01:17:44.28–01:17:46.20](#t0117) | 7 → 7 | 0 | — | `H1450` ギミックの人も | — | — |
| [01:19:04.28–01:19:05.32](#t0119) | 5 → 5 | 2 | 27.1% | `H1484–H1485` 待ちしたうわー | `C1463` うわ | — |
| [01:21:01.33–01:21:02.69](#t0121) | 5 → 5 | 0 | — | `H1526` 日本語会社だよね | `C1491` 2分後 | Text on both sides |
| [01:21:42.28–01:21:44.36](#t0121) | 5 → 5 | 0 | — | `H1537` あトラック | — | — |
| [01:25:37.56–01:25:40.52](#t0125) | 6 → 6 | 1 | 47.5% | `H1610–H1611` た後でいい方いますか | `C1545` ちゃった | Text on both sides |
| [01:28:52.94–01:29:10.64](#t0128) | 22 → 22 | 8 | 80.0% | `H1667–H1675` あてか7232723人3鍵開けといてもらうことって可能をかあのヘリの受け渡しある傭兵の人トラック見といてほしいな消えるなこれ全員いなくなるとね私見と | `C1603–C1609` 行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行くよ行 | Text on both sides |
| [01:34:28.22–01:34:29.82](#t0134) | 7 → 7 | 0 | — | `H1775` こっち行ってる | — | — |
| [01:36:31.90–01:36:32.30](#t0136) | 6 → 6 | 1 | 0.0% | `H1810` じゃないもん | — | — |
| [01:40:12.54–01:40:15.58](#t0140) | 7 → 7 | 0 | — | `H1868` 適当でいいなんか | `C1810` あ | — |
| [01:41:45.10–01:41:49.02](#t0141) | 5 → 5 | 0 | — | `H1895` いやわかるなんかこっちはえ | `C1835–C1836` どこに戻れるえっ | Text on both sides |
| [01:42:16.95–01:42:18.07](#t0142) | 7 → 7 | 0 | — | `H1903` 結構ちょっとあの | `C1844` あ | — |
| [01:42:47.90–01:42:51.74](#t0142) | 5 → 5 | 0 | — | `H1916` テニス場とかにいる | `C1852–C1853` ねえっと | Text on both sides |
| [01:42:56.38–01:43:00.65](#t0142) | 12 → 12 | 0 | — | `H1918–H1919` バイまあなんかチャレンジしない | `C1854` ク2台 | Text on both sides |
| [01:43:07.85–01:43:12.81](#t0143) | 10 → 10 | 2 | 0.0% | `H1923–H1924` メイズ党側の下だけ重かったかもしれんはい | `C1857` 確かに行きましょうミ | Text on both sides |
| [01:43:29.49–01:43:30.45](#t0143) | 5 → 5 | 1 | 0.0% | `H1927` 影さんかな | — | — |
| [01:43:45.41–01:43:47.33](#t0143) | 5 → 5 | 0 | — | `H1932` あのなんか | — | — |
| [01:44:21.88–01:44:25.88](#t0144) | 8 → 8 | 0 | — | `H1946–H1947` っていう話あったけどちょっと | `C1874` はいはいはい | Text on both sides |
| [01:45:01.27–01:45:06.47](#t0145) | 5 → 5 | 0 | — | `H1960–H1961` これセリさんのうん | `C1890–C1891` オッケー | Text on both sides |
| [01:47:40.86–01:47:42.14](#t0147) | 6 → 6 | 1 | 60.9% | `H2015` 全員を思うよ | — | Unstable alignment |
| [01:52:48.84–01:52:51.24](#t0152) | 5 → 5 | 1 | 100.0% | `H2101–H2102` okなんか | — | — |
| [01:55:31.55–01:55:32.75](#t0155) | 7 → 7 | 0 | — | `H2139` のは入ってこない読み | `C2048` ことも | Text on both sides |
| [01:57:53.15–01:57:57.23](#t0157) | 6 → 6 | 2 | 35.0% | `H2179–H2180` 色なんつうに入ってて | `C2096` イグナス | Text on both sides |
| [01:58:27.16–01:58:33.72](#t0158) | 7 → 7 | 2 | 0.0% | `H2190–H2192` このここ行くねサ | `C2102` サ | — |
| [01:58:34.84–01:58:36.52](#t0158) | 5 → 5 | 0 | — | `H2193` 引かれるの気をつけて | `C2104` パトリック | Text on both sides |
| [02:00:38.33–02:00:47.93](#t0200) | 10 → 10 | 1 | 29.2% | `H2242–H2244` から教えてok狙いに来てるこれ | `C2151–C2153` のにokで | Text on both sides |
| [02:01:05.70–02:01:07.14](#t0201) | 6 → 6 | 1 | 0.0% | `H2254` 人ヘリ2体ね | — | — |
| [02:03:58.89–02:04:00.81](#t0203) | 5 → 5 | 0 | — | `H2302` わかんない | — | — |
| [02:06:19.40–02:06:27.00](#t0206) | 8 → 8 | 2 | 76.5% | `H2338–H2341` 正面出し出すナイストライミーだってあ | `C2247–C2249` しょうがないですあっ | Text on both sides |
| [02:07:37.36–02:07:40.16](#t0207) | 5 → 5 | 0 | — | `H2360` いや屋上のバケ | `C2270` 罰金 | — |
| [02:07:40.80–02:07:41.92](#t0207) | 5 → 5 | 1 | 35.7% | `H2361` 多分舞台はどうなって | `C2271–C2272` たぶん屋上 | Text on both sides |
| [02:08:40.84–02:08:41.56](#t0208) | 5 → 5 | 1 | 0.0% | `H2381` 行きますね | — | — |
| [02:09:03.24–02:09:05.44](#t0209) | 6 → 6 | 1 | 91.7% | `H2394–H2395` しれないレアサンス | `C2303` 皆さん | Text on both sides |
| [02:10:08.42–02:10:14.34](#t0210) | 9 → 9 | 0 | — | `H2409–H2410` 起こして大丈夫ですかねあ浮気 | `C2320–C2321` れあっ馬券 | Text on both sides |
| [02:16:21.37–02:16:22.33](#t0216) | 7 → 7 | 1 | 7.3% | `H2530` 4人乗りなんだ | — | — |
| [02:16:57.14–02:17:01.94](#t0216) | 8 → 8 | 0 | — | `H2543–H2544` だけでしたもんねりません | `C2434–C2435` とかそう | Text on both sides |
| [02:20:22.38–02:20:23.02](#t0220) | 5 → 5 | 1 | 0.0% | `H2608` ターボが出てる | `C2491` はい | — |
| [02:21:15.08–02:21:18.68](#t0221) | 9 → 9 | 3 | 17.4% | `H2627–H2629` 一応ないじゃあ大丈夫はいえ | `C2505–C2506` はいあっ | Text on both sides |
| [02:21:25.88–02:21:30.76](#t0221) | 18 → 18 | 0 | — | `H2635` 始めたまたま仕事で行ったドイツでニュルブルクリームした | `C2508` 入ってくださいはい | Text on both sides |
| [02:27:36.41–02:27:39.05](#t0227) | 6 → 6 | 0 | — | `H2755` まあそうだな | — | — |
| [02:27:39.77–02:27:40.89](#t0227) | 5 → 5 | 0 | — | `H2756` できるから | — | — |
| [02:27:48.87–02:27:58.47](#t0227) | 5 → 5 | 0 | — | `H2759–H2760` 10何人とかいる12 | `C2627–C2628` まあ10人 | Text on both sides |
| [02:30:03.35–02:30:08.63](#t0230) | 6 → 6 | 0 | — | `H2799` 傭兵呼ぶ係と | — | — |
| [02:31:10.24–02:31:13.28](#t0231) | 5 → 5 | 0 | — | `H2821` 決まんない | — | — |
| [02:32:54.80–02:32:55.36](#t0232) | 6 → 6 | 1 | 3.6% | `H2859` すごかったね | — | — |
| [02:33:44.94–02:33:50.50](#t0233) | 7 → 7 | 1 | 0.0% | `H2877–H2878` あの途中でうん | — | — |
| [02:34:20.95–02:34:24.95](#t0234) | 8 → 8 | 1 | 4.4% | `H2890–H2891` ね下がやばいみたいな話してなかった | `C2780–C2781` な車やったんだけど | Text on both sides |
| [02:38:54.99–02:38:57.07](#t0238) | 5 → 5 | 0 | — | `H2984` そうなのさ | — | — |
| [02:39:01.07–02:39:02.99](#t0239) | 5 → 5 | 0 | — | `H2987` なんか慣れ | — | — |
| [02:39:09.87–02:39:14.99](#t0239) | 5 → 5 | 0 | — | `H2989` さすぎるな | — | — |
| [02:39:14.99–02:39:18.74](#t0239) | 5 → 5 | 1 | 0.0% | `H2990–H2991` なんかうーんど | `C2874` 何か | — |
| [02:39:20.66–02:39:24.82](#t0239) | 6 → 6 | 0 | — | `H2992` 赤もめっちゃ | — | — |
| [02:39:47.19–02:39:49.99](#t0239) | 10 → 10 | 1 | 21.8% | `H3003` えっとメイズはそもそもあのさ | `C2882` んだけど | Text on both sides |
| [02:40:24.65–02:40:25.37](#t0240) | 6 → 6 | 1 | 43.1% | `H3018` 行かなきゃね | — | — |
| [02:42:16.36–02:42:20.52](#t0242) | 5 → 5 | 3 | 30.5% | `H3054–H3056` あ角膜かもう1回次こっちがやる時じゃ | `C2949–C2952` 違うまだ原因あ角間が角間が | Text on both sides |
| [02:43:17.54–02:43:18.42](#t0243) | 6 → 6 | 0 | — | `H3079` 頑張って先生 | — | — |
| [02:44:25.81–02:44:32.45](#t0244) | 6 → 6 | 0 | — | `H3104–H3105` いいそうなんかそう | `C3001–C3002` う何か | Text on both sides |
| [02:50:35.88–02:50:41.24](#t0250) | 9 → 9 | 0 | — | `H3219` に絞る量やる気時間余裕の話は | `C3111` 2周ボール | Text on both sides |
| [02:52:14.64–02:52:18.40](#t0252) | 6 → 6 | 0 | — | `H3251` まああのまあ | — | — |
| [02:54:30.72–02:54:36.40](#t0254) | 5 → 5 | 0 | — | `H3296–H3297` なるんだと | — | — |
| [02:54:37.60–02:54:40.40](#t0254) | 5 → 5 | 0 | — | `H3298` 何が時間かかって配信 | `C3205–C3206` その配置に | Text on both sides |
| [02:55:51.89–02:55:54.37](#t0255) | 7 → 7 | 0 | — | `H3323` そう結構かかる | — | — |
| [02:55:55.25–02:55:58.13](#t0255) | 6 → 6 | 0 | — | `H3324` じゃ一旦一旦 | — | — |
| [02:57:01.58–02:57:06.62](#t0257) | 7 → 7 | 0 | — | `H3349` 店かあれかなー | — | — |
| [02:57:27.72–02:57:31.08](#t0257) | 7 → 7 | 1 | 15.0% | `H3358–H3359` 行くのうんそう | — | — |
| [02:57:45.08–02:57:48.28](#t0257) | 6 → 6 | 0 | — | `H3370` いっあるとす | — | — |
| [03:01:20.48–03:01:25.11](#t0301) | 11 → 11 | 2 | 15.3% | `H3441–H3442` 24鍵の素材が結構だるいかもね | `C3355–C3356` 何何回も | Text on both sides |
| [03:05:29.77–03:05:34.09](#t0305) | 8 → 8 | 0 | — | `H3531` 責任をってわけじゃないけど | `C3465–C3466` うん確かに | Text on both sides |
| [03:08:22.69–03:08:26.53](#t0308) | 6 → 6 | 0 | — | `H3586` はいはいまあその | `C3515` まあ | — |
| [03:09:29.08–03:09:31.64](#t0309) | 5 → 5 | 0 | — | `H3609` こうなんか | — | — |
| [03:09:31.64–03:09:37.40](#t0309) | 5 → 5 | 0 | — | `H3610` なんかその | — | — |
| [03:09:49.48–03:09:52.68](#t0309) | 6 → 6 | 0 | — | `H3615` こうなんかえ | — | — |
| [03:10:31.97–03:10:34.77](#t0310) | 6 → 6 | 0 | — | `H3628` まあちょっと | — | — |
| [03:13:10.18–03:13:14.10](#t0313) | 5 → 5 | 0 | — | `H3681` 一緒にこう | — | — |
| [03:16:10.50–03:16:12.74](#t0316) | 5 → 5 | 1 | 0.0% | `H3743` 500毎回500前後って感じ | `C3641–C3642` お願いしますえっと | Text on both sides |
| [03:18:04.94–03:18:10.38](#t0318) | 14 → 14 | 0 | — | `H3781` さん来たら12か月違うでもエニーがいない | `C3676–C3678` あっそうエニ | Text on both sides |
| [03:18:58.86–03:19:03.50](#t0318) | 7 → 7 | 0 | — | `H3804` わかりましたそうかなえ | `C3707` そう花江 | Text on both sides |
| [03:19:36.16–03:19:47.44](#t0319) | 24 → 24 | 0 | — | `H3819–H3820` 終わりましたokちょっと準備買ってくるわ緑と黒が足んないから | `C3721–C3722` おのおの準備 | Text on both sides |
| [03:20:50.19–03:20:54.61](#t0320) | 14 → 14 | 0 | — | `H3849–H3850` それ電話しちゃったんであの経験じゃ | `C3760` 経験者 | Text on both sides |
| [03:22:44.94–03:22:48.30](#t0322) | 6 → 6 | 0 | — | `H3887` 言ってたよね | — | — |
| [03:23:01.44–03:23:06.00](#t0323) | 6 → 6 | 1 | 0.0% | `H3893–H3894` ら持ってない | — | — |
| [03:23:20.08–03:23:26.28](#t0323) | 5 → 5 | 0 | — | `H3902–H3903` のかなコツ | — | — |
| [03:24:47.63–03:24:49.07](#t0324) | 5 → 5 | 0 | — | `H3936` んですよね | — | — |
| [03:27:18.34–03:27:21.06](#t0327) | 6 → 6 | 0 | — | `H3986` 気をつけます | — | — |
| [03:27:45.86–03:27:47.78](#t0327) | 7 → 7 | 0 | — | `H3995` っぽいんだけどさ | `C3913` あ | — |
| [03:34:03.04–03:34:06.08](#t0334) | 14 → 14 | 0 | — | `H4089` 持っててほしいなって感じがするけど | `C4004` 確かに | Text on both sides |
| [03:37:50.09–03:37:55.45](#t0337) | 6 → 6 | 0 | — | `H4162–H4163` やろうかこれ誰のパラ | `C4084` あれ誰が | Text on both sides |
| [03:45:40.54–03:45:41.98](#t0345) | 7 → 7 | 2 | 36.8% | `H4324–H4325` 話ではあるうん | — | — |
| [03:46:35.55–03:46:36.43](#t0346) | 5 → 5 | 0 | — | `H4337` の詰めるの | — | — |
| [03:47:52.47–03:47:54.23](#t0347) | 6 → 6 | 0 | — | `H4356` いつか詰めて | — | — |
| [03:48:13.46–03:48:14.74](#t0348) | 5 → 5 | 1 | 0.0% | `H4361` これ違うか | — | — |
| [03:50:21.94–03:50:27.14](#t0350) | 5 → 5 | 0 | — | `H4403–H4404` 適当にいや | — | — |
| [03:51:02.88–03:51:06.88](#t0351) | 6 → 6 | 0 | — | `H4416` ガレージにも | — | — |
| [03:53:44.82–03:53:45.54](#t0353) | 6 → 6 | 1 | 0.0% | `H4468` くそはいはい | — | — |
| [03:54:03.75–03:54:03.91](#t0354) | 5 → 5 | 1 | 0.0% | `H4473` ございます | — | — |
| [03:57:19.68–03:57:48.59](#t0357) | 47 → 47 | 7 | 5.0% | `H4521–H4528` これじゃない両兵で入りますお願いこれだよねお願いしますお願いしますおはようございます89振りかけになったね | `C4390–C4391` これじゃない | Text on both sides |
| [04:00:40.98–04:00:43.78](#t0400) | 12 → 12 | 0 | — | `H4594` が入り口を塞げばいいってことです | `C4441` の経験と | Text on both sides |
| [04:04:30.63–04:04:33.83](#t0404) | 14 → 14 | 1 | 48.4% | `H4634` 野瀬さんとネルさんって今パシフィック | `C4481` これ野瀬 | Text on both sides |
| [04:05:14.87–04:05:16.15](#t0405) | 6 → 6 | 1 | 0.0% | `H4653` はい了解です | — | — |
| [04:05:47.11–04:05:48.87](#t0405) | 5 → 5 | 0 | — | `H4663` ここ1うん | — | — |
| [04:07:24.09–04:07:28.54](#t0407) | 12 → 12 | 2 | 0.0% | `H4695–H4697` バルクールあそうできたうんできた | `C4530` これこれ | Text on both sides |
| [04:07:29.18–04:07:38.14](#t0407) | 21 → 21 | 1 | 5.5% | `H4698–H4700` るのんちゃん登れるちょっと待ってねちょっと待ってマイク | `C4532–C4534` これこれこれ | Text on both sides |
| [04:08:00.30–04:08:03.98](#t0408) | 6 → 6 | 0 | — | `H4708` ないってこと | — | — |
| [04:12:50.63–04:12:54.07](#t0412) | 6 → 6 | 0 | — | `H4820` 上にずれちゃうから | `C4628` えっと | Text on both sides |
| [04:12:58.17–04:13:03.21](#t0412) | 6 → 6 | 0 | — | `H4822` 無理ですよね | — | — |
| [04:15:42.67–04:15:44.43](#t0415) | 5 → 5 | 0 | — | `H4881` に張り付いてあとは | `C4666` いるかも | Text on both sides |
| [04:16:01.08–04:16:05.40](#t0416) | 7 → 7 | 0 | — | `H4890` ちょっとランプ | — | — |
| [04:18:29.18–04:18:31.02](#t0418) | 5 → 5 | 0 | — | `H4937` どうやって | — | — |
| [04:23:37.19–04:23:38.55](#t0423) | 5 → 5 | 0 | — | `H5048` えちょっと | — | — |
| [04:26:49.11–04:26:52.71](#t0426) | 7 → 7 | 0 | — | `H5115` 打ち合うような | — | — |
| [04:26:49.11–04:26:52.71](#t0426) | 6 → 6 | 0 | — | `H5115` オッケーそう | — | — |
| [04:28:10.47–04:28:16.23](#t0428) | 6 → 6 | 0 | — | `H5146` 長押すかそう決定 | `C4903–C4904` っ消 | — |
| [04:32:37.01–04:32:38.77](#t0432) | 5 → 5 | 0 | — | `H5249` 呼びました | — | — |
| [04:36:11.56–04:36:12.28](#t0436) | 6 → 6 | 1 | 100.0% | `H5301` 治ってないの | — | — |
| [04:36:14.36–04:36:15.16](#t0436) | 5 → 5 | 1 | 0.0% | `H5303` 見えますね | — | — |
| [04:38:48.18–04:38:50.10](#t0438) | 5 → 5 | 0 | — | `H5348` と俺と俺も行 | `C5069` 持 | — |
| [04:39:53.55–04:40:06.39](#t0439) | 7 → 7 | 2 | 0.0% | `H5363–H5365` 屋上来ましたokスプ | `C5085` うちパ | Text on both sides |
| [04:44:49.98–04:44:50.38](#t0444) | 5 → 5 | 1 | 0.0% | `H5444` さあささん | — | — |
| [04:45:35.52–04:45:39.76](#t0445) | 5 → 5 | 0 | — | `H5454` どうしよう | — | — |
| [04:47:39.16–04:47:39.80](#t0447) | 5 → 5 | 0 | — | `H5490` ございます | — | — |
| [04:51:53.84–04:51:57.28](#t0451) | 7 → 7 | 2 | 0.0% | `H5570–H5572` 708置いてあるあ | `C5269` あっ | — |
| [04:52:05.20–04:52:05.84](#t0452) | 6 → 6 | 2 | 100.0% | `H5576–H5577` 行きましょうかあ | `C5271` あっ | — |
| [04:57:49.99–04:57:52.79](#t0457) | 6 → 6 | 0 | — | `H5682` 込みの皆さん | — | — |
| [04:58:04.29–04:58:16.53](#t0458) | 28 → 28 | 1 | 85.7% | `H5691–H5693` 車をずらすっていう工程が入るんですけどこのタイミング正面から歌えたら絶対ずらせないのでそのタイミングカバー正面お願い | `C5362–C5364` も待ったらちょっと待ってこれ大事な話してるかもすみません失礼 | Text on both sides |
| [05:00:53.80–05:00:59.88](#t0500) | 5 → 5 | 0 | — | `H5741` ネルさんで | — | — |
| [05:03:41.96–05:03:44.92](#t0503) | 7 → 7 | 1 | 0.0% | `H5783–H5784` ですしpcっぽい | `C5437` し | — |
| [05:12:46.27–05:12:47.95](#t0512) | 6 → 6 | 0 | — | `H5926` 無理じゃない | — | — |
| [05:19:50.00–05:19:56.08](#t0519) | 10 → 10 | 2 | 29.2% | `H6036–H6038` わかんないあれじゃあれ消滅4 | `C5641` あっあれ | Text on both sides |
| [05:22:16.40–05:22:18.88](#t0522) | 6 → 6 | 0 | — | `H6096` て気すんな正面 | `C5670` た | — |
| [05:23:04.24–05:23:07.28](#t0523) | 7 → 7 | 0 | — | `H6114` 前に1人いるよ | — | — |
| [05:24:41.58–05:24:45.34](#t0524) | 5 → 5 | 0 | — | `H6151` 出てくるよ | — | — |
| [05:26:41.39–05:26:44.27](#t0526) | 6 → 6 | 0 | — | `H6195` たやこれあの | — | — |
| [05:26:51.70–05:26:54.18](#t0526) | 6 → 6 | 0 | — | `H6200` ごめんなさい | — | — |
| [05:29:13.65–05:29:15.41](#t0529) | 6 → 6 | 0 | — | `H6264` 出た動く出た僕中 | `C5804` 何か | — |
| [05:33:13.35–05:33:19.27](#t0533) | 20 → 20 | 0 | — | `H6339–H6340` た5秒ぐらいサイレン鳴らしてなかったかもしれない | `C5863` ちゃおう | Text on both sides |
| [05:34:20.34–05:34:22.18](#t0534) | 5 → 5 | 0 | — | `H6361` 根に持ってました | `C5890–C5891` ね何だ | Text on both sides |
| [05:36:53.53–05:36:57.29](#t0536) | 5 → 5 | 0 | — | `H6415` めっちゃ夜 | — | — |
| [05:37:51.89–05:37:53.57](#t0537) | 5 → 5 | 0 | — | `H6428` ねるさんか | — | — |
| [05:37:53.65–05:37:54.93](#t0537) | 6 → 6 | 0 | — | `H6429` ねるさんです | — | — |
| [05:38:49.38–05:38:55.06](#t0538) | 6 → 6 | 0 | — | `H6451` 花分動かして | — | — |
| [05:39:07.62–05:39:08.90](#t0539) | 7 → 7 | 0 | — | `H6457` ちょっと待って救急 | `C5992` 急に | — |
| [05:40:02.41–05:40:05.93](#t0540) | 8 → 8 | 2 | 9.1% | `H6476–H6477` いってらっしゃいあじゃあ送ってもいいか | `C6019–C6021` ねバケン来たうん切った | Text on both sides |
| [05:42:05.31–05:42:10.19](#t0542) | 5 → 5 | 0 | — | `H6516` ゲーム作業 | — | — |
| [05:42:22.30–05:42:24.46](#t0542) | 7 → 7 | 2 | 11.4% | `H6520–H6521` できないままだから今 | `C6074` 今4人 | Text on both sides |
| [05:46:14.52–05:46:16.20](#t0546) | 7 → 7 | 1 | 0.0% | `H6585` いや自分は理確 | — | — |
| [05:47:09.05–05:47:10.33](#t0547) | 6 → 6 | 1 | 0.0% | `H6606` うん近いとね | — | — |
| [05:49:32.70–05:49:35.42](#t0549) | 7 → 7 | 0 | — | `H6654` めっちゃ渡すモーションを出したんだ | `C6164–C6166` 出してはいはいはいあ | Text on both sides |
| [05:50:33.16–05:50:36.92](#t0550) | 12 → 12 | 0 | — | `H6676` 終わってからにするか反省ちょっと | `C6188` は欲しい | Text on both sides |
| [05:51:17.91–05:51:18.63](#t0551) | 6 → 6 | 1 | 0.0% | `H6687` めっちゃ遠い | — | — |
| [05:54:15.26–05:54:18.30](#t0554) | 7 → 7 | 0 | — | `H6741` 側の車ありますよ | `C6253` ら | — |
| [05:56:05.72–05:56:08.44](#t0556) | 7 → 7 | 1 | 0.0% | `H6783–H6784` も見えないんですけど | `C6279` 持って | Text on both sides |
| [05:58:53.20–05:59:04.56](#t0558) | 23 → 23 | 2 | 48.6% | `H6836–H6839` こと西側から来ないと絶対な誰かの車にはぶつかると思うよ了解回 | `C6318–C6320` 話はいかなり回 | Text on both sides |
| [06:02:36.65–06:02:39.21](#t0602) | 6 → 6 | 0 | — | `H6911` テニスゾーン | — | — |
| [06:02:48.64–06:02:51.28](#t0602) | 5 → 5 | 0 | — | `H6915` 南また西側 | — | — |
| [06:03:05.36–06:03:08.80](#t0603) | 6 → 6 | 1 | 100.0% | `H6922–H6923` なんかでか入ったけど1回 | `C6398` 何かでっかい | Text on both sides |
| [06:04:46.15–06:04:48.39](#t0604) | 7 → 7 | 2 | 0.0% | `H6959–H6960` 歯磨きの声がするえ | `C6427` えっ | — |
| [06:06:21.14–06:06:22.18](#t0606) | 7 → 7 | 1 | 0.0% | `H7006` ハさんokです | — | — |
| [06:07:47.14–06:07:57.94](#t0607) | 5 → 5 | 1 | 0.0% | `H7043–H7044` ぁあれやな | — | — |
| [06:11:20.99–06:11:24.27](#t0611) | 5 → 5 | 0 | — | `H7114` 助かったる | — | — |
| [06:12:34.12–06:12:38.52](#t0612) | 11 → 11 | 1 | 71.9% | `H7141–H7142` いやそう止まりたくなかったんだよな | `C6595–C6596` はいはいいや | Text on both sides |
| [06:13:43.94–06:13:44.82](#t0613) | 5 → 5 | 0 | — | `H7166` いいんですか | `C6621` ら | — |
| [06:21:50.50–06:21:53.78](#t0621) | 7 → 7 | 0 | — | `H7347` ちたあそこで落 | — | — |
| [06:22:49.80–06:22:51.40](#t0622) | 6 → 6 | 1 | 100.0% | `H7368–H7369` 何でもないです何で | `C6832` なんで | Unstable alignment · Text on both sides |
| [06:24:27.82–06:24:36.06](#t0624) | 5 → 5 | 0 | — | `H7412–H7413` なんとよく | — | — |
| [06:26:29.64–06:26:30.60](#t0626) | 7 → 7 | 1 | 56.3% | `H7448` こっちがネルチ | — | — |
| [06:29:50.30–06:29:53.50](#t0629) | 5 → 5 | 0 | — | `H7504` なんかもなん | `C6994` 何 | — |
| [06:29:59.66–06:30:07.42](#t0629) | 23 → 23 | 0 | — | `H7508–H7509` 時のってこと素材やとかバンドとかそういうクラフト系とかが | `C6996` ときのこと | Text on both sides |
| [06:31:00.31–06:31:07.27](#t0631) | 6 → 6 | 2 | 100.0% | `H7525–H7527` すぐだ乗っ取られたでも良かった | `C7023–C7025` やばいやばいやばい | Text on both sides |
| [06:31:33.37–06:31:38.25](#t0631) | 6 → 6 | 0 | — | `H7537–H7538` すペッパーさんね | `C7033` した | — |
| [06:32:55.53–06:33:10.09](#t0632) | 19 → 19 | 4 | 14.0% | `H7567–H7571` 黄色いアンダーライト何何どうしたん喋りたかっただけだよ別になん | `C7084–C7087` もうえええええ何何何何何 | Text on both sides |
| [06:33:59.52–06:34:00.24](#t0633) | 6 → 6 | 1 | 0.0% | `H7587` うん電話して | — | — |
| [06:34:34.75–06:34:37.47](#t0634) | 5 → 5 | 0 | — | `H7597` 死ぬかわいそう | `C7109` ちで | Unstable alignment |
| [06:37:13.45–06:37:15.69](#t0637) | 6 → 6 | 0 | — | `H7658` た組なんです | — | — |
| [06:40:09.21–06:40:12.73](#t0640) | 7 → 7 | 0 | — | `H7698` もうなんかこう | — | — |
| [06:43:02.81–06:43:05.85](#t0643) | 5 → 5 | 0 | — | `H7758` 電動のボス | — | — |
| [06:45:53.33–06:45:55.97](#t0645) | 7 → 7 | 0 | — | `H7820` 絶対ダメだからすいませんあの携帯の | `C7335–C7336` じゃあ携帯でもそれも | Text on both sides |
| [06:46:31.30–06:46:32.82](#t0646) | 5 → 5 | 1 | 0.0% | `H7834` 着替え始めた急に | `C7352` じゃあ | Text on both sides |
| [06:51:11.53–06:51:13.69](#t0651) | 7 → 7 | 0 | — | `H7932` うや回復してくれ | `C7452` や | — |
| [06:51:22.49–06:51:24.81](#t0651) | 6 → 6 | 0 | — | `H7938–H7939` 早ありがとう起 | `C7460` よ | — |
| [06:51:25.21–06:51:28.33](#t0651) | 10 → 10 | 1 | 0.0% | `H7940–H7941` と思ってたおおよこせ | — | Unstable alignment |
| [06:52:27.61–06:52:32.73](#t0652) | 5 → 5 | 0 | — | `H7958` がむずい時 | — | — |
| [06:53:38.73–06:53:43.21](#t0653) | 7 → 7 | 0 | — | `H7987–H7988` 雰囲気あんまな | — | — |
| [06:56:13.19–06:56:15.99](#t0656) | 6 → 6 | 0 | — | `H8042` 人多くしたい | — | — |
| [06:56:17.75–06:56:22.71](#t0656) | 6 → 6 | 1 | 0.0% | `H8044–H8045` オッケーというか | `C7566` ok | — |
| [06:56:27.19–06:56:28.47](#t0656) | 5 → 5 | 0 | — | `H8049` ございます | — | — |
| [06:57:20.39–06:57:27.91](#t0657) | 17 → 17 | 2 | 9.5% | `H8073–H8076` 据えようもうそうだしないかもしれないけどでも | `C7591–C7592` せようはい | Text on both sides |
| [06:57:32.47–06:57:34.87](#t0657) | 5 → 5 | 0 | — | `H8079` 無線らしい | — | — |
| [06:57:57.81–06:57:59.25](#t0657) | 7 → 7 | 1 | 11.8% | `H8088` 渋春ありがとう | — | — |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-d-h" name="g-d-h"></a>

### D · Lower-priority cases · Shorter in Haas (42)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:16:41.40–00:16:42.44](#t0016) | 11 → 11 | 1 | 19.2% | — | `C0286` ありがとうございました | Nearby repetition |
| [00:35:31.78–00:35:34.50](#t0035) | 5 → 5 | 0 | — | `H0609` デ | `C0558–C0559` ルヘムメルヘ | Nearby repetition |
| [00:43:55.56–00:43:59.48](#t0043) | 9 → 3 | 0 | — | — | `C0785` タリオタリオタリオ | Consecutive repetition |
| [00:46:14.46–00:46:19.18](#t0046) | 5 → 5 | 0 | — | — | `C0847` かなえさん | Nearby repetition |
| [00:46:35.42–00:46:39.98](#t0046) | 6 → 2 | 0 | — | — | `C0852` そうそうそう | Consecutive repetition |
| [01:31:09.94–01:31:12.58](#t0131) | 9 → 3 | 2 | 15.0% | — | `C1654–C1655` こっちこっちこっち | Consecutive repetition |
| [01:31:49.06–01:31:58.34](#t0131) | 6 → 6 | 1 | 0.0% | — | `C1667–C1668` お願いします | Nearby repetition |
| [01:34:07.72–01:34:13.00](#t0134) | 5 → 5 | 0 | — | `H1770` け | `C1698` ですokok | Check language |
| [01:47:18.08–01:47:19.12](#t0147) | 6 → 2 | 0 | — | — | `C1937` うんうんうん | Consecutive repetition |
| [01:50:36.68–01:50:37.88](#t0150) | 6 → 6 | 0 | — | — | `C1995–C1996` しますお願い | Nearby repetition |
| [02:01:36.38–02:01:42.05](#t0201) | 22 → -23 | 3 | 61.8% | `H2268–H2270` 行くガレージ行くガレージ行く行ってる行ってる投げてる | `C2183–C2186` 待って待って待って待って待って待って待って待って待って待って待って待って待って待って待って待って | Consecutive repetition · Text on both sides |
| [02:15:01.56–02:15:13.20](#t0215) | 6 → 2 | 1 | 0.0% | `H2508` メアタム | `C2396–C2398` 私じゃあ目頭目頭目頭 | Consecutive repetition · Text on both sides |
| [02:24:49.17–02:24:54.94](#t0224) | 5 → -1 | 0 | — | `H2702` もうなん | `C2580` はいはいはいはい何 | Consecutive repetition · Text on both sides |
| [02:26:41.74–02:26:43.10](#t0226) | 9 → 3 | 1 | 0.0% | — | `C2608` テニステニステニス | Consecutive repetition |
| [02:38:17.20–02:38:18.16](#t0238) | 6 → 2 | 1 | 0.0% | — | `C2857` うんうんうん | Consecutive repetition |
| [02:45:43.20–02:45:44.00](#t0245) | 6 → 2 | 1 | 0.0% | — | `C3020` うんうんうん | Consecutive repetition |
| [02:50:08.16–02:50:09.44](#t0250) | 6 → 0 | 0 | — | `H3211` のか | `C3104` そうそうそうそう | Consecutive repetition |
| [02:50:43.98–02:50:45.10](#t0250) | 6 → 2 | 1 | 3.6% | — | `C3114` うんうんうん | Consecutive repetition |
| [02:53:01.22–02:53:03.62](#t0253) | 8 → 4 | 1 | 0.0% | — | `C3166–C3167` そうはいはいはい | Consecutive repetition |
| [03:19:50.98–03:19:52.74](#t0319) | 5 → -1 | 0 | — | `H3824` フこれセリー | `C3727` 来れる来れる来れるセリ | Consecutive repetition · Text on both sides |
| [03:29:42.24–03:30:17.07](#t0329) | 59 → 55 | 2 | 0.0% | `H4028` ー | `C3941–C3943` えanythingforyoudognononoyoudontwanttobecaughtdeadwearingthat | Check language · Consecutive repetition |
| [03:42:16.86–03:42:17.90](#t0342) | 6 → 6 | 0 | — | — | `C4141` 大丈夫ですよ | Nearby repetition |
| [03:51:44.67–03:51:45.24](#t0351) | 5 → 5 | 1 | 0.0% | — | `C4298` すいません | Nearby repetition |
| [04:01:07.56–04:01:08.20](#t0401) | 11 → 11 | 1 | 18.8% | — | `C4449` ありがとうございました | Nearby repetition |
| [04:15:49.28–04:16:02.56](#t0415) | 11 → 11 | 1 | 0.0% | `H4887` え | `C4668–C4670` うんthankyouえっ | Check language |
| [04:20:32.70–04:20:39.50](#t0420) | 7 → 3 | 1 | 0.0% | — | `C4744–C4745` うんうんうんで | Consecutive repetition |
| [04:32:09.36–04:32:18.00](#t0432) | 6 → -8 | 0 | — | `H5238–H5239` これでこうやって隙間から | `C4993–C4994` うんそうそうそうそうそうそうそうそう | Consecutive repetition · Text on both sides |
| [04:43:18.00–04:43:22.56](#t0443) | 6 → -2 | 0 | — | `H5424` okokok | `C5139` オッケーオッケーオッケー | Consecutive repetition · Text on both sides |
| [05:14:34.38–05:14:59.74](#t0514) | 10 → 1 | 2 | 30.0% | `H5951–H5953` オゲ行行くぞ行くぞぴょーん | `C5574–C5577` okいくぞぴょんいくぞぴょんぴょんぴょんぴょん | Consecutive repetition · Text on both sides |
| [05:26:16.56–05:26:17.36](#t0526) | 7 → 7 | 1 | 8.7% | — | `C5751` 現実的ではある | Nearby repetition |
| [05:29:39.48–05:29:43.56](#t0529) | 6 → 2 | 0 | — | — | `C5809` 了解了解了解 | Consecutive repetition |
| [05:29:48.84–05:29:55.56](#t0529) | 9 → 3 | 1 | 12.5% | `H6276` の | `C5811–C5812` う乗った乗った乗った | Consecutive repetition |
| [05:40:11.42–05:40:15.02](#t0540) | 10 → 4 | 3 | 0.0% | `H6482` あさ | `C6027–C6030` あ来たあ来たあ来たあサイ | Consecutive repetition |
| [06:01:30.66–06:01:40.18](#t0601) | 6 → 4 | 0 | — | — | `C6379–C6380` に50001 | Consecutive repetition |
| [06:01:40.18–06:01:51.46](#t0601) | 18 → -28 | 1 | 78.7% | `H6890–H6892` なんか中ね南下中このままだと高級住宅街の方行くあ高級の方行く | `C6381–C6383` 了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解 | Consecutive repetition · Text on both sides |
| [06:38:28.46–06:38:32.89](#t0638) | 18 → 1 | 0 | — | `H7677–H7678` だみたい | `C7189` 戻しな戻しな戻しな戻しな違う違う違う違う違う | Consecutive repetition · Text on both sides |
| [06:41:31.62–06:41:32.18](#t0641) | 6 → 2 | 1 | 0.0% | — | `C7257` はいはいはい | Consecutive repetition |
| [06:42:47.28–06:42:54.00](#t0642) | 8 → 2 | 0 | — | — | `C7280` はいはいはいはい | Consecutive repetition |
| [06:48:35.34–06:48:40.06](#t0648) | 8 → 2 | 0 | — | `H7871` あ | `C7395` でそうそうそうそう | Consecutive repetition |
| [06:53:09.34–06:53:09.74](#t0653) | 6 → 2 | 1 | 0.0% | — | `C7504` はいはいはい | Consecutive repetition |
| [06:53:11.97–06:53:13.50](#t0653) | 6 → 2 | 2 | 0.0% | — | `C7507–C7508` はいはいはい | Consecutive repetition |
| [06:54:35.84–06:54:39.84](#t0654) | 6 → 2 | 1 | 0.0% | `H8008` 4代5台 | `C7533–C7534` うんうんうん四大五大 | Consecutive repetition · Text on both sides |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="g-d-c" name="g-d-c"></a>

### D · Lower-priority cases · Shorter in Cohere (20)

| Time range | Raw → net | Whole cues | Coverage | Haas | Cohere | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [00:03:50.77–00:03:51.49](#t0003) | 7 → 7 | 0 | — | `H0034` おはようございま | `C0038` で | Nearby repetition |
| [00:03:51.57–00:03:52.85](#t0003) | 9 → 9 | 0 | — | `H0035–H0036` ございますおはよう | — | Nearby repetition · Unstable alignment |
| [00:07:57.04–00:07:58.08](#t0007) | 10 → 10 | 1 | 0.0% | `H0129` ありがとうございます | — | Nearby repetition |
| [00:54:48.17–00:54:53.93](#t0054) | 5 → 5 | 0 | — | `H1027` ジャーニー | — | Nearby repetition |
| [01:14:19.11–01:14:20.79](#t0114) | 5 → 5 | 0 | — | `H1395` ちょっと待って | `C1347` けど | Nearby repetition |
| [01:58:12.52–01:58:13.72](#t0158) | 12 → 4 | 1 | 0.0% | `H2187` オッケーオッケーオッケー | — | Consecutive repetition |
| [02:38:53.63–02:38:54.91](#t0238) | 6 → 6 | 0 | — | `H2983` ユニオンじゃ | — | Nearby repetition |
| [02:55:37.35–02:55:43.19](#t0255) | 7 → 1 | 0 | — | `H3318` そっかそっかそっか | `C3240` ok | Consecutive repetition |
| [03:16:46.35–03:16:51.39](#t0316) | 5 → 5 | 0 | — | `H3756` 15分後に | — | Nearby repetition · Unstable alignment |
| [03:27:22.02–03:27:23.14](#t0327) | 5 → 5 | 0 | — | `H3987` クルーザー | — | Nearby repetition |
| [04:22:35.01–04:22:37.09](#t0422) | 5 → 5 | 0 | — | `H5023` ロングシャ | — | Nearby repetition |
| [04:26:53.67–04:26:56.47](#t0426) | 12 → 4 | 0 | — | `H5117` オッケーオッケーオッケー | — | Consecutive repetition |
| [04:31:28.01–04:31:29.85](#t0431) | 8 → 4 | 0 | — | `H5223` はいはいはいそう | — | Consecutive repetition |
| [04:39:24.29–04:39:27.49](#t0439) | 5 → 5 | 0 | — | `H5357` ありがとう | — | Nearby repetition |
| [05:21:49.45–05:21:50.97](#t0521) | 8 → 0 | 1 | 84.9% | `H6083` オッケーオッケーオッケー了解了解 | `C5665` okokokok | Consecutive repetition · Text on both sides |
| [05:34:02.90–05:34:04.02](#t0534) | 5 → 5 | 0 | — | `H6354` ちっちゃい | — | Nearby repetition |
| [06:12:24.12–06:12:25.40](#t0612) | 5 → 5 | 0 | — | `H7136` どこですか | — | Nearby repetition |
| [06:21:01.35–06:21:02.79](#t0621) | 6 → 6 | 0 | — | `H7332` なろうとして | — | Nearby repetition |
| [06:23:29.73–06:23:30.45](#t0623) | 5 → 5 | 0 | — | `H7389` ありがとう | — | Nearby repetition |
| [06:56:26.71–06:56:27.03](#t0656) | 5 → 5 | 1 | 0.0% | `H8048` ありがとう | — | Nearby repetition |

[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

<a id="d-index" name="d-index"></a>

## Appendix D · Repetitions and segmentation anomalies (263)

These 263 independently flagged events can overlap with Appendix C. Repeated phrases may reflect genuine speech.

| Type | Haas | Cohere | Both tracks | Total |
| --- | --- | --- | --- | --- |
| [Consecutive repetitions](#event1) | 12 | 30 | 0 | 42 |
| [Long single-character cues](#event2) | 7 | 0 | 0 | 7 |
| [Unpunctuated runs](#event3) | 5 | 192 | 0 | 197 |
| [Full minutes without punctuation](#event4) | 0 | 7 | 0 | 7 |
| [Similar lengths, different text](#event5) | 0 | 0 | 10 | 10 |

<a id="event1" name="event1"></a>

### D1 · Consecutive repetitions (42)

Counts span punctuation and cue boundaries. The table preserves the shortest matched unit.

| Time range | Model | Repeated unit | Occurrences |
| --- | --- | --- | --- |
| [00:03:50.77–00:03:52.85](#t0003) | Haas | おはようございます | 3 |
| [00:34:18.42–00:34:27.30](#t0034) | Cohere | 大地を踏みしめて | 3 |
| [00:34:18.75–00:34:27.31](#t0034) | Haas | 大地を踏みしめて | 3 |
| [00:34:38.82–00:34:40.26](#t0034) | Cohere | ハンター | 4 |
| [00:34:38.91–00:34:40.51](#t0034) | Haas | ハンター | 4 |
| [00:35:23.14–00:35:34.50](#t0035) | Cohere | メルヘム | 9 |
| [00:38:04.76–00:38:07.24](#t0038) | Haas | そう | 8 |
| [00:43:48.74–00:43:55.86](#t0043) | Haas | ガリオ | 6 |
| [00:43:49.64–00:43:55.40](#t0043) | Cohere | ガリオ | 7 |
| [01:07:43.84–01:07:46.32](#t0107) | Cohere | ピ | 10 |
| [01:13:41.06–01:13:47.06](#t0113) | Cohere | お願いします | 4 |
| [01:14:19.11–01:14:20.79](#t0114) | Haas | ちょっと待って | 3 |
| [01:18:20.92–01:18:23.08](#t0118) | Cohere | ちょうだい | 4 |
| [01:23:47.24–01:23:50.52](#t0123) | Haas | 聞こえてない | 3 |
| [01:28:50.04–01:29:09.96](#t0128) | Cohere | 行くよ | 21 |
| [01:31:49.06–01:31:58.34](#t0131) | Cohere | お願いします | 3 |
| [01:50:35.96–01:50:37.88](#t0150) | Cohere | お願いします | 3 |
| [02:01:36.38–02:01:42.05](#t0201) | Cohere | 待って | 18 |
| [02:04:43.70–02:04:46.34](#t0204) | Cohere | めっちゃいる | 5 |
| [03:42:04.16–03:42:07.28](#t0342) | Cohere | 下ろしちゃって | 3 |
| [03:49:30.08–03:49:31.52](#t0349) | Cohere | すみません | 4 |
| [03:49:30.13–03:49:32.05](#t0349) | Haas | すいません | 4 |
| [04:07:23.98–04:07:39.98](#t0407) | Cohere | これ | 8 |
| [04:32:12.88–04:32:18.00](#t0432) | Cohere | そう | 8 |
| [05:24:00.88–05:24:09.20](#t0524) | Cohere | オッケー | 7 |
| [05:35:31.20–05:35:41.52](#t0535) | Cohere | まあ | 10 |
| [05:35:34.74–05:35:38.42](#t0535) | Haas | まあ | 10 |
| [05:46:52.76–05:47:02.12](#t0546) | Cohere | ありがとうございます | 6 |
| [05:47:36.36–05:47:40.52](#t0547) | Cohere | ますお願いし | 3 |
| [06:00:00.59–06:00:06.91](#t0600) | Haas | 90からなんか | 3 |
| [06:01:40.18–06:01:51.46](#t0601) | Cohere | 了解 | 25 |
| [06:02:19.60–06:02:29.68](#t0602) | Cohere | そろそろテニス場 | 3 |
| [06:11:26.12–06:11:36.92](#t0611) | Cohere | おったんですけど | 3 |
| [06:21:35.38–06:21:38.34](#t0621) | Cohere | リュウミーシェン | 3 |
| [06:22:54.75–06:22:57.79](#t0622) | Cohere | 何でもないです | 3 |
| [06:22:57.87–06:23:02.75](#t0622) | Cohere | それ違う | 8 |
| [06:31:04.08–06:31:10.24](#t0631) | Cohere | やばい | 9 |
| [06:31:08.55–06:31:13.83](#t0631) | Haas | やばい | 8 |
| [06:37:49.44–06:37:58.88](#t0637) | Cohere | チェアの綴り | 5 |
| [06:46:53.26–06:46:58.22](#t0646) | Cohere | したすいませんで | 4 |
| [06:50:01.56–06:50:03.48](#t0650) | Cohere | ナイスアタック | 3 |
| [06:50:01.74–06:50:03.58](#t0650) | Haas | ナイスアタック | 3 |

[↑ Repetitions and segmentation anomalies](#d-index)　·　[↑ Contents](#review-top)

<a id="event2" name="event2"></a>

### D2 · Long single-character cues (7)

One text character displayed for more than 5 seconds. Original punctuation is shown.

| Time range | Model | Text | Duration (s) |
| --- | --- | --- | --- |
| [00:52:13.04–00:52:26.28](#t0052) | Haas | よ | 13.24 |
| [00:52:26.28–00:52:39.52](#t0052) | Haas | ね。 | 13.24 |
| [01:50:58.32–01:51:24.80](#t0150) | Haas | ょ。 | 26.48 |
| [02:04:34.36–02:04:58.68](#t0204) | Haas | 4。 | 24.32 |
| [05:20:39.86–05:20:55.54](#t0520) | Haas | ー? | 15.68 |
| [06:24:47.84–06:24:53.56](#t0624) | Haas | で | 5.72 |
| [06:24:53.56–06:24:59.28](#t0624) | Haas | す。 | 5.72 |

[↑ Repetitions and segmentation anomalies](#d-index)　·　[↑ Contents](#review-top)

<a id="event3" name="event3"></a>

### D3 · Unpunctuated runs (197)

At least 50 characters, with all gaps between cues shorter than 1 second.

| Time range | Model | Cues | Characters |
| --- | --- | --- | --- |
| [00:05:00.02–00:05:12.10](#t0005) | Cohere | 2 | 72 |
| [00:08:04.46–00:08:14.94](#t0008) | Cohere | 3 | 71 |
| [00:09:19.28–00:09:27.28](#t0009) | Cohere | 2 | 50 |
| [00:09:28.40–00:09:38.00](#t0009) | Cohere | 2 | 59 |
| [00:13:18.58–00:13:28.82](#t0013) | Cohere | 2 | 58 |
| [00:24:20.56–00:24:27.52](#t0024) | Cohere | 2 | 52 |
| [00:24:39.36–00:24:47.68](#t0024) | Cohere | 2 | 61 |
| [00:26:37.78–00:26:50.02](#t0026) | Cohere | 2 | 82 |
| [00:28:35.88–00:28:46.52](#t0028) | Cohere | 2 | 55 |
| [00:36:34.78–00:36:45.50](#t0036) | Haas | 3 | 75 |
| [00:36:46.48–00:37:06.08](#t0036) | Cohere | 4 | 121 |
| [00:37:07.69–00:37:20.73](#t0037) | Haas | 4 | 61 |
| [00:46:12.06–00:46:19.18](#t0046) | Cohere | 2 | 60 |
| [00:51:01.14–00:51:11.62](#t0051) | Cohere | 2 | 63 |
| [00:54:24.84–00:54:33.56](#t0054) | Cohere | 2 | 59 |
| [00:56:52.62–00:57:01.58](#t0056) | Cohere | 2 | 60 |
| [00:58:44.06–00:58:52.94](#t0058) | Cohere | 3 | 70 |
| [01:00:10.50–01:00:21.54](#t0100) | Cohere | 2 | 77 |
| [01:06:40.68–01:07:00.92](#t0106) | Cohere | 5 | 140 |
| [01:08:14.06–01:08:20.54](#t0108) | Cohere | 2 | 62 |
| [01:08:39.02–01:08:59.06](#t0108) | Cohere | 5 | 165 |
| [01:09:17.14–01:09:25.46](#t0109) | Cohere | 2 | 61 |
| [01:09:37.70–01:09:48.02](#t0109) | Cohere | 2 | 64 |
| [01:09:53.32–01:10:16.04](#t0109) | Cohere | 5 | 157 |
| [01:11:07.48–01:11:17.00](#t0111) | Cohere | 2 | 69 |
| [01:23:37.88–01:24:03.86](#t0123) | Cohere | 6 | 178 |
| [01:24:15.14–01:24:22.66](#t0124) | Cohere | 2 | 54 |
| [01:24:33.12–01:24:44.00](#t0124) | Cohere | 2 | 66 |
| [01:24:53.76–01:25:07.70](#t0124) | Cohere | 3 | 92 |
| [01:25:10.10–01:25:24.50](#t0125) | Cohere | 3 | 66 |
| [01:25:26.50–01:25:36.02](#t0125) | Cohere | 2 | 72 |
| [01:29:49.38–01:30:02.02](#t0129) | Cohere | 3 | 105 |
| [01:31:43.38–01:31:56.98](#t0131) | Cohere | 2 | 63 |
| [01:33:13.04–01:33:24.40](#t0133) | Cohere | 2 | 71 |
| [01:38:30.30–01:38:43.80](#t0138) | Cohere | 3 | 92 |
| [01:38:30.46–01:38:38.14](#t0138) | Haas | 2 | 53 |
| [01:38:45.56–01:38:58.12](#t0138) | Cohere | 3 | 87 |
| [01:39:36.88–01:40:01.84](#t0139) | Cohere | 5 | 155 |
| [01:42:38.90–01:42:48.70](#t0142) | Cohere | 2 | 77 |
| [01:42:46.06–01:42:55.66](#t0142) | Haas | 3 | 57 |
| [01:43:56.08–01:44:16.32](#t0143) | Cohere | 5 | 143 |
| [01:49:31.10–01:49:40.38](#t0149) | Cohere | 2 | 67 |
| [01:49:42.28–01:49:52.60](#t0149) | Cohere | 2 | 58 |
| [01:55:21.36–01:55:31.52](#t0155) | Cohere | 2 | 75 |
| [02:04:14.50–02:04:34.98](#t0204) | Cohere | 4 | 121 |
| [02:04:39.06–02:04:47.78](#t0204) | Cohere | 3 | 63 |
| [02:04:57.98–02:05:06.46](#t0204) | Cohere | 2 | 60 |
| [02:05:55.86–02:06:10.50](#t0205) | Cohere | 3 | 74 |
| [02:06:34.64–02:07:00.00](#t0206) | Cohere | 4 | 134 |
| [02:09:43.40–02:09:57.56](#t0209) | Cohere | 2 | 68 |
| [02:12:43.58–02:12:52.94](#t0212) | Cohere | 2 | 64 |
| [02:13:30.36–02:13:38.52](#t0213) | Cohere | 2 | 62 |
| [02:13:47.56–02:13:56.92](#t0213) | Cohere | 3 | 62 |
| [02:14:04.96–02:14:23.20](#t0214) | Cohere | 4 | 88 |
| [02:16:48.90–02:16:58.58](#t0216) | Cohere | 2 | 62 |
| [02:17:00.02–02:17:10.98](#t0217) | Cohere | 3 | 90 |
| [02:17:12.02–02:17:36.88](#t0217) | Cohere | 6 | 162 |
| [02:17:37.92–02:17:46.64](#t0217) | Cohere | 2 | 78 |
| [02:25:48.90–02:26:07.14](#t0225) | Cohere | 4 | 117 |
| [02:26:08.74–02:26:19.70](#t0226) | Cohere | 3 | 75 |
| [02:28:50.26–02:29:00.74](#t0228) | Cohere | 3 | 95 |
| [02:34:59.16–02:35:08.92](#t0234) | Cohere | 2 | 68 |
| [02:36:41.10–02:36:49.18](#t0236) | Cohere | 2 | 53 |
| [02:36:53.18–02:37:12.10](#t0236) | Cohere | 5 | 142 |
| [02:37:17.14–02:37:29.94](#t0237) | Cohere | 3 | 99 |
| [02:37:44.40–02:37:57.20](#t0237) | Cohere | 2 | 64 |
| [02:37:58.32–02:38:11.52](#t0237) | Cohere | 3 | 81 |
| [02:43:55.68–02:44:04.48](#t0243) | Cohere | 2 | 57 |
| [02:44:32.20–02:44:40.90](#t0244) | Cohere | 2 | 54 |
| [02:45:07.64–02:45:16.76](#t0245) | Cohere | 2 | 62 |
| [02:45:22.52–02:45:34.84](#t0245) | Cohere | 2 | 68 |
| [02:47:55.72–02:48:08.44](#t0247) | Cohere | 2 | 75 |
| [02:48:22.92–02:48:29.48](#t0248) | Cohere | 2 | 60 |
| [02:49:18.98–02:49:34.34](#t0249) | Cohere | 3 | 93 |
| [02:50:10.54–02:50:23.50](#t0250) | Cohere | 3 | 83 |
| [02:51:44.26–02:51:57.06](#t0251) | Cohere | 3 | 84 |
| [02:56:06.98–02:56:18.02](#t0256) | Cohere | 2 | 73 |
| [02:59:45.86–03:00:00.50](#t0259) | Cohere | 3 | 80 |
| [03:00:01.54–03:00:14.58](#t0300) | Cohere | 2 | 74 |
| [03:00:19.40–03:00:40.68](#t0300) | Cohere | 4 | 147 |
| [03:05:49.18–03:06:01.02](#t0305) | Cohere | 2 | 79 |
| [03:06:50.22–03:07:01.98](#t0306) | Cohere | 4 | 99 |
| [03:08:00.86–03:08:13.02](#t0308) | Cohere | 3 | 76 |
| [03:08:15.58–03:08:25.98](#t0308) | Cohere | 2 | 65 |
| [03:08:27.26–03:08:37.18](#t0308) | Cohere | 2 | 57 |
| [03:08:38.78–03:08:51.42](#t0308) | Cohere | 2 | 69 |
| [03:08:54.16–03:09:04.80](#t0308) | Cohere | 3 | 76 |
| [03:09:08.40–03:09:49.30](#t0309) | Cohere | 9 | 242 |
| [03:09:55.08–03:10:05.48](#t0309) | Cohere | 2 | 72 |
| [03:10:08.99–03:10:24.36](#t0310) | Cohere | 3 | 91 |
| [03:10:30.08–03:10:38.24](#t0310) | Cohere | 2 | 55 |
| [03:11:51.82–03:12:00.78](#t0311) | Cohere | 2 | 65 |
| [03:12:21.90–03:12:30.70](#t0312) | Cohere | 2 | 67 |
| [03:12:39.90–03:12:58.86](#t0312) | Cohere | 3 | 107 |
| [03:12:59.90–03:13:07.58](#t0312) | Cohere | 2 | 61 |
| [03:14:14.76–03:14:23.80](#t0314) | Cohere | 2 | 69 |
| [03:14:29.40–03:14:44.20](#t0314) | Cohere | 3 | 100 |
| [03:22:40.62–03:22:48.30](#t0322) | Haas | 2 | 66 |
| [03:25:14.12–03:25:34.84](#t0325) | Cohere | 4 | 118 |
| [03:28:35.98–03:28:45.42](#t0328) | Cohere | 2 | 56 |
| [03:31:47.54–03:32:00.82](#t0331) | Cohere | 3 | 73 |
| [03:34:22.00–03:34:30.00](#t0334) | Cohere | 2 | 58 |
| [03:37:56.38–03:38:08.14](#t0337) | Cohere | 3 | 82 |
| [03:39:31.58–03:39:39.02](#t0339) | Cohere | 2 | 62 |
| [03:45:13.70–03:45:25.14](#t0345) | Cohere | 2 | 79 |
| [03:46:09.54–03:46:30.74](#t0346) | Cohere | 4 | 99 |
| [03:48:57.72–03:49:10.36](#t0348) | Cohere | 3 | 88 |
| [03:49:52.26–03:50:07.54](#t0349) | Cohere | 3 | 91 |
| [03:53:20.76–03:53:29.96](#t0353) | Cohere | 2 | 52 |
| [03:56:35.08–03:56:42.28](#t0356) | Cohere | 2 | 55 |
| [03:59:45.28–03:59:55.04](#t0359) | Cohere | 2 | 50 |
| [04:04:56.73–04:05:09.92](#t0404) | Cohere | 3 | 95 |
| [04:05:17.84–04:05:40.24](#t0405) | Cohere | 5 | 141 |
| [04:10:07.96–04:10:21.16](#t0410) | Cohere | 2 | 67 |
| [04:10:22.28–04:10:32.20](#t0410) | Cohere | 2 | 57 |
| [04:10:38.18–04:10:50.34](#t0410) | Cohere | 3 | 65 |
| [04:12:00.92–04:12:14.68](#t0412) | Cohere | 3 | 65 |
| [04:13:10.34–04:13:20.26](#t0413) | Cohere | 3 | 90 |
| [04:13:28.20–04:13:43.96](#t0413) | Cohere | 3 | 103 |
| [04:14:50.62–04:15:00.78](#t0414) | Cohere | 2 | 58 |
| [04:15:04.06–04:15:12.14](#t0415) | Cohere | 2 | 52 |
| [04:15:15.18–04:15:36.00](#t0415) | Cohere | 4 | 125 |
| [04:15:39.44–04:15:56.40](#t0415) | Cohere | 4 | 96 |
| [04:15:58.72–04:16:14.46](#t0415) | Cohere | 4 | 95 |
| [04:17:27.96–04:17:50.80](#t0417) | Cohere | 4 | 134 |
| [04:17:51.84–04:18:21.22](#t0417) | Cohere | 6 | 179 |
| [04:18:22.42–04:18:38.34](#t0418) | Cohere | 3 | 97 |
| [04:18:39.78–04:19:04.92](#t0418) | Cohere | 6 | 154 |
| [04:20:00.38–04:20:15.74](#t0420) | Cohere | 3 | 109 |
| [04:21:09.66–04:21:25.66](#t0421) | Cohere | 3 | 67 |
| [04:23:30.10–04:23:44.26](#t0423) | Cohere | 3 | 92 |
| [04:23:50.26–04:24:01.38](#t0423) | Cohere | 3 | 76 |
| [04:30:02.32–04:30:21.38](#t0430) | Cohere | 4 | 110 |
| [04:31:53.44–04:32:00.40](#t0431) | Cohere | 2 | 51 |
| [04:32:04.24–04:32:11.84](#t0432) | Cohere | 2 | 53 |
| [04:32:32.18–04:32:42.66](#t0432) | Cohere | 3 | 75 |
| [04:32:43.94–04:32:51.78](#t0432) | Cohere | 2 | 51 |
| [04:40:39.98–04:40:49.02](#t0440) | Cohere | 2 | 58 |
| [04:40:50.14–04:40:58.54](#t0440) | Cohere | 2 | 63 |
| [04:40:59.58–04:41:05.90](#t0440) | Cohere | 2 | 56 |
| [04:51:25.32–04:51:33.32](#t0451) | Cohere | 2 | 54 |
| [04:52:45.64–04:52:53.64](#t0452) | Cohere | 2 | 55 |
| [04:55:13.26–04:55:23.26](#t0455) | Cohere | 3 | 83 |
| [04:56:38.84–04:56:49.16](#t0456) | Cohere | 3 | 72 |
| [04:57:10.96–04:57:34.16](#t0457) | Cohere | 5 | 144 |
| [04:58:18.96–04:58:33.04](#t0458) | Cohere | 3 | 80 |
| [04:59:26.16–04:59:36.72](#t0459) | Cohere | 3 | 65 |
| [05:00:56.56–05:01:07.28](#t0500) | Cohere | 3 | 67 |
| [05:01:08.57–05:01:16.80](#t0501) | Cohere | 2 | 53 |
| [05:07:46.92–05:07:53.24](#t0507) | Cohere | 2 | 50 |
| [05:17:16.72–05:17:31.84](#t0517) | Cohere | 3 | 75 |
| [05:19:54.42–05:20:04.14](#t0519) | Cohere | 2 | 67 |
| [05:20:56.04–05:21:08.50](#t0520) | Cohere | 2 | 65 |
| [05:21:32.14–05:21:48.94](#t0521) | Cohere | 4 | 110 |
| [05:21:53.90–05:22:01.98](#t0521) | Cohere | 2 | 62 |
| [05:22:22.94–05:22:35.34](#t0522) | Cohere | 3 | 89 |
| [05:23:24.68–05:23:35.96](#t0523) | Cohere | 2 | 72 |
| [05:23:45.12–05:23:55.36](#t0523) | Cohere | 2 | 70 |
| [05:23:56.72–05:24:04.48](#t0523) | Cohere | 2 | 59 |
| [05:26:58.70–05:27:07.10](#t0526) | Cohere | 2 | 55 |
| [05:27:27.54–05:27:34.26](#t0527) | Cohere | 2 | 51 |
| [05:27:45.22–05:28:08.72](#t0527) | Cohere | 6 | 158 |
| [05:28:13.36–05:28:22.24](#t0528) | Cohere | 2 | 54 |
| [05:29:20.86–05:29:52.20](#t0529) | Cohere | 6 | 169 |
| [05:30:00.04–05:30:08.76](#t0530) | Cohere | 2 | 60 |
| [05:34:58.04–05:35:13.64](#t0534) | Cohere | 3 | 87 |
| [05:35:34.72–05:35:43.92](#t0535) | Cohere | 2 | 60 |
| [05:36:05.44–05:36:16.96](#t0536) | Cohere | 3 | 75 |
| [05:36:21.60–05:36:30.64](#t0536) | Cohere | 2 | 55 |
| [05:41:59.26–05:42:07.74](#t0541) | Cohere | 2 | 55 |
| [05:45:47.82–05:46:11.98](#t0545) | Cohere | 5 | 152 |
| [05:46:52.76–05:47:02.12](#t0546) | Cohere | 2 | 73 |
| [05:48:05.08–05:48:31.78](#t0548) | Cohere | 6 | 177 |
| [05:48:36.82–05:48:46.42](#t0548) | Cohere | 2 | 52 |
| [05:49:05.48–05:49:19.56](#t0549) | Cohere | 3 | 81 |
| [05:56:13.36–05:56:24.00](#t0556) | Cohere | 3 | 75 |
| [05:56:31.60–05:56:48.88](#t0556) | Cohere | 3 | 83 |
| [06:01:40.18–06:01:47.61](#t0601) | Cohere | 2 | 64 |
| [06:02:02.56–06:02:11.36](#t0602) | Cohere | 2 | 59 |
| [06:04:53.14–06:05:17.62](#t0604) | Cohere | 5 | 148 |
| [06:09:07.32–06:09:33.96](#t0609) | Cohere | 6 | 178 |
| [06:11:23.40–06:11:32.52](#t0611) | Cohere | 2 | 53 |
| [06:17:12.92–06:17:31.48](#t0617) | Cohere | 4 | 127 |
| [06:18:54.20–06:19:01.32](#t0618) | Cohere | 2 | 61 |
| [06:19:02.52–06:19:15.40](#t0619) | Cohere | 3 | 95 |
| [06:19:56.26–06:20:05.14](#t0619) | Cohere | 2 | 66 |
| [06:20:08.34–06:20:19.70](#t0620) | Cohere | 2 | 71 |
| [06:21:44.34–06:21:54.66](#t0621) | Cohere | 2 | 59 |
| [06:29:43.90–06:29:54.13](#t0629) | Cohere | 2 | 68 |
| [06:31:29.70–06:31:37.86](#t0631) | Cohere | 2 | 54 |
| [06:33:07.28–06:33:18.00](#t0633) | Cohere | 2 | 58 |
| [06:40:10.50–06:40:21.14](#t0640) | Cohere | 3 | 76 |
| [06:42:33.00–06:42:45.12](#t0642) | Cohere | 2 | 60 |
| [06:45:02.28–06:45:13.08](#t0645) | Cohere | 3 | 69 |
| [06:48:32.06–06:48:40.06](#t0648) | Cohere | 2 | 54 |
| [06:49:19.08–06:49:29.88](#t0649) | Cohere | 2 | 53 |
| [06:55:25.76–06:55:39.44](#t0655) | Cohere | 3 | 103 |

[↑ Repetitions and segmentation anomalies](#d-index)　·　[↑ Contents](#review-top)

<a id="event4" name="event4"></a>

### D4 · Full minutes without punctuation (7)

Cues are assigned by start time. Each track has at least 100 characters and Cohere has no common punctuation.

| Time range | Haas chars | Haas marks | Cohere chars | Cohere marks |
| --- | --- | --- | --- | --- |
| [00:24:00.00–00:25:00.00](#t0024) | 145 | 22 | 154 | 0 |
| [01:24:00.00–01:25:00.00](#t0124) | 278 | 29 | 299 | 0 |
| [02:06:00.00–02:07:00.00](#t0206) | 254 | 11 | 248 | 0 |
| [02:25:00.00–02:26:00.00](#t0225) | 237 | 17 | 223 | 0 |
| [02:37:00.00–02:38:00.00](#t0237) | 342 | 33 | 342 | 0 |
| [04:13:00.00–04:14:00.00](#t0413) | 335 | 36 | 355 | 0 |
| [04:18:00.00–04:19:00.00](#t0418) | 367 | 28 | 367 | 0 |

[↑ Repetitions and segmentation anomalies](#d-index)　·　[↑ Contents](#review-top)

<a id="event5" name="event5"></a>

### D5 · Similar lengths, different text (10)

Check whether the two tracks captured different utterances despite similar lengths.

| Time range | Haas characters | Cohere characters |
| --- | --- | --- |
| [00:41:34.65–00:41:41.61](#t0041) | 12 | 16 |
| [01:23:59.16–01:24:08.18](#t0123) | 21 | 25 |
| [02:13:17.42–02:13:23.24](#t0213) | 16 | 13 |
| [04:10:42.02–04:10:51.73](#t0410) | 16 | 16 |
| [04:37:09.34–04:37:18.86](#t0437) | 15 | 13 |
| [04:39:01.06–04:39:09.70](#t0439) | 17 | 14 |
| [04:46:39.00–04:46:46.28](#t0446) | 15 | 18 |
| [05:07:26.20–05:07:47.90](#t0507) | 42 | 43 |
| [06:09:11.32–06:09:21.83](#t0609) | 11 | 15 |
| [06:27:41.12–06:27:53.38](#t0627) | 20 | 20 |

[↑ Repetitions and segmentation anomalies](#d-index)　·　[↑ Contents](#review-top)

<a id="e-index" name="e-index"></a>

## Appendix E · Original subtitle timeline (15,862)

H marks Haas and C marks Cohere, followed by the original SRT cue number. Both tracks appear in order of their original start times, without the alignment offset. Each cue appears in the minute when it starts. Times retain hundredths of a second because the final millisecond digit is always zero in the source files.

| Hour | Every 10 minutes |
| --- | --- |
| 00 | [00:00](#t0000) · [00:10](#t0010) · [00:20](#t0020) · [00:30](#t0030) · [00:40](#t0040) · [00:50](#t0050) |
| 01 | [01:00](#t0100) · [01:10](#t0110) · [01:20](#t0120) · [01:30](#t0130) · [01:40](#t0140) · [01:50](#t0150) |
| 02 | [02:00](#t0200) · [02:10](#t0210) · [02:20](#t0220) · [02:30](#t0230) · [02:40](#t0240) · [02:50](#t0250) |
| 03 | [03:00](#t0300) · [03:10](#t0310) · [03:20](#t0320) · [03:30](#t0330) · [03:40](#t0340) · [03:50](#t0350) |
| 04 | [04:00](#t0400) · [04:10](#t0410) · [04:20](#t0420) · [04:30](#t0430) · [04:40](#t0440) · [04:50](#t0450) |
| 05 | [05:00](#t0500) · [05:10](#t0510) · [05:20](#t0520) · [05:30](#t0530) · [05:40](#t0540) · [05:50](#t0550) |
| 06 | [06:00](#t0600) · [06:10](#t0610) · [06:20](#t0620) · [06:30](#t0630) · [06:40](#t0640) · [06:50](#t0650) |
| 07 | [07:00](#t0700) |

### 00:00–00:10

[00:00](#t0000) · [00:01](#t0001) · [00:02](#t0002) · [00:03](#t0003) · [00:04](#t0004) · [00:05](#t0005) · [00:06](#t0006) · [00:07](#t0007) · [00:08](#t0008) · [00:09](#t0009)

#### T00:00

```text
C0001  00:00:02.40–00:00:02.80  よいしょ
H0001  00:00:02.72–00:00:03.12  よいしょ
C0002  00:00:10.80–00:00:11.20  おはよう
H0002  00:00:10.96–00:00:11.92  おはよう。
C0003  00:00:24.24–00:00:28.24  マウス充電すんの忘れてたから、ちょっとマウス充電時間とする。
H0003  00:00:24.48–00:00:28.80  マウス充電すんの忘れてたから、ちょっとマウス充電時間とする。
C0004  00:00:40.88–00:00:42.72  体調は大丈夫何か
H0004  00:00:41.21–00:00:43.21  体調は大丈夫なんか
C0005  00:00:44.16–00:00:45.60  寝不足だった普通に。
H0005  00:00:44.33–00:00:46.09  寝不足だった、普通に。
```

#### T00:01

```text
C0006  00:01:02.89–00:01:05.36  落ちたわGTAファック!
H0006  00:01:03.14–00:01:05.38  落ちたわ、gtaファック
C0007  00:01:13.28–00:01:15.12  そう連日夜遅いし、
H0007  00:01:14.10–00:01:15.62  ス夜遅いし、
C0008  00:01:16.24–00:01:18.64  座学やってる日は朝とかまでやってるしで
H0008  00:01:16.50–00:01:18.98  ザークやってる日は朝とかまでやってるしで
C0009  00:01:20.72–00:01:21.44  バランバラン。
H0009  00:01:20.90–00:01:21.70  バランバラン。
C0010  00:01:43.04–00:01:43.20  うん
```

#### T00:02

```text
C0011  00:02:00.88–00:02:02.48  いやそうあと数日だからね。
H0010  00:02:01.16–00:02:03.24  嘘、あと数日だからね。
C0012  00:02:05.76–00:02:08.00  あと数日じゃなかったら今日寝てたまである。
H0011  00:02:05.96–00:02:08.68  あと数日じゃなかったら、今日寝てたまである。
C0013  00:02:12.44–00:02:15.32  マットタウンベータとかめっちゃ長かったのかな。
H0012  00:02:12.68–00:02:15.48  マットタウンデータとかめっちゃ長かったのかな、
C0014  00:02:15.32–00:02:16.76  何日やってたか分かんないけど。
H0013  00:02:15.48–00:02:17.32  何日やってたかわかんないけど。
C0015  00:02:18.76–00:02:21.08  普通になんか寝てた日とかあったような気がする
H0014  00:02:18.92–00:02:21.64  普通になんか寝てた日とかあったような気がする。
C0016  00:02:26.44–00:02:27.72  まあVCRはね、
H0015  00:02:26.52–00:02:28.28  ま、vtrはね、
C0017  00:02:28.92–00:02:31.88  短い期間なのがいいところもあるから。
H0016  00:02:29.24–00:02:30.76  短い期間なのが。
H0017  00:02:31.15–00:02:32.59  いいところもあるから、
C0018  00:02:33.88–00:02:35.40  短い期間だからこそ
H0018  00:02:34.11–00:02:35.63  短い期間だからこそ
C0019  00:02:37.72–00:02:39.88  やりきらないとなってなる
H0019  00:02:38.27–00:02:40.51  やりきらないとなーってなる。
C0020  00:02:45.46–00:02:46.34  1ヶ月ぐらいあった。
H0020  00:02:45.63–00:02:48.03  1ヶ月ぐらいあった、ああ、だからか。
C0021  00:02:46.34–00:02:47.46  ああ、だからか。
C0022  00:02:56.10–00:02:58.58  マットタウンベータ面白かったな。
H0021  00:02:56.35–00:02:59.55  マッドタウンベーター面白かったなぁ、警察。
C0023  00:02:58.58–00:02:59.30  警察。
```

#### T00:03

```text
C0024  00:03:07.46–00:03:07.94  受けてたな。
H0022  00:03:07.68–00:03:08.88  受けてたな、結構
C0025  00:03:07.94–00:03:08.66  結構。
C0026  00:03:10.42–00:03:11.78  大変だったけど。
H0023  00:03:10.64–00:03:12.24  大変だったけど。
H0024  00:03:13.36–00:03:18.64  え、マットタウンデータより前の警察の時かななんかいつだったか忘れたけど
C0027  00:03:13.38–00:03:16.58  え、マットタウンベータより前の警察の時かな?
C0028  00:03:16.58–00:03:17.14  なんかいつ?
C0029  00:03:17.30–00:03:18.50  あったか忘れたけど。
C0030  00:03:21.54–00:03:22.98  あのなんだっけ?
H0025  00:03:22.64–00:03:23.52  なんだっけ?
C0031  00:03:25.94–00:03:31.22  大型とかも重なりすぎて、うちなんか飛行場を1人で行った回あったんだよな。
H0026  00:03:26.24–00:03:31.44  大型とかも重なりすぎて、うちなんか飛行場を1人で行った回あったんだよな、
C0032  00:03:31.22–00:03:31.62  確か。
H0027  00:03:31.44–00:03:31.92  確か。
C0033  00:03:32.66–00:03:33.86  飛行場行ける人いますか?
H0028  00:03:32.93–00:03:34.37  飛行中行ける人いますかつって
C0034  00:03:33.86–00:03:37.70  つっていなくて、他のやつでみんなまだ対応中で、
H0029  00:03:35.01–00:03:38.37  いなくて、他のやつでみんなまだ対応中で、
C0035  00:03:38.42–00:03:40.90  警察行かないのもギャング悲しいかなと思って。
H0030  00:03:38.61–00:03:41.41  警察行かないのもギャング悲しいかなと思って、
C0036  00:03:41.22–00:03:43.06  サイレンだけでも鳴らさないとみたいな。
H0031  00:03:41.49–00:03:43.65  サイレンだけでも鳴らさないとみたいな。
C0037  00:03:47.30–00:03:48.18  おはようございます。
H0032  00:03:47.49–00:03:49.57  おはようございます。
C0038  00:03:49.46–00:03:51.14  はいお疲れですおはよう
H0033  00:03:49.65–00:03:50.45  はい、お疲れ。
H0034  00:03:50.77–00:03:51.49  おはようございます。
H0035  00:03:51.57–00:03:52.29  おはようございます。
H0036  00:03:52.37–00:03:52.85  おはようございます
C0039  00:03:52.74–00:03:52.82  ございます
C0040  00:03:54.42–00:03:57.22  はるさんダイヤってどれぐらいあったらうれしいの?
H0037  00:03:54.61–00:03:57.73  はるさん、ダイヤってどれぐらいあったら嬉しいの?
C0041  00:03:58.50–00:04:00.26  あれうちごめんね今ちょっと電話中
H0038  00:03:58.69–00:04:00.85  あれ、うちごめんね今ちょっと電話中。
```

#### T00:04

```text
C0042  00:04:01.70–00:04:02.18  あった?
H0039  00:04:02.02–00:04:02.26  あと
C0043  00:04:02.26–00:04:02.50  うん
C0044  00:04:03.62–00:04:04.26  何だっけ?
H0040  00:04:03.86–00:04:04.50  なんだっけ
C0045  00:04:06.10–00:04:06.66  何じゃろう?
H0041  00:04:06.42–00:04:06.90  なんじゃろう
C0046  00:04:07.06–00:04:08.98  押収されてるわ最後何やったんだっけ?
H0042  00:04:07.62–00:04:09.54  されてるわ、最後、何やったんだっけ?
C0047  00:04:11.70–00:04:12.98  あれマジおもろかったんやな
H0043  00:04:11.78–00:04:13.14  あれ、マジおもろかったんよな
C0048  00:04:14.18–00:04:18.66  一人で聞こえてますって当たり前のように高速で殺された気がするあれどれぐらいあったら
H0044  00:04:14.34–00:04:18.26  1人で聞こえてきますって、当たり前のように高速で殺された気がする。
C0049  00:04:18.66–00:04:19.30  うれしい?
C0050  00:04:19.98–00:04:21.98  そりゃもういくらでもあればある
H0045  00:04:20.10–00:04:21.46  そりゃもういくらでも。
H0046  00:04:21.62–00:04:23.94  あれは1人で殲滅したいんだよね、山
C0051  00:04:22.22–00:04:27.42  一人で殲滅したいんだよね山そうとも言えるかもしれない一人で全部やってやろうみたいな。
H0047  00:04:24.82–00:04:28.10  そうとも言えるかもしれない、1人で全部やってやろうみたいなけどその
C0052  00:04:27.42–00:04:29.74  いいけどその全然足んないって感じ
H0048  00:04:29.22–00:04:29.94  足んないって感じ
C0053  00:04:30.78–00:04:31.50  大型犯罪
C0054  00:04:33.18–00:04:38.14  大型犯罪1回で大体まあ1500から2000個ぐらいになるイメージ
H0049  00:04:33.49–00:04:38.61  大型犯罪1回で、大体まあ1500から2000個ぐらい引くになるイメージ。
C0055  00:04:39.50–00:04:40.14  痛いえ
H0050  00:04:39.73–00:04:42.69  痛い。
C0056  00:04:41.58–00:04:42.30  あ痛い
C0057  00:04:46.30–00:04:48.22  申し訳なさを植えつけていく
H0051  00:04:46.69–00:04:48.77  申し訳なさを植え付けていく。
C0058  00:04:53.62–00:04:56.66  ハングレ犯罪ってさダイヤ1回で何個取れるの?
H0052  00:04:53.89–00:04:57.25  半グレ犯罪ってさ、ダイヤ1回で何個取れるの?
C0059  00:04:58.66–00:04:59.14  ハングレ?
H0053  00:04:58.77–00:04:59.41  ハングレ?
```

#### T00:05

```text
C0060  00:05:00.02–00:05:06.58  うんハングレは万能節度剤が多分10個ぐらい手に入るからダイヤ
H0054  00:05:00.05–00:05:00.61  うん。
H0055  00:05:02.03–00:05:05.71  アングレは万能接続剤が多分10個ぐらい手に入るから、
H0056  00:05:06.03–00:05:09.87  ま、ダイヤ、ダイヤカンさん500から1000分ぐらい手に入る。
C0061  00:05:06.98–00:05:12.10  ダイヤ換算500から1000個分ぐらい手に入るはあはあはあなるほどOKですこんにちは
H0057  00:05:10.19–00:05:11.47  はあはあはあ、なるほど。
H0058  00:05:11.55–00:05:12.11  こんにちは
C0062  00:05:14.58–00:05:19.54  あっミュートですよ多分あっすいません大
H0059  00:05:14.83–00:05:15.15  あ
H0060  00:05:16.27–00:05:18.51  ミュートですよ、多分多分。
H0061  00:05:18.59–00:05:20.75  あ、すいません、大丈夫ですか?
C0063  00:05:20.74–00:05:21.46  丈夫ですか?
H0062  00:05:20.91–00:05:21.95  大丈夫です。
H0063  00:05:22.11–00:05:24.99  こんなとこで1人に倒れてるんですか?
C0064  00:05:22.40–00:05:24.72  残り一人に倒れてるんですか。
C0065  00:05:24.96–00:05:25.44  そうなんです。
H0064  00:05:25.31–00:05:28.27  そうなんです、急に後ろからすごい衝撃があ
C0066  00:05:26.00–00:05:28.08  急に後ろからすごい衝撃が。
C0067  00:05:28.08–00:05:28.48  ああ。
H0065  00:05:28.59–00:05:28.67  あ
C0068  00:05:30.00–00:05:32.00  これはこの人が悪いです。
H0066  00:05:30.11–00:05:30.35  これは
H0067  00:05:30.89–00:05:32.17  この人が悪いです。
C0069  00:05:32.32–00:05:34.56  これはこの人が悪いのかも。
H0068  00:05:32.57–00:05:35.05  これはこの人が悪いのかも。
C0070  00:05:34.96–00:05:36.08  二割ぐらいは。
H0069  00:05:35.21–00:05:39.45  2割ぐらいはなんか後ろからものすごい衝撃波が走って
C0071  00:05:36.32–00:05:39.52  なんか後ろからものすごい衝撃波が走って。
C0072  00:05:41.28–00:05:42.48  なんか気づいたら倒れた。
H0070  00:05:41.37–00:05:46.89  なんか気づいたら倒れたあ、でもここ、ここで救急呼んでるから大丈夫ですよ。
C0073  00:05:42.56–00:05:42.72  あ。
C0074  00:05:43.44–00:05:46.40  あ、でもここ、ここで救急呼んでるから大丈夫ですよ。
C0075  00:05:46.96–00:05:47.27  うん。
H0071  00:05:47.05–00:05:47.37  うん。
C0076  00:05:49.44–00:05:50.48  ああ、ありがとうございます。
H0072  00:05:49.61–00:05:50.65  ああ、ありがとうございます。
C0077  00:05:50.72–00:05:52.40  安心安心横だから。
H0073  00:05:50.97–00:05:52.81  安心安心横だから。
C0078  00:05:53.36–00:05:53.60  うん。
H0074  00:05:53.45–00:05:53.77  うん。
C0079  00:05:53.60–00:05:55.19  こっちだったら多分。
H0075  00:05:53.93–00:05:56.57  こっちだったら多分見つかると思います。
C0080  00:05:55.20–00:05:56.32  疲れると思います。
C0081  00:05:56.88–00:05:57.76  ありがとうございます。
H0076  00:05:57.05–00:05:58.49  ありがとうございます、ありがとうございます。
C0082  00:05:57.76–00:05:58.32  ありがとうございます。
C0083  00:05:58.48–00:05:59.28  いえいえいえ、なんか。
H0077  00:05:58.57–00:05:59.61  いえいえいえなんか
```

#### T00:06

```text
C0084  00:06:00.40–00:06:04.72  あなたのあの車もだいぶ重症そうなので、多分今からあれですね、
H0078  00:06:00.72–00:06:03.76  あなたの、あの、車もだいぶ重症そうなので、
H0079  00:06:03.76–00:06:06.24  多分今からあれですね、車の病院に
C0085  00:06:04.72–00:06:05.92  車の病院に。
C0086  00:06:06.56–00:06:07.61  ああ、そうそう。
C0087  00:06:07.61–00:06:08.56  行くところですよね。
H0080  00:06:07.68–00:06:08.80  行くところですよね。
H0081  00:06:08.88–00:06:09.20  病院
C0088  00:06:09.76–00:06:11.28  お大事にしてください、車も。
H0082  00:06:09.92–00:06:11.44  を大事にしてください、車も。
H0083  00:06:11.52–00:06:12.08  ごめんなさい。
C0089  00:06:12.00–00:06:13.20  あ、全然大丈夫です。
H0084  00:06:12.16–00:06:14.40  あ、全然大丈夫です、大丈夫ですよ。
C0090  00:06:13.20–00:06:14.08  大丈夫ですよ。
C0091  00:06:14.08–00:06:14.80  さすがに。
H0085  00:06:14.48–00:06:15.12  さすがに
C0092  00:06:15.44–00:06:18.48  やっぱり自分の車に引かれたんですか。
H0086  00:06:15.76–00:06:18.80  やっぱり自分の車に惹かれたんですか?
C0093  00:06:19.04–00:06:24.24  いやいやいや、そんなことなんか後ろから急にものすごい力が働いて。
H0087  00:06:19.12–00:06:24.08  いやいやいや、そんなことなんか後ろから急にものすごい力が働いて
C0094  00:06:24.71–00:06:25.76  え、あの。
C0095  00:06:26.10–00:06:30.18  使ったの見たんだけど、なんかNPC会とか曖昧にして、
H0088  00:06:26.24–00:06:27.84  ぶつかったの見たんだけど、なんか
H0089  00:06:28.70–00:06:28.94  ピしか
H0090  00:06:29.66–00:06:33.66  曖昧にして、なんか一瞬消えてて、多分私じゃないかな
C0096  00:06:30.50–00:06:33.54  なんか一瞬消えてて、たぶん私じゃないかなって。
C0097  00:06:33.77–00:06:37.38  ああ、皆さん、そんなそうな気がするな、全然違う気がする。
H0091  00:06:34.70–00:06:36.14  そんなそうな気がするな。
H0092  00:06:36.22–00:06:37.74  全然違う気がする。
C0098  00:06:37.62–00:06:39.62  うん、全然違うと思います。
H0093  00:06:37.82–00:06:39.82  うん、全然違うと思います。
H0094  00:06:41.50–00:06:44.22  払います払あいやいやいや全然いいっすよ。
C0099  00:06:42.26–00:06:44.02  あ、いやいやいや、いいっすよ。
C0100  00:06:44.10–00:06:46.50  もう本当に治療代大丈夫です、大丈夫。
H0095  00:06:44.30–00:06:46.78  もう本当に治療代大丈夫です、大丈夫。
C0101  00:06:46.58–00:06:50.74  え、いやいや、でも、自分がやって、そこまで腐ってないんですよ、
H0096  00:06:46.86–00:06:50.94  ええでも自分がそこまで腐ってないんですよ、
C0102  00:06:50.74–00:06:51.30  さすがに。
H0097  00:06:50.94–00:06:51.42  さすがに。
C0103  00:06:51.38–00:06:54.10  ナースラさんは何をやってる方ですか?
H0098  00:06:51.66–00:06:53.42  ナーセラさんは何をや
H0099  00:06:53.42–00:06:54.46  ってる方ですか?
H0100  00:06:55.10–00:06:57.90  え、えっと、魔法のタクシーをやってます、
C0104  00:06:55.38–00:06:58.50  えっと、魔法のタクシーをやってます、真面目に。
H0101  00:06:57.90–00:06:58.54  真面目に。
C0105  00:06:58.79–00:07:01.82  タクシー、真面目なタクシー運転手に引かれたんだ、
H0102  00:06:59.24–00:07:02.68  タクシー真面目なタクシー運転手に引かれたんだこれ。
```

#### T00:07

```text
C0106  00:07:01.82–00:07:02.06  これ。
H0103  00:07:03.08–00:07:03.64  やばいやばい
C0107  00:07:04.38–00:07:04.86  次、次、次、
C0108  00:07:05.90–00:07:09.18  なんかタクシーいるんだったら、いつでも行けなくなる。
H0104  00:07:06.20–00:07:07.56  なんかタクシーいるんだって
H0105  00:07:09.16–00:07:10.20  次じゃあタクシー
C0109  00:07:09.18–00:07:12.94  次、じゃあ、タクシー欲しくなった時に、ちょっとその時、
H0106  00:07:10.92–00:07:13.48  欲しくなった時に、ちょっとその時あのお
C0110  00:07:12.94–00:07:13.18  あの、
C0111  00:07:14.38–00:07:15.90  お金安くしてください、じゃあ。
H0107  00:07:14.68–00:07:15.72  金安くしてください。
H0108  00:07:15.80–00:07:16.12  じゃあ
C0112  00:07:16.70–00:07:19.10  ああ、全然無料で大丈夫です。
H0109  00:07:17.40–00:07:19.24  全然無料で大丈夫です。
C0113  00:07:19.10–00:07:20.38  ありがとうございます。
H0110  00:07:19.40–00:07:20.60  ありがとうございます。
C0114  00:07:20.54–00:07:21.50  そうそうそうそう。
H0111  00:07:20.76–00:07:21.72  そうそうそう。
C0115  00:07:21.74–00:07:24.22  全然気にしないでください、タクシー、真面目なタクシー運転手さん、
H0112  00:07:21.80–00:07:22.92  全然気にしないでください。
H0113  00:07:23.00–00:07:23.32  タクシー。
H0114  00:07:23.40–00:07:25.32  真面目なタクシー運転手さん、頑張ってください。
C0116  00:07:24.22–00:07:26.14  頑張ってください、街のために。
H0115  00:07:25.40–00:07:26.60  街のために。
C0117  00:07:26.86–00:07:28.14  真面目が刺される。
H0116  00:07:27.08–00:07:28.60  真面目が刺される。
C0118  00:07:29.02–00:07:31.90  いや、刺してない、刺してない、真面目なタクシー運転手ですもんね。
H0117  00:07:29.36–00:07:30.08  でもさ、さしてない。
H0118  00:07:30.16–00:07:32.40  さして、真面目なタクシー運転手ですもんね。
H0119  00:07:33.04–00:07:33.92  そうですもんね。
C0119  00:07:33.74–00:07:34.38  そうだよね。
H0120  00:07:34.00–00:07:37.68  そうだよね、一生懸命走ってるだけ、え、あれタクシーってこと?
C0120  00:07:35.10–00:07:37.58  一生懸命走ってるだけで、え、あれタクシーってこと?
C0121  00:07:37.58–00:07:39.10  あの煙吹いてるやつは。
H0121  00:07:37.76–00:07:39.60  あの煙吹いてるやつは。
C0122  00:07:39.66–00:07:42.22  いえ、あれは犯罪、あ、あれはあの。
H0122  00:07:39.76–00:07:44.24  いえ、あれは犯罪、あれは、あの、え、個人用で、
C0123  00:07:42.30–00:07:44.30  え、個人用で、あの。
H0123  00:07:44.24–00:07:45.04  あの、犯罪
C0124  00:07:44.46–00:07:45.02  犯罪。
C0125  00:07:45.02–00:07:47.10  ちゃんと、そ、ソリでやってますので。
H0124  00:07:45.28–00:07:49.28  ちゃんとソリでやってますので、あ、ソリでやってるんだ。
C0126  00:07:47.42–00:07:48.94  あ、ソリでやってるんだ。
C0127  00:07:49.18–00:07:49.98  うんうんうん。
H0125  00:07:49.36–00:07:52.40  うんうんうんご利用くださいませお客様。
C0128  00:07:49.98–00:07:51.90  ご利用くださいませ、お客様。
C0129  00:07:52.30–00:07:52.94  わかりました。
H0126  00:07:52.48–00:07:53.28  わかりました。
C0130  00:07:53.18–00:07:55.66  空飛びたくなったら、呼びます。
H0127  00:07:53.36–00:07:54.64  空飛びたくなったら
H0128  00:07:55.28–00:07:56.08  呼びます。
H0129  00:07:57.04–00:07:58.08  ありがとうございます
C0131  00:07:58.62–00:07:59.82  ありがとうございます。
H0130  00:07:59.02–00:08:00.06  ありがとうございます。
```

#### T00:08

```text
C0132  00:08:00.06–00:08:01.18  頑張ってください。
H0131  00:08:00.38–00:08:04.30  頑張ってください、全然大丈夫ですよ、ここに置いといてくれたら。
C0133  00:08:01.42–00:08:02.22  全然大丈夫ですよ。
C0134  00:08:02.22–00:08:03.74  ここに置いといてくれたら。
C0135  00:08:04.46–00:08:07.34  えっと家言うとさすがに治療代は払います
H0132  00:08:04.62–00:08:07.50  えっと、いえ、さすがに治療代は払います。
C0136  00:08:07.58–00:08:11.18  えっ治療代大丈夫ですよお金はあるから大丈夫ですよほんとに
H0133  00:08:07.66–00:08:11.02  え、治療大丈夫ですよ、お金はあるから大丈夫ですよ、
H0134  00:08:11.02–00:08:11.50  本当に。
C0137  00:08:11.42–00:08:14.94  うちもね今考えてみれば道路のど真ん中走ってたんで
H0135  00:08:11.58–00:08:15.42  うちもね、今考えてみれば、道路のど真ん中走ってたんで、
C0138  00:08:15.98–00:08:19.10  自分のこと車だと思ってた説があります
H0136  00:08:16.22–00:08:19.26  自分のこと車だと思ってた説があります。
C0139  00:08:23.10–00:08:23.66  うんうん
H0137  00:08:23.26–00:08:23.66  うんうん
C0140  00:08:24.94–00:08:29.58  そうこっちにも悪いところがそう危ないんですよ
H0138  00:08:25.10–00:08:27.74  そう、こっちにも悪いところが。
H0139  00:08:28.08–00:08:30.08  そう、危ないんですよ。
C0141  00:08:31.26–00:08:36.14  そうですよだからこっちも悪いとこあったからもう全然
H0140  00:08:31.52–00:08:32.40  そうですよ。
H0141  00:08:32.88–00:08:36.48  そうだからこっちも悪いとこあったから、もう全然。
C0142  00:08:37.20–00:08:43.68  掃除して自分だけ悪いわけではないけど28ぐらいやら
H0142  00:08:38.64–00:08:41.92  自分だけ悪く悪いわけではないけど。
H0143  00:08:42.00–00:08:43.44  その28ぐらい。
H0144  00:08:43.52–00:08:43.68  ありがとう
C0143  00:08:44.40–00:08:49.36  せてください残りは全部分かりましたじゃあ心残りがなくなるのであれば、
H0145  00:08:44.72–00:08:44.88  ございます
H0146  00:08:47.28–00:08:52.48  じゃあ心残りがなくなるのであれば、でもお医者さんがガチで来なくて。
C0144  00:08:49.44–00:08:51.92  でも、お医者さんがガチで来なくて
C0145  00:08:55.92–00:08:58.64  あっ来た来た来た来た来たよかったよかったよかった
H0147  00:08:56.00–00:08:57.44  あ、来た来た来た来た来た。
H0148  00:08:57.68–00:08:58.88  よかったよかったよかった。
```

#### T00:09

```text
C0146  00:09:01.04–00:09:03.52  ここですここです
H0149  00:09:01.39–00:09:02.67  ここです。
H0150  00:09:03.31–00:09:04.51  ここです。
C0147  00:09:04.96–00:09:05.52  ここです
H0151  00:09:05.15–00:09:06.27  ここですここに
C0148  00:09:09.84–00:09:12.16  この人が勝手に倒れてました
H0152  00:09:10.11–00:09:12.67  この人が勝手に倒れてました。
C0149  00:09:12.80–00:09:18.08  私はあれ話が全然違うなありがとうQちゃん
H0153  00:09:12.99–00:09:16.43  私はえあれ、話が全然違うな。
H0154  00:09:16.51–00:09:18.43  ありがとう、qちゃん。
C0150  00:09:19.28–00:09:22.40  この光だと請求そっちに行っちゃうんですよ
H0155  00:09:19.47–00:09:22.43  この光だと請求そっちに行っちゃうんですよ
C0151  00:09:22.88–00:09:27.28  あっ全然ほんとだ全然大丈夫です大丈夫ですどうしようどうしよう
H0156  00:09:23.07–00:09:24.67  あ、全然本当だ。
H0157  00:09:24.75–00:09:26.59  全然大丈夫です大丈夫です。
C0152  00:09:28.40–00:09:33.20  あらあらあらあら大丈夫てかメカニックに取りに行くとこだったじゃあ請
H0158  00:09:28.51–00:09:29.47  あらあるあるある。
H0159  00:09:29.55–00:09:31.63  大丈夫てか、あの、メカニックに取りに行くとかも
H0160  00:09:33.87–00:09:37.39  請求そっちにやっぱ行っちゃったんだあ、全然あ、
C0153  00:09:34.00–00:09:38.00  求そっちにやっぱ行っちゃったねあっ全然あっじゃあその
H0161  00:09:37.63–00:09:42.59  じゃあ、その俺、俺にお詫びに、あの、メカニックまで送ってってくれないですか?
C0154  00:09:38.56–00:09:42.24  お礼におわびにメカニックまで送ってってくれないですか?
H0162  00:09:42.67–00:09:44.75  あ、いいちゃん、マジありがとね。
C0155  00:09:43.02–00:09:44.22  キュウちゃんマジありがとね
H0163  00:09:45.55–00:09:46.35  ありがとう。
C0156  00:09:46.38–00:09:51.50  この車もだってね、メカニック行って治療しないと今すぐ倒れちゃいそう。
H0164  00:09:46.51–00:09:49.95  この車もだってね、メカニック行って治療しないと、
H0165  00:09:50.27–00:09:52.03  今すぐ倒れちゃいそう。
C0157  00:09:52.38–00:09:54.14  メカニックまでお願いします
H0166  00:09:52.67–00:09:54.43  メカニックまでお願いします。
C0158  00:09:55.26–00:09:56.94  ありがとねキュウちゃんバイバイ
H0167  00:09:55.39–00:09:56.99  ありがとうね、きゅうちゃんバイバイ。
C0159  00:09:58.78–00:09:59.66  おお木が
H0168  00:09:59.21–00:10:01.37  おお、木がこれじゃなくて
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 00:10–00:20

[00:10](#t0010) · [00:11](#t0011) · [00:12](#t0012) · [00:13](#t0013) · [00:14](#t0014) · [00:15](#t0015) · [00:16](#t0016) · [00:17](#t0017) · [00:18](#t0018) · [00:19](#t0019)

#### T00:10

```text
C0160  00:10:01.50–00:10:02.14  うんうん
H0169  00:10:03.85–00:10:06.65  無料にしますねをありがとうございます。
C0161  00:10:05.10–00:10:06.46  おっありがとうございます。
C0162  00:10:06.46–00:10:07.66  期待しておきます
H0170  00:10:06.73–00:10:08.01  期待しておきます。
C0163  00:10:12.14–00:10:14.94  ああすごいすごいすごい。
H0171  00:10:12.17–00:10:13.85  ああ、すごいすごいすごい。
C0164  00:10:15.74–00:10:18.82  うまい日本語上手ですね。
H0172  00:10:16.01–00:10:16.57  うまい。
H0173  00:10:17.05–00:10:17.61  日本語
H0174  00:10:18.41–00:10:19.45  上手ですね。
C0165  00:10:22.98–00:10:25.38  運転より日本語の方が上手かも。
H0175  00:10:23.13–00:10:25.93  運転より日本語の方が上手かも。
C0166  00:10:29.22–00:10:30.02  ありがとうございました。
H0176  00:10:29.43–00:10:30.63  ありがとうございました。
C0167  00:10:30.02–00:10:32.98  また空飛びたくなったらお願いします。
H0177  00:10:30.79–00:10:33.27  また空飛びたくなったらお願いします。
H0178  00:10:37.43–00:10:39.19  そう、ソリも怖えよ。
C0168  00:10:37.46–00:10:38.50  ソリも怖えよ。
C0169  00:10:41.38–00:10:41.70  は?
H0179  00:10:41.75–00:10:42.07  は?
C0170  00:10:42.17–00:10:43.30  これ押さないといけないですよね。
H0180  00:10:42.23–00:10:43.51  これ押さないといけないやつだよね。
H0181  00:10:43.59–00:10:45.99  え、これうち最後何の犯罪使った?
C0171  00:10:43.62–00:10:45.46  これうち最後何の犯罪使った?
C0172  00:10:48.54–00:10:49.58  どうやって押すんだっけ?
H0182  00:10:48.71–00:10:50.07  どうやって押すんだっけ?
C0173  00:10:51.74–00:10:53.26  車両を押すってできないの?
H0183  00:10:51.99–00:10:53.51  車両を押すってできないの?
C0174  00:10:53.34–00:10:54.78  車両オプションではない。
H0184  00:10:53.59–00:10:55.19  車両オプションではない。
C0175  00:10:55.10–00:10:58.54  車両ダメージチェックダメージチェックじゃないんだけど。
H0185  00:10:55.27–00:10:55.91  車両。
H0186  00:10:56.43–00:10:57.23  ダメージチェック。
H0187  00:10:57.31–00:10:59.15  ダメージチェックじゃないんだけど。
C0176  00:10:59.26–00:11:00.78  え、ダメージチェックってできんだ。
H0188  00:10:59.31–00:11:00.99  え、ダメージチェックってできんだ。
```

#### T00:11

```text
C0177  00:11:00.78–00:11:01.90  メカニックみたい。
H0189  00:11:01.07–00:11:02.03  メカニックみたい
C0178  00:11:05.66–00:11:07.18  なんかほんとちょっとあ動く。
H0190  00:11:05.71–00:11:07.79  なんか本当ちょっと、あ、動く。
C0179  00:11:10.14–00:11:10.86  死んだ。
H0191  00:11:10.67–00:11:11.39  死んだ。
C0180  00:11:18.70–00:11:20.38  車の押し方がわからない。
H0192  00:11:18.91–00:11:20.91  車の仕方が分からない。
C0181  00:11:21.62–00:11:22.34  一般か?
H0193  00:11:21.87–00:11:22.91  一般か?
C0182  00:11:23.62–00:11:24.10  違うな。
H0194  00:11:23.79–00:11:24.19  違うな。
C0183  00:11:28.18–00:11:29.46  あ、後ろに下がれる。
H0195  00:11:28.33–00:11:29.69  あ、後ろに下がれる。
C0184  00:11:29.46–00:11:30.26  ちょっと動く。
H0196  00:11:29.77–00:11:32.81  ちょっと動く、頑張れ、メカニックまで止まったー
C0185  00:11:30.26–00:11:30.82  頑張れ。
C0186  00:11:30.82–00:11:32.18  メカニックまで止まった。
C0187  00:11:36.42–00:11:38.42  篠宮どうやって車って押すの?
H0197  00:11:36.57–00:11:38.73  しのみはどうやって車って押すの?
C0188  00:11:38.66–00:11:39.86  あ、行けた行けた行けた。
H0198  00:11:38.81–00:11:40.01  あ、行けた行けた、行けた。
C0189  00:11:39.86–00:11:41.62  篠宮修理してくれ。
H0199  00:11:40.09–00:11:43.85  篠宮修理してくれ、もうこいつはこれ以上動けない。
C0190  00:11:41.62–00:11:43.38  もうこいつはこれ以上動けない。
C0191  00:11:47.46–00:11:47.94  あ、動いた。
H0200  00:11:47.53–00:11:48.57  あ、動いた。
C0192  00:11:49.46–00:11:50.02  死んだわ。
H0201  00:11:49.69–00:11:50.17  死んだわ。
C0193  00:11:50.02–00:11:51.06  もうこの車。
H0202  00:11:50.25–00:11:51.13  もうこの車
C0194  00:11:51.70–00:11:52.81  修理お願いします。
H0203  00:11:51.93–00:11:53.29  終了お願いします。
C0195  00:11:55.42–00:12:00.22  燃料が切れてんのかなもしかしていや普通にあのダメージがやばいそう節々
H0204  00:11:55.46–00:11:57.62  え、燃料が切れてんのかな、もしかして。
H0205  00:11:57.70–00:11:59.54  いや、普通にあのダメージがやばい。
H0206  00:11:59.54–00:12:00.50  そう、節々
```

#### T00:12

```text
C0196  00:12:01.42–00:12:02.94  全体的にいってる体が
H0207  00:12:01.54–00:12:03.54  全体的に行ってる体が。
C0197  00:12:04.70–00:12:06.86  おはようおはよう
H0208  00:12:04.82–00:12:05.94  オロハちゃん、おはよう。
H0209  00:12:06.02–00:12:07.06  おはよう。
C0198  00:12:07.98–00:12:11.90  先輩誕生日おめでとうありがとうもう結構前やけど
H0210  00:12:08.02–00:12:10.10  女性先輩、誕生日おめでとう。
H0211  00:12:10.26–00:12:12.10  ありがとう、もう結構前やけど。
C0199  00:12:13.02–00:12:15.98  そうだよおめでとうありがとうございます
H0212  00:12:13.22–00:12:14.10  そうだよ。
H0213  00:12:14.42–00:12:15.22  おめでとう。
H0214  00:12:15.30–00:12:15.94  ありがとうございます。
H0215  00:12:16.26–00:12:17.54  ずっと言えてなかった。
C0200  00:12:17.98–00:12:18.94  うれしいありがとう
H0216  00:12:18.18–00:12:19.46  嬉しい、ありがとう。
C0201  00:12:20.54–00:12:20.62  はい
C0202  00:12:23.02–00:12:24.62  飯も買いに行くかついでに
H0217  00:12:23.14–00:12:25.06  飯も買いに行くかつだよね。
C0203  00:12:26.96–00:12:28.80  すごいパカパカパカパカしちゃって。
H0218  00:12:27.28–00:12:29.28  すごいパカパカパカパカしちゃって。
C0204  00:12:33.28–00:12:34.40  いや、助かります。
H0219  00:12:33.44–00:12:36.32  いやあ助かります、ありがとうございます。
C0205  00:12:34.40–00:12:35.76  ありがとうございます。
C0206  00:12:36.80–00:12:37.60  やっぱりそうだわ。
C0207  00:12:38.00–00:12:38.64  はい。
H0220  00:12:38.24–00:12:38.56  はーい
C0208  00:12:43.20–00:12:44.24  あ、名前か。
H0221  00:12:43.36–00:12:44.88  あ、名前か。
C0209  00:12:47.12–00:12:48.96  やっぱ今日メカニック少ないんだね。
H0222  00:12:47.28–00:12:49.44  やっぱ今日メカニック少ないんだね。
C0210  00:12:49.92–00:12:50.80  あ、そうなんだ。
C0211  00:12:50.80–00:12:51.12  今日。
H0223  00:12:50.88–00:12:51.36  今ね
C0212  00:12:52.00–00:12:53.04  五人いるよ。
H0224  00:12:52.16–00:12:53.52  5人いるよ。
C0213  00:12:54.64–00:12:55.84  言うて五人でしょう。
H0225  00:12:54.80–00:12:55.76  言うて5人でしょ?
C0214  00:12:56.58–00:13:00.34  うんなかなかハードだねハードか
H0226  00:12:56.97–00:12:57.29  うんな
H0227  00:12:57.93–00:12:59.45  かなかハードだね。
H0228  00:12:59.93–00:13:00.89  ハードか。
```

#### T00:13

```text
C0215  00:13:01.62–00:13:03.70  でも5人いれば安泰よ回る?
H0229  00:13:01.69–00:13:03.37  でも5人いれば安泰よ。
H0230  00:13:03.45–00:13:04.01  回る?
C0216  00:13:04.34–00:13:04.74  うん
H0231  00:13:04.49–00:13:05.21  うん。
C0217  00:13:06.74–00:13:07.86  きたタンタンさん
H0232  00:13:06.97–00:13:08.57  来たタンタンさん。
H0233  00:13:09.05–00:13:10.09  来たこのステッカー
C0218  00:13:09.06–00:13:11.38  きたこのステッカーマジかっこいい
H0234  00:13:10.73–00:13:11.77  マジかっこいい。
C0219  00:13:14.10–00:13:14.82  成功してます
H0235  00:13:14.33–00:13:14.97  成功してます
C0220  00:13:18.58–00:13:24.82  おっ一ノ瀬やんボドカさんやん危ねえ危ねえさっき治療してもらったばっかなんで危ねえよ
H0236  00:13:18.73–00:13:20.97  お、一のせやん。
H0237  00:13:21.05–00:13:22.65  おどかさんやん危ねえ危ねえ。
H0238  00:13:22.73–00:13:25.13  さっき治療してもらったばっかなんで危ねえよ。
C0221  00:13:25.62–00:13:28.82  危ねえ危ねえ何やってんのボドカさん
H0239  00:13:25.90–00:13:26.94  危ねえ危ねえ。
H0240  00:13:27.02–00:13:29.26  危ない危ない何やってんのぼとかさん。
C0222  00:13:30.02–00:13:37.06  今あの客船失敗して帰ってきたあっそれはお疲れさまです
H0241  00:13:30.22–00:13:31.34  今、あの
H0242  00:13:31.98–00:13:32.62  100戦
H0243  00:13:33.26–00:13:34.70  失敗して帰ってきた。
H0244  00:13:35.02–00:13:35.34  あ、
H0245  00:13:35.98–00:13:37.50  それはお疲れ様です。
C0223  00:13:39.78–00:13:40.66  強かった警察。
H0246  00:13:39.90–00:13:41.18  強かった警察。
C0224  00:13:41.62–00:13:42.50  警察強かったよ。
H0247  00:13:41.66–00:13:43.02  警察強かったよ。
C0225  00:13:44.66–00:13:47.94  やっぱみんなもう動きが洗練されてる
H0248  00:13:44.86–00:13:48.30  やっぱみんな、あ、もう動きが洗練されてる。
C0226  00:13:48.18–00:13:51.94  分かるそう後半にかけてどんどん洗練されてってマジ強いからも。
H0249  00:13:48.38–00:13:51.34  よかる、そう、後半にかけてどんどん洗練されてって、
H0250  00:13:51.34–00:13:52.62  マジ強いからもう。
C0227  00:13:53.14–00:13:53.86  やばいよマジで。
H0251  00:13:53.26–00:13:53.90  やばいよ、マジで。
C0228  00:13:54.02–00:13:57.46  俺別に売ってるだけやけど何かみんな定点グルで死んでった
H0252  00:13:54.29–00:13:58.05  俺別に売ってるだけやけど、なんかみんな定点グルで死んでった。
C0229  00:13:57.94–00:14:02.56  あはいはいはいはいはい最強部屋とかねそうそう、
H0253  00:13:58.21–00:14:02.05  ああ、はいはいはいはいはいはい、最強部屋とかね。
```

#### T00:14

```text
H0254  00:14:02.29–00:14:04.45  そうそう、覚えないと定点、俺も。
C0230  00:14:02.56–00:14:03.52  覚えないと定点。
C0231  00:14:03.52–00:14:03.84  俺も。
C0232  00:14:05.12–00:14:08.40  確かにやったら昔定点ぐらいの勉強だね。
H0255  00:14:05.25–00:14:07.81  確かにやったら昔天グレの勉強。
H0256  00:14:07.89–00:14:08.69  じゃあね。
C0233  00:14:19.20–00:14:20.64  違うご飯買いに行こうと思ったんだ。
H0257  00:14:19.41–00:14:21.33  違う、ご飯買いに行こうと思ったんだ。
C0234  00:14:21.68–00:14:23.20  どこがやってるかな?
H0258  00:14:21.97–00:14:23.81  どこがやってるかな。
C0235  00:14:25.84–00:14:26.56  ここ行ってみるか?
H0259  00:14:26.05–00:14:27.41  ここ行ってみるか。
C0236  00:14:27.84–00:14:28.64  なんか近いな。
H0260  00:14:27.97–00:14:28.93  なんか近いな。
C0237  00:14:28.72–00:14:29.68  近いとこにあるな。
H0261  00:14:29.01–00:14:30.69  近いとこにあるな、1個。
C0238  00:14:29.68–00:14:30.00  1個。
C0239  00:14:49.52–00:14:50.16  あ、ここだ。
H0262  00:14:49.57–00:14:50.77  あ、ここだ。
C0240  00:14:52.96–00:14:53.92  ドーナツ屋さん?
H0263  00:14:53.25–00:14:54.45  ドーナツ屋さん?
C0241  00:14:54.32–00:14:55.76  リングドーナツ書いてある。
H0264  00:14:54.53–00:14:56.29  リングドーナツ書いてある。
C0242  00:14:57.20–00:14:58.08  こんにちは。
H0265  00:14:57.56–00:14:58.52  こんにちは。
C0243  00:14:58.40–00:14:59.12  こんにちは。
H0266  00:14:58.68–00:14:59.88  こんにちは。
C0244  00:14:59.68–00:15:00.48  いらっしゃいませ。
H0267  00:14:59.96–00:15:01.16  いらっしゃいませ。
```

#### T00:15

```text
C0245  00:15:01.36–00:15:02.80  ご飯買ってもいいですか?
H0268  00:15:01.64–00:15:03.08  ご飯買ってもいいですか?
C0246  00:15:02.96–00:15:04.00  はい、もちろんですよ。
H0269  00:15:03.16–00:15:05.24  はい、もちろんですよ、何入れますか?
C0247  00:15:04.00–00:15:04.80  何入れますか?
C0248  00:15:05.52–00:15:06.80  メニューどこにあるんだ?
H0270  00:15:05.72–00:15:06.92  メニューどこにあるんだ?
C0249  00:15:06.88–00:15:07.44  あ、ここか。
H0271  00:15:07.00–00:15:07.56  あ、ここか。
C0250  00:15:07.52–00:15:08.40  ここにあって。
H0272  00:15:07.72–00:15:09.48  ここにあって、県
C0251  00:15:09.13–00:15:10.64  ケンキのガツガツドーナツです。
H0273  00:15:09.48–00:15:11.16  気のガツガツドーナツです。
C0252  00:15:11.28–00:15:13.28  あ、これケンキさんのお店なんですか?
H0274  00:15:11.32–00:15:17.16  あ、これ研究さんのお店なんですかもなんかスタさんに二重センサーもうあれですか、
C0253  00:15:13.28–00:15:15.20  なんかスタさんに二重線さらに。
C0254  00:15:15.60–00:15:16.88  もう、あれですか?
C0255  00:15:16.88–00:15:19.20  前の店長はもういなくなったんですか?
H0275  00:15:17.16–00:15:19.56  前の店長はもういなくなったんですか?
C0256  00:15:19.84–00:15:23.20  あ、そう、前の店長今いなくて、最近入ってないんで。
H0276  00:15:19.88–00:15:21.48  あ、そう、前の店長今いなく
H0277  00:15:21.48–00:15:23.24  て、最近入ってないんで。
C0257  00:15:23.20–00:15:24.80  あ、もういらないかみたいなね。
H0278  00:15:23.32–00:15:24.68  あ、もういらないかみたいな。
C0258  00:15:25.20–00:15:25.44  そうですね。
H0279  00:15:25.38–00:15:26.34  そうですね、フランチャイズ
C0259  00:15:25.44–00:15:27.76  フランチャイズとしてちょっと買収されましたね。
H0280  00:15:26.98–00:15:28.18  買収されましたね。
C0260  00:15:28.08–00:15:29.04  あ、なるほどね。
H0281  00:15:28.26–00:15:33.94  あ、なるほどねあとご飯と飲み物、どっちも回復するやつあります?
C0261  00:15:29.44–00:15:33.52  あと、ご飯と飲み物、どっちも回復するやつあります?
C0262  00:15:33.92–00:15:34.40  ありますよ。
H0282  00:15:34.10–00:15:36.10  ありますよ、両方回復のモフィになります。
C0263  00:15:34.40–00:15:35.92  両方回復のマフィンになります。
H0283  00:15:36.18–00:15:38.50  どっちも回復20個と、ストレス
C0264  00:15:36.34–00:15:40.50  回復20個とストレス回復するやつも20個ください。
H0284  00:15:38.82–00:15:40.82  回復するやつも20個ください。
C0265  00:15:40.90–00:15:41.54  はい、了解です。
H0285  00:15:40.90–00:15:41.70  はい、了解です。
C0266  00:15:41.86–00:15:42.50  ありがとうございます。
H0286  00:15:42.10–00:15:42.50  ありがとうございます
C0267  00:15:44.26–00:15:50.58  店員さんみたいになってんだろ今日バイトバイトタイムにしてくれるのあっ本来違うんだ。
H0287  00:15:44.42–00:15:47.06  店員さんみたいになってんだろ今日バイト
H0288  00:15:47.70–00:15:51.06  バイトタイムしてくれるんだあ、本来違うんだ。
C0268  00:15:51.22–00:15:52.50  全然スーパーの店員さん。
H0289  00:15:51.38–00:15:53.06  全然スーパーの店員さん。
C0269  00:15:55.22–00:16:00.42  全然スーパーの店員さん割れちゃったかわいいなこのお店初めて見たかも。
H0290  00:15:55.30–00:15:56.10  全然スーパーの。
H0291  00:15:56.72–00:15:57.68  割れちゃった。
H0292  00:15:58.32–00:16:00.96  可愛いなこのお店、初めて見たかも。
```

#### T00:16

```text
C0270  00:16:00.42–00:16:01.22  うん。
H0293  00:16:01.04–00:16:03.92  うん、初めて来てくれたかもす確かに。
C0271  00:16:01.38–00:16:03.46  初めて来てくれたかもっす確かに。
C0272  00:16:03.94–00:16:08.34  そうなんですよ飲食店何個かお店自体はGTAで見てるけど、
H0294  00:16:04.08–00:16:08.56  そうなんですよ、飲食店何個か、お店自体はgta で見てるけど、
C0273  00:16:08.34–00:16:11.96  この形初めて見ましたしかもちょっと狭めなんですよ。
H0295  00:16:08.56–00:16:10.16  この形初めて見ました。
H0296  00:16:10.80–00:16:15.68  しかも、ちょっと狭めなんですよね、テイクアウト専門でやっちゃちっちゃいのが可愛い。
C0274  00:16:11.96–00:16:13.96  テイクアウト専門でやってる。
C0275  00:16:13.96–00:16:15.32  ちっちゃいのがかわいい。
C0276  00:16:15.80–00:16:16.68  そうですよね。
H0297  00:16:16.00–00:16:16.40  そうですよね
C0277  00:16:17.32–00:16:22.04  で、なんかみんな休憩したりとか、こうしたいみたいなのあったりするんで、
H0298  00:16:17.52–00:16:22.16  なんかみんな休憩したりとか、こうしたいみたいなのあったりするんで
C0278  00:16:23.16–00:16:26.44  なんかちょっともうちょっと広くてもよかったねみたいなのがあって。
H0299  00:16:23.28–00:16:24.40  なんかちょっともうちょっと
H0300  00:16:24.74–00:16:26.50  ちょっと広くても良かったねみたいなの
C0279  00:16:26.44–00:16:29.16  ああ、もうそれは全オーナーが悪いですわ。
H0301  00:16:27.22–00:16:29.86  それは全オーナーが悪いですわ。
C0280  00:16:30.84–00:16:31.56  スタンビさんが。
H0302  00:16:31.14–00:16:32.34  スタンリーさんが。
C0281  00:16:33.16–00:16:34.76  はい、じゃあ、請求と送りました。
H0303  00:16:33.30–00:16:35.30  はい、女性キュートと送りました。
C0282  00:16:35.08–00:16:37.00  ありがとうございます。
H0304  00:16:35.46–00:16:37.06  ありがとうございます。
C0283  00:16:37.00–00:16:38.28  またお願いします。
H0305  00:16:37.22–00:16:38.66  またお願いします。
C0284  00:16:38.28–00:16:39.72  ぜひ遊びに来てください。
C0285  00:16:40.28–00:16:41.16  ありがとうございました。
H0306  00:16:40.42–00:16:41.86  はい、ありがとうございました。
C0286  00:16:41.40–00:16:42.44  ありがとうございました。
H0307  00:16:46.02–00:16:47.86  ね、おしゃれで可愛いね。
C0287  00:16:46.11–00:16:47.32  ね、おしゃれで可愛いね。
C0288  00:16:48.76–00:16:50.12  結構ちっちゃいの好きやけどな。
H0308  00:16:48.98–00:16:50.66  結構ちっちゃいの好きやけどな。
C0289  00:16:51.80–00:16:53.56  見た目がか忘れちゃった。
H0309  00:16:51.94–00:16:53.94  見た目がか忘れちゃった。
C0290  00:16:54.84–00:16:55.24  覚えた。
C0291  00:16:57.16–00:16:57.56  それでね。
H0310  00:16:57.47–00:16:59.47  ついでにガソリンに入れてくか。
C0292  00:16:57.56–00:16:58.84  ガソリン入れてくか?
```

#### T00:17

```text
C0293  00:17:01.16–00:17:02.20  ここまで来たし。
H0311  00:17:01.39–00:17:02.75  ここまで来たし。
C0294  00:17:12.76–00:17:14.92  あ、確かにレン君のとこも良かったね。
H0312  00:17:12.83–00:17:15.15  あ、確かにレン君のとこも良かったね。
C0295  00:17:15.08–00:17:16.76  あ、意外と今回。
H0313  00:17:15.23–00:17:17.07  あ、意外と今回、
C0296  00:17:18.74–00:17:20.50  見に行ってるかもな飲食店
H0314  00:17:18.99–00:17:20.03  見に行ってるかもな。
H0315  00:17:20.11–00:17:20.75  飲食店
C0297  00:17:22.90–00:17:23.86  なんだかんだ
H0316  00:17:23.15–00:17:24.35  なんだかんだ。
C0298  00:17:26.26–00:17:29.86  上んとこ見に行ったでしょレン君のレン君のとこここだっけ?
H0317  00:17:26.65–00:17:29.93  上んとこ見に行ったでしょレン君のこれ君どこだっけ?
C0299  00:17:29.86–00:17:32.34  あでもなんかいっぱいあるな思ったより
H0318  00:17:30.01–00:17:31.69  あ、でもなんかいっぱいあるな。
H0319  00:17:31.77–00:17:32.49  思ったより
H0320  00:17:33.29–00:17:34.25  で、ここ見たでしょ。
C0300  00:17:33.30–00:17:38.42  でここ見たでしょ今日でここ見たでしょでここも見たで海沿い見た
H0321  00:17:34.33–00:17:37.21  今日で、ここ見たでしょうで、ここも見た。
H0322  00:17:37.29–00:17:38.49  で、海沿い見た
C0301  00:17:39.70–00:17:40.74  でも結構いっぱいあるな
H0323  00:17:39.77–00:17:41.45  でも、結構いっぱいあるな。
C0302  00:17:47.98–00:17:48.70  全部は行ってない。
H0324  00:17:48.17–00:17:48.81  全部は行ってない。
C0303  00:17:48.70–00:17:49.98  まあ確かにせっかくだから
H0325  00:17:48.89–00:17:50.57  まあ確かに、せっかくだから、
C0304  00:17:51.18–00:17:54.30  次またご飯買いに行く時行ってないとこ行くか。
H0326  00:17:51.37–00:17:54.49  次またご飯買いに行く時、行ってないとこ行くか。
C0305  00:17:58.06–00:17:59.42  みんな何してるの?
H0327  00:17:58.31–00:17:59.91  みんな何してるの?
C0306  00:17:59.98–00:18:01.26  今暇になった。
```

#### T00:18

```text
H0328  00:18:00.23–00:18:01.67  今暇になった。
C0307  00:18:01.74–00:18:02.70  金属練ってるよ。
H0329  00:18:01.99–00:18:03.27  金属練ってるよ。
C0308  00:18:05.26–00:18:06.70  金属人手までいます?
H0330  00:18:05.51–00:18:07.35  金属人でもいます?
C0309  00:18:07.58–00:18:10.06  いやでもこれ足りもう終わりそうだなでも言っても。
H0331  00:18:07.67–00:18:09.51  いやでもこれ足りもう終わりそうだな。
H0332  00:18:09.59–00:18:10.71  でも言っても。
C0310  00:18:12.38–00:18:12.78  OK。
H0333  00:18:12.47–00:18:12.95  オッケー
C0311  00:18:15.10–00:18:15.34  え?
H0334  00:18:15.19–00:18:15.27  え
C0312  00:18:19.14–00:18:20.82  じゃあおとなしく筋トレいきます
H0335  00:18:19.19–00:18:21.03  じゃあ大人しく筋トレ行きます。
C0313  00:18:21.70–00:18:25.94  9時40メイクだからもうちょっとしたらもう現地の下見とか行く?
H0336  00:18:21.91–00:18:25.99  9時40メイクだから、もうちょっとしたらもう現地の下見とか行く?
C0314  00:18:28.18–00:18:28.50  あり
H0337  00:18:28.44–00:18:28.76  あ
C0315  00:18:29.86–00:18:32.82  1時間20分後だからまあちょうどこのあといいんじゃない?
H0338  00:18:30.04–00:18:33.24  1時間20分後だから、まあ、うん、ちょうどこの後いいんじゃない?
C0316  00:18:33.22–00:18:37.70  じゃあ寝てる人たちが終わったらいきますかいいと思います
H0339  00:18:33.32–00:18:35.32  じゃ練ってる人たちが終わったら
H0340  00:18:35.96–00:18:37.08  行きますか。
H0341  00:18:37.24–00:18:38.20  いいと思います。
C0317  00:18:38.50–00:18:41.86  じゃあそれまで筋トレしていきますはい了解です
H0342  00:18:38.52–00:18:40.52  じゃあそれまで筋トレしてきます。
H0343  00:18:41.16–00:18:41.64  はい、了解
C0318  00:18:44.50–00:18:46.26  ギミック誰がやる?
H0344  00:18:44.68–00:18:46.60  ギミック誰がやる?
C0319  00:18:49.80–00:18:53.64  筋トレを甘く見てた節が正直ある。
H0345  00:18:50.12–00:18:52.36  筋トレを甘く見てた節が
H0346  00:18:53.00–00:18:53.80  正直ある。
C0320  00:18:53.64–00:18:55.40  僕はギミックできますよ。
H0347  00:18:54.77–00:18:55.73  できますよ。
C0321  00:18:55.72–00:18:56.20  そうだよね。
H0348  00:18:55.89–00:18:56.69  そうだよね。
C0322  00:18:56.92–00:18:58.28  私もできますよ。
H0349  00:18:57.01–00:18:58.53  私もできますよ。
C0323  00:18:59.24–00:19:01.00  どっちが上なのこれ。
H0350  00:18:59.49–00:19:01.57  どっちが上なのこれ。
```

#### T00:19

```text
C0324  00:19:03.00–00:19:04.52  僕はどっちでもいいですよ。
H0351  00:19:03.17–00:19:04.53  僕はどっちでもいいですよ。
C0325  00:19:04.60–00:19:07.00  でも気づいた筋トレめっちゃ大事なんじゃないか。
H0352  00:19:04.69–00:19:07.17  でも気づいた筋トレめっちゃ大事なんじゃないか。
C0326  00:19:07.16–00:19:08.84  勝負ってなると負けませんよ。
H0353  00:19:07.33–00:19:09.17  勝負ってなると負けませんよ。
C0327  00:19:09.32–00:19:10.04  ライツアウ
H0354  00:19:09.49–00:19:10.61  ライツアウト。
C0328  00:19:11.40–00:19:11.56  ト。
C0329  00:19:11.56–00:19:14.28  ごめんライツアウトに関してもはるちゃんも私もできる。
H0355  00:19:11.73–00:19:14.77  ごめん、ライツアウトに関してもはるちゃんも私もできる。
C0330  00:19:16.12–00:19:17.72  あ、どっちが早く解けるかじゃないんだから。
H0356  00:19:16.21–00:19:18.05  あ、どっちが早く解けるかみたいだから。
C0331  00:19:19.64–00:19:22.60  いや多分ねあの解き方が一緒なのよ。
H0357  00:19:19.65–00:19:20.77  いや、多分ね、あの
H0358  00:19:21.65–00:19:22.69  解き方が一緒なのよ。
C0332  00:19:22.98–00:19:24.02  だよね、はるちゃんと私。
H0359  00:19:23.17–00:19:24.69  だよね、はるちゃんと私。
C0333  00:19:25.54–00:19:25.94  おい。
H0360  00:19:25.81–00:19:31.25  おえ、その、その時、それをだからどっちが早くできるかじゃないだからそれ法則を。
C0334  00:19:26.26–00:19:29.78  その、その時、それをだからどっちが早くできるかじゃない、
C0335  00:19:29.78–00:19:31.06  だから、その法則を。
C0336  00:19:31.06–00:19:36.90  法則があって、それがランダムだから、ものによっては、
H0361  00:19:31.33–00:19:32.29  ああ、法則
H0362  00:19:32.93–00:19:39.65  があって、それがランダムだから、ものによってはターン数がかかるやつもあるから。
C0337  00:19:36.98–00:19:39.22  単数がかかるやつもあるから。
C0338  00:19:41.38–00:19:44.50  メイブのさ、あれわかる記憶力ゲーム、水色の丸の。
H0363  00:19:41.57–00:19:45.65  メイブのさ、あれ分かる記憶力ゲームはミブ色の丸のうん分かるよ。
C0339  00:19:44.74–00:19:45.38  わかるよ。
C0340  00:19:45.46–00:19:46.18  最後のなんか。
H0364  00:19:45.73–00:19:48.29  最後のなんかボカリ嫌いだから任せていい?
C0341  00:19:46.74–00:19:48.02  僕あれ嫌いだから、任せていい。
C0342  00:19:48.34–00:19:48.90  あ、いいよ。
H0365  00:19:48.37–00:19:49.33  あ、いいよ。
C0343  00:19:49.46–00:19:50.74  ちなみに、あれだよ。
H0366  00:19:49.81–00:19:51.17  ちなみにあれだよ。
C0344  00:19:51.70–00:19:54.18  あの、列車もそうだったよ。
H0367  00:19:52.12–00:19:52.36  あの
H0368  00:19:53.32–00:19:55.32  列車もそうだったよ、あれだったよ。
C0345  00:19:54.26–00:19:54.82  あれだったよ。
C0346  00:19:55.30–00:19:56.02  ええ。
H0369  00:19:55.40–00:19:56.84  ええやり取りやめろ
C0347  00:19:56.18–00:19:56.66  やめろ。
C0348  00:19:57.32–00:20:01.48  ボイス取るので一回しばらく音信不通ですはい了解です
H0370  00:19:57.56–00:20:00.76  ちょっとボイス取るので、1回しばらく音信不通です。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 00:20–00:30

[00:20](#t0020) · [00:21](#t0021) · [00:22](#t0022) · [00:23](#t0023) · [00:24](#t0024) · [00:25](#t0025) · [00:26](#t0026) · [00:27](#t0027) · [00:28](#t0028) · [00:29](#t0029)

#### T00:20

```text
H0371  00:20:00.84–00:20:01.56  はい、了解です
C0349  00:20:04.68–00:20:06.76  じゃあ第3でえ
H0372  00:20:04.92–00:20:06.12  じゃ、第3で。
H0373  00:20:06.60–00:20:12.60  え、今あいつの話してる?
C0350  00:20:08.28–00:20:08.68  っ?
C0351  00:20:10.60–00:20:12.12  メインの配置の話してる?
C0352  00:20:12.84–00:20:16.20  そうだよメインの配置昨日作ったメモ見た?
H0374  00:20:12.92–00:20:16.68  そうだよ、昨日作ったメモ見た?
C0353  00:20:16.92–00:20:21.80  見たけど多分金持ちは決まってるけどギミック決まってないよねこれ傭兵次第でよくて
H0375  00:20:17.00–00:20:19.40  見たけど、多分金持ちは決まってるけど、ギミック決まってる。
H0376  00:20:19.48–00:20:22.20  そう、これ傭兵次第で良くて。
C0354  00:20:23.24–00:20:29.72  と思ってその傭兵が慣れてる人ほどギミック側に回して傭兵があの
H0377  00:20:23.54–00:20:24.66  と思って、その
H0378  00:20:25.30–00:20:26.98  傭兵が慣れてる人ほど
H0379  00:20:27.62–00:20:33.62  ギミック側に回して、傭兵が、あの、戦うの慣れてる人ほど外に回したいって感じ。
C0355  00:20:30.44–00:20:33.08  戦うの慣れてる人ほど外に回したいって感じ。
C0356  00:20:35.32–00:20:35.80  なるほど。
H0380  00:20:35.54–00:20:36.18  なるほど。
C0357  00:20:36.20–00:20:39.56  だから傭兵確定したら教えてほしいのと、まあギミックはね、
H0381  00:20:36.26–00:20:39.22  だから傭兵確定したら教えて欲しいのと、ま、
H0382  00:20:39.22–00:20:43.46  ギミックはね、タヤかシバハか、僕が誰かできる人がやればいいかなぐらいだった。
C0358  00:20:39.56–00:20:42.76  タヤか柴原か僕が誰かできる人がやればいいかなぐらいだった。
C0359  00:20:45.88–00:20:46.28  ですな。
H0383  00:20:46.02–00:20:48.98  ですな、ここだけ伝えとくわ。
C0360  00:20:47.16–00:20:48.52  な、ここだけ伝えとくわ。
C0361  00:20:48.92–00:20:52.52  配置はね、もう、あの、詰め物とか配置も全部説明できるから、
H0384  00:20:49.06–00:20:53.06  配置はね、もう、あの、詰め物とか配置も全部説明できるから、
C0362  00:20:53.00–00:20:53.88  直前で大丈夫。
H0385  00:20:53.06–00:20:54.34  直前で大丈夫。
C0363  00:20:54.76–00:20:56.60  まあ一応、あの、今寝てる人たち終わったら、
H0386  00:20:54.95–00:20:56.79  ま、一応、あの、今練ってる人たち終わったら、
C0364  00:20:56.60–00:20:58.28  みんなで現地行こうかって話してるから。
H0387  00:20:56.79–00:20:59.91  みんなで元気行こうかって話してるから、じゃあそいつ終わったら、
C0365  00:20:58.44–00:21:01.00  じゃあ、ボイス終わったら、あの、ボイス終わったら、
H0388  00:20:59.91–00:21:00.15  あの、
```

#### T00:21

```text
C0366  00:21:01.00–00:21:02.04  案内しながら説明するわ。
H0389  00:21:01.19–00:21:02.47  案内者が説明するわ。
C0367  00:21:02.52–00:21:03.16  はい、ありがとう。
H0390  00:21:02.55–00:21:03.27  はい、ありがとう。
C0368  00:21:03.24–00:21:03.64  ありがとう。
C0369  00:21:04.50–00:21:04.66  ありがとう。
C0370  00:21:04.66–00:21:06.26  Thank you。
C0371  00:21:11.86–00:21:14.26  リサ、俺たちまたジャーニーだぞ、ジャーニー。
H0391  00:21:12.07–00:21:14.79  リサ、俺たちまたジャーニーだぞ、ジャーニー。
C0372  00:21:15.54–00:21:16.50  ガレージですよね。
H0392  00:21:15.75–00:21:16.87  ガレージですよね。
C0373  00:21:16.90–00:21:17.30  セウ。
H0393  00:21:17.19–00:21:17.51  セウ
C0374  00:21:18.58–00:21:20.74  ガレージの入り方、なんか見に行ったけど、
H0394  00:21:18.79–00:21:22.15  ガレージの入り方なんか見に行ったけど、わかんなかったです。
C0375  00:21:20.74–00:21:21.70  わかんなかったです。
C0376  00:21:22.82–00:21:24.42  さあ、うちもわかんねえわ、確かに。
H0395  00:21:23.15–00:21:24.75  さあ、うちもわかんねえわ確かに
C0377  00:21:28.18–00:21:29.30  ジャーニー買ってよかったな。
H0396  00:21:28.43–00:21:29.63  ジャニー買ってよかったな
C0378  00:21:33.86–00:21:34.10  ん?
H0397  00:21:33.95–00:21:35.15  ん、耳あか?
C0379  00:21:34.10–00:21:34.74  耳役?
C0380  00:21:35.14–00:21:35.54  なんて言いました?
H0398  00:21:35.23–00:21:36.19  なんて言いました?
C0381  00:21:42.70–00:21:44.46  耳あかではないだろ。
H0399  00:21:43.07–00:21:44.75  耳アカではないだろ
C0382  00:21:50.54–00:21:51.82  何耳あかって。
H0400  00:21:50.67–00:21:52.03  ね、耳アカって
C0383  00:21:52.78–00:21:54.06  なんかどうやったら。
H0401  00:21:52.83–00:21:54.51  なんかどうやったら?
C0384  00:21:55.18–00:21:56.86  ジャーニー買ってよかったな。
H0402  00:21:55.53–00:22:01.69  ジャーニー買ってよかったなが耳あかどう頑張っても耳アカには聞こえないだろう。
C0385  00:21:57.18–00:21:58.06  が耳あか。
C0386  00:21:58.14–00:22:01.02  どう頑張っても耳あかには聞こえないだろう。
```

#### T00:22

```text
C0387  00:22:11.31–00:22:17.30  耳あかが詰まってんのお前の方や
H0403  00:22:14.89–00:22:17.77  耳あかが詰まってんのお前の方や。
C0388  00:22:20.90–00:22:23.70  これ練ってるのあとどのぐらいで終わりそう?
H0404  00:22:20.97–00:22:24.01  これレッテルのあとどのぐらいで終わりそう?
C0389  00:22:26.18–00:22:32.58  あと5分いやもうあともう1分OKじゃあもうすぐメイズ集合って感じでOKね
H0405  00:22:26.38–00:22:28.70  あと5分、いや、もうあともう1分。
H0406  00:22:29.02–00:22:29.42  オッケー。
H0407  00:22:29.50–00:22:33.18  じゃあ、もうすぐメイズ集合って感じでオッケーね。
C0390  00:22:39.54–00:22:41.22  マジでおもろいんだけど耳あか?
H0408  00:22:39.58–00:22:40.86  ま、でもおもろいんだけど。
H0409  00:22:40.94–00:22:41.74  みやか?
C0391  00:22:42.34–00:22:45.62  リサの「なわけないやろ聞き間違い」シリーズ好きなんよな?
H0410  00:22:42.54–00:22:43.82  リサのなわけないやろ。
H0411  00:22:43.90–00:22:46.22  聞き間違いシリーズ好きなんよな。
C0392  00:22:52.34–00:22:56.02  時間ない時とかに会話してる時にあれやられたら手出るかもしんないけど、
H0412  00:22:52.62–00:22:56.30  時間ない時とかに会話してる時に、あれやられたら手出るかもしんないけど、
C0393  00:22:56.02–00:22:56.66  もしかしたら。
H0413  00:22:56.30–00:22:57.18  もしかしたら。
```

#### T00:23

```text
H0414  00:23:07.82–00:23:08.22  ベビー
C0394  00:23:23.80–00:23:26.52  犯罪中に出たら間違えて撃っちゃうかもしれない。
H0415  00:23:24.06–00:23:26.78  犯罪中に出たら、間違いで打っちゃうかもしれない。
C0395  00:23:28.28–00:23:30.52  間違えて確信犯すぎんだよな。
H0416  00:23:28.71–00:23:31.35  間違えても確信犯すぎんだよな。
C0396  00:23:33.80–00:23:35.08  確かにうちも撃つかもしれない。
H0417  00:23:33.91–00:23:35.35  確かにうちも打つかもしれない。
C0397  00:23:35.24–00:23:37.32  一緒に守ってて何か言った時に「ん?
H0418  00:23:35.43–00:23:37.51  一緒に守ってて、なんかやった時に、ん?
C0398  00:23:37.40–00:23:38.12  耳あか?」
H0419  00:23:37.67–00:23:38.23  耳あか?
C0399  00:23:38.12–00:23:39.24  って言われたら撃つわもう。
H0420  00:23:38.31–00:23:39.19  って言われたら、打つわ。
H0421  00:23:39.27–00:23:39.91  もう。
```

#### T00:24

```text
C0400  00:24:20.56–00:24:24.96  メイズこれ現地集合でしたっけ今オレンジがやってるっぽくてこのあと
H0422  00:24:20.67–00:24:22.27  メイズ、これ現地集合でしたっけ?
H0423  00:24:22.35–00:24:25.31  今オレンジがやってるっぽくて、この後。
C0401  00:24:25.28–00:24:27.52  あああれじゃまだ一瞬たぶれてみるわごめん
H0424  00:24:25.39–00:24:27.79  ああ、マジで一瞬タブれてみるわ、ごめん。
C0402  00:24:33.12–00:24:38.24  今やってるとかありえるの時間的に2時間オレンジさっきパシに行ったけど
H0425  00:24:33.31–00:24:34.99  今やってるとかありえるな。
H0426  00:24:35.07–00:24:36.67  時間的に2時間。
H0427  00:24:36.75–00:24:38.91  オレンジ、さっきパシに行ったけど。
C0403  00:24:39.36–00:24:41.92  あれどこでしたっけ場所オレンジパシだねそうだね
H0428  00:24:39.55–00:24:39.79  あれ?
H0429  00:24:39.87–00:24:40.35  どこでしたっけ?
H0430  00:24:40.35–00:24:41.55  バシオレンジパッシーだね。
H0431  00:24:41.63–00:24:42.51  そうだね。
C0404  00:24:42.64–00:24:47.68  メイズはねあっ場所も何だっけ7215だよ現地めっちゃ勘違いしましたすいません
H0432  00:24:42.83–00:24:45.95  メイブはね、ま、場所7215だよ、現地。
H0433  00:24:46.03–00:24:47.23  めっちゃ勘違いしました。
H0434  00:24:47.31–00:24:47.95  すいません。
C0405  00:24:52.82–00:24:54.34  クソガキすぎる
H0435  00:24:53.23–00:24:54.75  くそきすぎる。
```

#### T00:25

```text
C0406  00:25:06.34–00:25:07.54  クソガキすぎておもろい
H0436  00:25:06.55–00:25:08.15  クソがキすぎておもろい。
C0407  00:25:08.98–00:25:09.30  あぶねえ
C0408  00:25:26.94–00:25:28.14  31レベル?
H0437  00:25:27.32–00:25:30.52  31レベ、まだ31レベなの?
C0409  00:25:28.54–00:25:30.14  まだ31レベルなの?
C0410  00:25:30.38–00:25:32.70  不満不満だわ。
H0438  00:25:30.60–00:25:31.08  不満
H0439  00:25:32.04–00:25:33.24  不満だわー
C0411  00:25:33.98–00:25:35.34  やばい変わったタイプが。
H0440  00:25:34.12–00:25:35.72  やばい、変わったタイプが
C0412  00:25:57.94–00:26:01.14  おとといぐらいに過去のGTAのアーカイブ見てて、
H0441  00:25:58.18–00:26:01.70  一昨日ぐらいに過去のgtaのアーカイブ見てて、
```

#### T00:26

```text
C0413  00:26:02.02–00:26:04.26  あのその時はマットタウンベータ見てたんだけど、
H0442  00:26:02.18–00:26:04.90  あの、そん時はマットタウンペーター見てたんだけど、
C0414  00:26:05.22–00:26:06.10  マジでウケたわ
H0443  00:26:05.38–00:26:06.42  マジで受けたわ
C0415  00:26:08.02–00:26:08.98  あの
C0416  00:26:13.06–00:26:13.86  パシだか
H0444  00:26:13.30–00:26:14.10  パシだか
C0417  00:26:15.78–00:26:19.78  ナイトクラブの時にうちがダウンしてひなのに連れてってみたいな
H0445  00:26:16.02–00:26:20.50  ナイトクラブの時にうちがダウンした日なのに連れてってみたいな。
C0418  00:26:23.46–00:26:27.38  置いてかないでみたいな言ったやつもおもろかったし何か昨日。
H0446  00:26:23.54–00:26:26.82  置いてかないでみたいな言ったやつもおもろかったし、
H0447  00:26:26.82–00:26:27.54  なんか昨日
C0419  00:26:29.06–00:26:35.86  てかひなーのとさ話した時にそのマットダウンベータの時のやつの話になったの
H0448  00:26:29.28–00:26:30.64  てか、ひなとさ
H0449  00:26:31.28–00:26:36.32  話した時に、そのマットザンベータの時のやつの話になったの
C0420  00:26:37.78–00:26:43.30  そしたらさそのひなーのがさめっちゃおもろいから見てって言ってさ出してきたやつがさ
H0450  00:26:37.92–00:26:42.40  そしたらさ、そのヒナノがさ、これめっちゃおもろいから見てって言ってさ、
H0451  00:26:42.40–00:26:48.32  出してきたやつがさあのサーバールーム、サーバールーム中にひなの、
C0421  00:26:43.70–00:26:50.02  あのサーバールームサーバールーム中にひなーのがあのサーバールームの地下の駐車場のとこ
H0452  00:26:48.32–00:26:49.84  あの、サーバールームの地下の駐車場
H0453  00:26:49.84–00:26:50.24  のとこ
C0422  00:26:50.74–00:26:56.90  で、あのギャングと見合ってる時になんかそのすりガラス越しというか窓ガラス越し
H0454  00:26:50.88–00:26:54.32  で、あの、ギャングと見合ってる時に、なんか、
H0455  00:26:54.32–00:26:57.36  そのま、すりガラス越しっていうか、窓ガラス越し?
C0423  00:26:58.18–00:26:58.50  に
H0456  00:26:58.44–00:26:58.84  ね、
```

#### T00:27

```text
C0424  00:27:00.02–00:27:06.34  マクドナルドさんの格好をしたあのストグラのマクドナルドさんの格好をした神戸さんが
H0457  00:27:00.44–00:27:06.68  マクドナルドさんの格好をした、あのストグラのマクドナルドさんの格好をした神戸さんが
C0425  00:27:07.22–00:27:08.74  敬礼して写っててさ
H0458  00:27:07.48–00:27:09.32  敬礼して映っててさ。
H0459  00:27:17.00–00:27:20.44  で、こんなんあったなって話になってマジでおもろかった。
C0426  00:27:17.06–00:27:19.86  こんなんあったなって話になってマジおもろかった
C0427  00:27:22.50–00:27:25.30  そう神戸ナルドしかもあ神戸ナルドか
H0460  00:27:22.68–00:27:24.04  そう、カミドナルド。
H0461  00:27:24.12–00:27:25.88  しかも赤みドナルドか。
C0428  00:27:27.54–00:27:32.74  しかも何かユニオンの視点にも神戸さんいてさユニオン高速穴から警察の人たち集まって。
H0462  00:27:27.84–00:27:30.40  しかも、なんかユニオンの視点にも神戸さんいてさ、
H0463  00:27:30.40–00:27:35.12  ユニオン高速穴から警察の人たち集まって行こうみたいな話してる時に、
C0429  00:27:32.88–00:27:37.36  って行こうみたいな話してる時に高速穴の横であの神戸さんも殺されてた
H0464  00:27:35.12–00:27:39.60  高速穴の横で、あの神戸さんも殺されてたしてた神となるの
C0430  00:27:38.00–00:27:40.56  してた神戸ナルドの格好で
H0465  00:27:39.60–00:27:40.80  の格好で
C0431  00:27:43.92–00:27:46.64  こいつはマジで何をしてんのって話しながら笑ってた
H0466  00:27:44.00–00:27:47.20  こいつマジで何をしてんのって話しながら笑ってた。
C0432  00:27:56.80–00:28:02.48  現場対応ってか現場本当に事件が起きてる現場へ来るんだよな一般市民が。
H0467  00:27:57.16–00:28:01.72  現場対応とか、現場、本当に事件が起きてる現場に来るんだよな、
```

#### T00:28

```text
H0468  00:28:01.72–00:28:03.08  一般市民が。
C0433  00:28:17.14–00:28:19.06  マジでおもろいって話になってた。
H0469  00:28:17.48–00:28:19.64  マジでおもろいって話になってた。
C0434  00:28:26.50–00:28:33.46  あれもね、いやあれもユニオン対応中だったな河川さんの医療医療費ルーレット。
H0470  00:28:26.79–00:28:30.15  あれもね、いや、あれもユニオン対応中だったな、
H0471  00:28:30.15–00:28:30.87  河川さんの
H0472  00:28:31.51–00:28:31.91  医療
H0473  00:28:32.55–00:28:33.99  医療費ルーレット。
C0435  00:28:35.88–00:28:41.80  まだギャングにうちが引かれてダウンしてユニオンの高速道路で
H0474  00:28:36.07–00:28:38.47  まだギャングにうちが引かれて
H0475  00:28:39.11–00:28:44.71  ダウンして、ユニオンの高速道路で、まだギャングいるって言ってんのに、
C0436  00:28:42.52–00:28:46.52  まだギャングいるって言ってんのに河川さんそのまま来て
H0476  00:28:45.03–00:28:46.95  カセンさんそのまま来て、
C0437  00:28:48.04–00:28:52.04  引かれる引かれる引かれるみたいな言いながらあれもマジでクッソ笑ったな
H0477  00:28:48.23–00:28:50.63  引かれる、引かれる、引かれるみたいな言いながら、
H0478  00:28:50.63–00:28:52.63  あれもマジでくそ笑ったな。
C0438  00:28:56.92–00:29:00.04  今回警察じゃないから私分かんないけどああいう人いんのかな
H0479  00:28:57.14–00:28:59.30  今回警察じゃないから、私わかんないけど、
H0480  00:28:59.30–00:29:00.34  ああいう人いんのかな
```

#### T00:29

```text
C0439  00:29:01.32–00:29:02.36  あれおもろいんよな
H0481  00:29:01.46–00:29:03.06  あれ、おもろいんよな。
C0440  00:29:09.58–00:29:10.86  あれマジおもろかったよね。
H0482  00:29:09.70–00:29:11.22  あれ、マジおもろかったよね。
C0441  00:29:11.26–00:29:13.66  その現場にいんのがおもろいんよな。
H0483  00:29:11.54–00:29:14.18  その現場にいんのがおもろいんよな。
C0442  00:29:14.86–00:29:15.90  何してんのっていう。
H0484  00:29:15.14–00:29:16.74  何してんのっていう、
C0443  00:29:18.30–00:29:19.26  マジでおもろいわ。
H0485  00:29:18.50–00:29:19.86  マジでおもろいわ。
C0444  00:29:23.66–00:29:26.30  現場に来る一般市民が一番おもろい。
H0486  00:29:23.86–00:29:26.74  現場に来る一般市民が一番おもろい。
C0445  00:29:34.30–00:29:35.90  練り終わったら教えてください
H0487  00:29:34.50–00:29:36.34  練り終わったら教えてください。
C0446  00:29:38.90–00:29:39.78  終わりました。
C0447  00:29:40.58–00:29:41.22  あ、オッケーです。
H0488  00:29:40.66–00:29:42.26  あ、okですじゃあメイズ行きます。
C0448  00:29:41.22–00:29:42.10  じゃあメイズ行きます。
C0449  00:29:42.10–00:29:42.50  現地。
H0489  00:29:42.34–00:29:43.06  現地。
C0450  00:29:44.58–00:29:46.02  メイズ前ついてます。
H0490  00:29:44.82–00:29:46.18  メイズ前ついてます。
C0451  00:29:56.10–00:29:58.02  なんか何もできないのに来るの?
H0491  00:29:56.18–00:29:59.06  なんか何もでできないのに来るのマジでおもろい。
C0452  00:29:58.02–00:29:58.90  マジでおもろい。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 00:30–00:40

[00:30](#t0030) · [00:31](#t0031) · [00:32](#t0032) · [00:33](#t0033) · [00:34](#t0034) · [00:35](#t0035) · [00:36](#t0036) · [00:37](#t0037) · [00:38](#t0038) · [00:39](#t0039)

#### T00:30

```text
C0453  00:30:00.90–00:30:03.30  こっちも上げとくか反動軽減。
H0492  00:30:01.25–00:30:02.45  こっちも上げとくか。
H0493  00:30:02.53–00:30:03.41  反動軽減
C0454  00:30:07.14–00:30:08.42  同時進行で上げてこうかな。
H0494  00:30:07.25–00:30:08.45  同時進行で上げてこう
C0455  00:30:09.46–00:30:10.74  は何ポイント必要?
H0495  00:30:09.57–00:30:09.97  は?
H0496  00:30:10.05–00:30:10.93  何ポイント必要?
C0456  00:30:10.82–00:30:11.38  12やったわ。
H0497  00:30:11.01–00:30:12.13  12やったわ。
C0457  00:30:12.30–00:30:14.30  10%軽減結構でかいよな
H0498  00:30:12.45–00:30:14.85  10%軽減、結構でかいよな。
H0499  00:30:16.53–00:30:18.77  ま、今んとこそんな反動を感じるほど
C0458  00:30:16.62–00:30:21.02  今んとこそんな反動を感じるほどのあれで打ってないけど、
H0500  00:30:19.41–00:30:21.65  のあれで打ってないけど。
C0459  00:30:24.46–00:30:27.58  距離で打ってないけど、結構近かったし、昨日とかも
H0501  00:30:24.53–00:30:27.97  距離で打ってないけど、結構近かったし、昨日とかも。
H0502  00:30:30.53–00:30:33.97  うん、ちょっと距離あげたりすると、やっぱ反動制御ついてた方が
C0460  00:30:30.62–00:30:35.18  ちょっと距離空いたりするとやっぱ反動制御ついてた方がこっちじゃないか。
H0503  00:30:34.61–00:30:35.73  こっちじゃないか。
H0504  00:30:35.81–00:30:37.25  あれ、どこどうでしたっけ?
C0461  00:30:35.82–00:30:37.82  あれどこどこでしたっけ裏側か。
H0505  00:30:37.41–00:30:38.45  裏側か?
C0462  00:30:38.46–00:30:40.30  別の出口から出出ましたわ
H0506  00:30:38.77–00:30:40.93  別の出口から出ましたわ。
C0463  00:30:52.28–00:30:57.16  個人位は個人位が強すぎるからじゃねなくなったの分かんないけど
H0507  00:30:52.61–00:30:55.73  個人は個人が強すぎるからじゃね?
H0508  00:30:55.81–00:30:57.33  なくなったの、わかんないけど。
C0464  00:30:58.28–00:31:03.80  確か個人位システムあっあれ個人位システムあった時うち警察だったよな確か
H0509  00:30:58.51–00:31:02.19  確か個人システムあれ個人システムあった時、
```

#### T00:31

```text
H0510  00:31:02.19–00:31:04.03  うち警察だったよな、確か
C0465  00:31:06.20–00:31:13.60  個人位がほんとにめんどくさかったのは覚えてるもうどれが個人位だみたいなあ、
H0511  00:31:06.59–00:31:07.55  個人が
H0512  00:31:08.75–00:31:10.75  本当に面倒くさかったのは覚えてる。
H0513  00:31:10.83–00:31:13.63  もうどれが個人だみたいな。
H0514  00:31:13.71–00:31:17.55  あ、個人に当たんないようにするのが大変だったんだっけな、
C0466  00:31:13.93–00:31:17.36  孤児院に当たんないようにすんのが大変だったんだっけな。
C0467  00:31:17.44–00:31:18.96  あの時なんか覚えてんだよな。
H0515  00:31:17.55–00:31:20.75  あの時なんか覚えてんだよな、クルーザーの時にヘ
C0468  00:31:19.28–00:31:20.96  クルーザーの時にヘリが。
H0516  00:31:20.75–00:31:21.23  リが
C0469  00:31:23.84–00:31:27.12  捕まえたって思ったら孤児院に連れてかれんだよな。
H0517  00:31:24.11–00:31:27.71  捕まえたって思ったら個人に連れてかれんだよな。
C0470  00:31:32.72–00:31:33.12  え
H0518  00:31:32.99–00:31:36.91  えーっと、7171とかの周りだから、
C0471  00:31:34.23–00:31:36.56  っと7171とかの周りだから。
C0472  00:31:37.68–00:31:39.20  7171なんてあるか?
H0519  00:31:37.87–00:31:39.87  7171なんてあるか?
C0473  00:31:43.27–00:31:43.44  あ。
H0520  00:31:43.39–00:31:44.03  あ、
C0474  00:31:45.06–00:31:45.38  ここか
H0521  00:31:45.15–00:31:46.03  ここか?
C0475  00:31:46.74–00:31:47.22  この辺か
H0522  00:31:46.83–00:31:47.87  この辺か。
C0476  00:31:50.42–00:31:55.38  ごめんなさい、これ何時からでしたっけ21時40分教えなーい
H0523  00:31:50.51–00:31:51.55  ごめんなさい、これ何時から
H0524  00:31:52.91–00:31:54.19  21時40分。
H0525  00:31:54.35–00:31:55.71  教えなーい。
```

#### T00:32

```text
H0526  00:32:10.60–00:32:14.52  でも個人犯罪タブレット見ると予約スロットから見れるよ、
C0477  00:32:10.74–00:32:15.70  おい犯罪タブレット見ると予約スロットから見れるよ時間なるほどなるほど
H0527  00:32:14.52–00:32:15.16  時間。
C0478  00:32:16.42–00:32:19.38  ディスコードにも書いてるぜおもろいというか、
H0528  00:32:18.20–00:32:20.68  おも、おもろいというか、コシーンは個人の
C0479  00:32:19.54–00:32:23.86  個人は個人のレベル高くないとあんま成り立たないとこがおもろいよな
H0529  00:32:20.92–00:32:23.88  レベル高くないとあんま成り立たないとこがおもろいよな、
H0530  00:32:23.88–00:32:24.12  こん
C0480  00:32:25.06–00:32:27.22  その個人というコンテンツがあるの。
H0531  00:32:25.16–00:32:27.72  その個人というコンテンツがあるの。
C0481  00:32:31.22–00:32:33.06  どこメイズバンクあっここか。
H0532  00:32:31.44–00:32:32.48  どこメイズバンク?
H0533  00:32:32.56–00:32:33.68  あ、ここか。
C0482  00:32:34.58–00:32:34.90  これだ。
H0534  00:32:34.64–00:32:35.60  これだ。
C0483  00:32:35.46–00:32:43.14  懐か
H0535  00:32:42.96–00:32:44.80  懐かしいメイズはい。
C0484  00:32:43.30–00:32:46.90  しいメイズはいあとでさサイクロン見てかなえさんの。
H0536  00:32:44.96–00:32:47.44  後でさ、サイクロン見て、かえさんの。
C0485  00:32:47.38–00:32:51.36  終わったステッカーさ準備してたんだけど、
H0537  00:32:47.52–00:32:48.32  終わった。
H0538  00:32:48.96–00:32:53.28  ステッカーさ、うん準備してたんだけど、時間なくて貼れなくてさ。
C0486  00:32:51.36–00:32:52.96  時間なくて貼れなくてさ
H0539  00:32:53.36–00:32:53.60  うん
C0487  00:32:54.64–00:32:57.92  だからラムが適当にいっぱい貼っといたおっいいや
H0540  00:32:54.72–00:32:57.12  だからラムが適当にいっぱい貼っといた。
H0541  00:32:57.28–00:32:58.48  お、いいよ。
```

#### T00:33

```text
C0488  00:33:00.16–00:33:00.72  はあ
H0542  00:33:00.50–00:33:00.98  はあ
C0489  00:33:03.60–00:33:04.08  眠い?
H0543  00:33:03.86–00:33:04.66  眠い。
C0490  00:33:04.80–00:33:06.16  マジ眠
H0544  00:33:04.98–00:33:05.70  マジ眠
C0491  00:33:08.00–00:33:11.12  何かもう体おかしくないっすかいやおかしい
H0545  00:33:08.10–00:33:10.42  なんかもう体おかしくないすか?
H0546  00:33:10.58–00:33:14.34  いや、おかしいえでもうちなんか昨日も1時間ぐらい寝る前に鼻血出て、
C0492  00:33:11.28–00:33:14.00  えってかうちなんか昨日も1時間ぐらい寝る前に鼻血出て、
C0493  00:33:14.00–00:33:16.24  今日も起きてから鼻血出たんだよなえっ
H0547  00:33:14.34–00:33:16.18  今日も起きてから鼻血出たんだよな。
H0548  00:33:16.26–00:33:16.82  え?
C0494  00:33:17.52–00:33:22.24  怖っ鼻血怖いないや分かるマジ怖いよねマジ怖いな。
H0549  00:33:17.78–00:33:21.06  怖じ怖いないや、わかるマジ怖いよね。
H0550  00:33:21.22–00:33:22.58  鼻血マジ怖いな
C0495  00:33:24.80–00:33:26.24  てかもうすぐ死ぬかも
H0551  00:33:24.98–00:33:26.58  てかもうすぐ死ぬかも
C0496  00:33:27.84–00:33:28.00  えっ
H0552  00:33:27.86–00:33:27.94  え
C0497  00:33:30.56–00:33:33.12  遺産遺産遺産相続受けます。
H0553  00:33:30.74–00:33:30.82  さん
H0554  00:33:31.38–00:33:33.38  遺産遺産相続受けます。
C0498  00:33:33.28–00:33:34.32  遺産相続受ける?
H0555  00:33:33.46–00:33:34.82  遺産相続受ける?
C0499  00:33:34.80–00:33:35.04  はい
H0556  00:33:34.98–00:33:35.62  はい。
C0500  00:33:36.64–00:33:37.60  まあ半分なら。
H0557  00:33:36.74–00:33:38.58  まあ、半分ならします。
C0501  00:33:38.48–00:33:38.64  はい。
H0558  00:33:38.66–00:33:39.14  はい。
C0502  00:33:39.04–00:33:39.84  半分ならいい。
H0559  00:33:39.30–00:33:40.02  半分ならいい。
C0503  00:33:39.84–00:33:46.16  半分もくれんのすごいもうジャーニー持ってきたのジャーニーか用意は早い方がいいよ用意
H0560  00:33:40.10–00:33:41.46  半分もくれんの?
H0561  00:33:41.86–00:33:43.86  すごい、もうジャーニー持ってきたの?
H0562  00:33:43.94–00:33:44.34  ジャーニー
H0563  00:33:44.98–00:33:47.30  はない方がいい良い早。
C0504  00:33:46.16–00:33:47.04  早いや
C0505  00:33:48.40–00:33:55.14  遅いと怒られるからやっぱり何この車すごっガレージに当せんぼする車これなんてくる?
H0564  00:33:48.58–00:33:51.86  遅いと怒られるからやっぱりな、何この車すご
H0565  00:33:52.58–00:33:54.26  ガレージに当選ぼする車。
H0566  00:33:54.34–00:33:55.22  あ、これなんて来る。
C0506  00:33:55.14–00:33:55.94  これがジャーニー。
H0567  00:33:55.30–00:33:56.18  これがジャーニーって言って。
C0507  00:33:55.94–00:33:56.90  これジャーニー。
H0568  00:33:56.18–00:33:57.30  これジャーニー。
C0508  00:33:57.54–00:33:59.46  あー、え、すごい。
H0569  00:33:57.78–00:33:58.02  ああ
H0570  00:33:58.98–00:33:59.46  すごい。
C0509  00:33:59.54–00:34:00.50  ジャーニー舞台。
H0571  00:33:59.78–00:34:00.98  ジャーニー部隊。
```

#### T00:34

```text
C0510  00:34:00.90–00:34:01.78  いくらですか?
H0572  00:34:01.14–00:34:02.10  いくらですか?
C0511  00:34:02.90–00:34:04.26  えー、なんか安いよ。
H0573  00:34:03.23–00:34:04.91  えー、なんか安いよ。
C0512  00:34:05.14–00:34:06.34  7000万ぐらいだったか?
H0574  00:34:05.39–00:34:06.99  7000万ぐらいだったか?
H0575  00:34:07.63–00:34:09.47  高いそんなにしなかったんじゃない?
C0513  00:34:07.78–00:34:08.02  高い。
C0514  00:34:08.02–00:34:09.38  そんなにしなかったはずです。
C0515  00:34:09.38–00:34:10.66  あれ、6000万ぐらいだったか?
H0576  00:34:09.55–00:34:11.31  あれ、6000万ぐらいだったか?
C0516  00:34:11.22–00:34:13.22  マジで多分5000万いかなかったし。
H0577  00:34:11.47–00:34:13.39  マジで多分5000万いかなかったっすよ。
C0517  00:34:13.38–00:34:13.78  あれ、嘘?
H0578  00:34:13.47–00:34:15.07  あれ、嘘、そんなんだったっけ?
C0518  00:34:13.78–00:34:14.58  そんなんだったっけ?
C0519  00:34:14.98–00:34:15.30  うん。
H0579  00:34:15.15–00:34:15.55  うん
C0520  00:34:18.42–00:34:20.66  大地を踏みしめて。
H0580  00:34:18.75–00:34:21.39  大地を踏みしめて、
C0521  00:34:21.86–00:34:23.94  大地を踏みしめて。
H0581  00:34:22.19–00:34:24.03  大地を踏みしめて
C0522  00:34:25.30–00:34:27.30  大地を踏みしめて。
H0582  00:34:25.63–00:34:27.31  大地を踏みしめて
C0523  00:34:28.66–00:34:29.70  踏みしめすぎだろ。
H0583  00:34:28.91–00:34:30.27  踏みしめすぎだろ。
C0524  00:34:37.30–00:34:38.34  何の歌、今の。
H0584  00:34:37.55–00:34:38.11  何の歌?
H0585  00:34:38.19–00:34:38.83  今の。
C0525  00:34:38.82–00:34:39.46  ハンターハンター。
H0586  00:34:38.91–00:34:40.51  ハンターハンターハンターハンター。
C0526  00:34:39.46–00:34:40.26  ハンターハンター。
C0527  00:34:40.26–00:34:41.22  ああ。
H0587  00:34:40.59–00:34:43.71  ああ、風味噌
C0528  00:34:42.02–00:34:43.94  大好き。
H0588  00:34:44.35–00:34:44.75  してる
C0529  00:34:45.06–00:34:45.23  ハ
C0530  00:34:46.74–00:34:48.02  ンターハンター見たことないんだ。
H0589  00:34:46.83–00:34:48.59  ハンターハンター見たことないんだ。
C0531  00:34:48.50–00:34:49.14  私、一周
H0590  00:34:48.75–00:34:49.95  私持ってくんの忘れ。
H0591  00:34:50.03–00:34:51.55  1周だけしたわ。
C0532  00:34:50.18–00:34:51.06  だけしたわ。
C0533  00:34:52.50–00:34:53.46  何も覚えてね。
H0592  00:34:52.67–00:34:53.87  何も覚えてねえ。
C0534  00:34:53.78–00:34:55.06  五周ぐらいした方がいいね。
H0593  00:34:54.03–00:34:55.63  5周ぐらいした方がいいね。
C0535  00:34:55.70–00:34:58.82  いや、ハンターハンター実際五周ぐらいしないと忘れる、
H0594  00:34:55.71–00:34:59.55  いや、ハンターハンター実際5周ぐらいしないと忘れる結構。
C0536  00:34:58.82–00:34:59.38  結構。
C0537  00:34:59.54–00:35:00.18  いや、それな。
H0595  00:34:59.63–00:35:00.43  いや、それな。
```

#### T00:35

```text
C0538  00:35:00.50–00:35:01.46  将棋してた。
H0596  00:35:00.75–00:35:01.95  将棋してた。
C0539  00:35:03.06–00:35:04.74  あれ将棋
H0597  00:35:03.35–00:35:05.27  あ、将棋軍機だっけ?
H0598  00:35:05.35–00:35:05.67  なんだっけ?
H0599  00:35:05.75–00:35:07.11  あれ、将棋じゃないの?
C0540  00:35:06.18–00:35:06.50  じゃないの?
C0541  00:35:07.22–00:35:07.70  軍旗?
H0600  00:35:07.43–00:35:07.91  軍議?
C0542  00:35:08.18–00:35:09.69  軍旗?
H0601  00:35:08.39–00:35:08.87  軍議?
C0543  00:35:09.70–00:35:11.14  なんか変な丸いやつね。
H0602  00:35:09.75–00:35:13.27  なんか変な丸いやつね、なんだっけあれ軍議ってなんだうちやばい。
C0544  00:35:11.38–00:35:12.58  軍旗ってなんだ?
C0545  00:35:12.58–00:35:15.38  うちやばい5回ぐらい見た気がするのに忘れてるわ。
H0603  00:35:13.27–00:35:15.43  5週、5回ぐらい見た気がすんの忘れてるわ
C0546  00:35:16.98–00:35:17.78  意味なかったわ。
H0604  00:35:17.11–00:35:17.59  意味なかった
C0547  00:35:18.02–00:35:19.38  軍旗だかどっちか。
H0605  00:35:18.63–00:35:21.83  軍議だかどっちかのメイヘムみたいな人だっけ
C0548  00:35:20.18–00:35:21.22  メイヘムみたいな人。
C0549  00:35:22.34–00:35:23.14  メルヘムな?
H0606  00:35:22.55–00:35:23.67  メルエムなメルヘン
C0550  00:35:23.14–00:35:23.86  メルヘム。
C0551  00:35:23.94–00:35:24.34  メルヘム。
C0552  00:35:24.34–00:35:24.98  メルヘム。
H0607  00:35:24.47–00:35:26.31  分かってねえじゃねえかお前あんまバカ
C0553  00:35:24.98–00:35:25.86  メルヘム。
C0554  00:35:26.10–00:35:26.34  メルヘ
C0555  00:35:27.46–00:35:27.54  ム。
H0608  00:35:28.07–00:35:30.31  ぐらいで確かに小麦とメルエル
C0556  00:35:28.18–00:35:29.30  メルヘム。
C0557  00:35:29.70–00:35:30.58  メルヘム。
C0558  00:35:31.78–00:35:32.26  メルヘム。
C0559  00:35:32.26–00:35:34.50  メルヘムのところは5周してないから。
H0609  00:35:32.31–00:35:34.79  メデムのところは5周してないから。
C0560  00:35:34.58–00:35:36.42  メルヘムって決めらんと変?
H0610  00:35:34.87–00:35:38.71  メルヘムって決めらんと編そうあそう、決めラント編。
C0561  00:35:37.36–00:35:38.56  そう、キメラアント編。
C0562  00:35:38.56–00:35:43.12  キメラアントの、いや、わかる、キメラアントの前までが5周ぐらいした気がする。
H0611  00:35:38.79–00:35:43.43  決めラントのいや、わかるキメラントの前までが5周ぐらいした気がする
C0563  00:35:43.76–00:35:44.24  すごっ。
H0612  00:35:44.07–00:35:44.23  すご
C0564  00:35:44.96–00:35:46.40  その奥まで、いや、そういうこと?
H0613  00:35:45.11–00:35:46.55  その奥まで、そういうこと?
C0565  00:35:46.40–00:35:48.00  グリーンアイランドみたいなやつ。
H0614  00:35:46.63–00:35:48.23  グリーンアイランドみたいなやつ?
C0566  00:35:48.16–00:35:49.20  グリーンアイランド。
C0567  00:35:49.20–00:35:49.92  グリーンアイランドね。
H0615  00:35:50.07–00:35:50.55  面白そう
C0568  00:35:50.24–00:35:50.80  あ、そう。
C0569  00:35:51.44–00:35:52.16  あれ面白いよね。
H0616  00:35:51.51–00:35:52.39  あれ面白いよね
C0570  00:35:52.56–00:35:52.88  うん。
C0571  00:35:53.04–00:35:54.00  でも正直、俺も。
H0617  00:35:53.99–00:35:55.43  みんなそこが好きなの?
C0572  00:35:54.00–00:35:55.36  みんなそこが好きなの?
C0573  00:35:55.36–00:35:55.84  え、あれ、
H0618  00:35:55.51–00:35:59.51  え、あれどういうわどういう話だっけ、グリーンドアイランドは
C0574  00:35:56.96–00:35:57.76  どういう話だっけ?
C0575  00:35:57.76–00:35:59.28  グリーンドアイランドは。
C0576  00:35:59.52–00:35:59.60  グ
```

#### T00:36

```text
C0577  00:36:01.20–00:36:02.40  リーンドアイランド。
H0619  00:36:01.99–00:36:02.31  アイランド
C0578  00:36:02.56–00:36:05.92  ゲーム機になんか念能力を使うと、中に入れて、
H0620  00:36:02.97–00:36:06.25  ゲーム機になんか年能力を使うと中に入れて、
H0621  00:36:06.25–00:36:07.21  あ、カンパニーよその
C0579  00:36:06.80–00:36:06.96  その、
C0580  00:36:08.08–00:36:11.04  その中に、親父が、親父がああだこうだみたいな話だって、
H0622  00:36:08.49–00:36:11.53  中に親父、親父があーだこうだみたいな話だってゴンの
C0581  00:36:11.04–00:36:11.44  ゴンの。
C0582  00:36:12.40–00:36:13.52  木の上に登るやつ。
H0623  00:36:12.57–00:36:16.01  決めるんじゃないかって親父を探しに行くんだけど、
C0583  00:36:13.52–00:36:18.56  そう、親父を探しに行くんだけど、そこになんか強敵がめちゃいて、
H0624  00:36:16.33–00:36:21.21  そこになんか強敵がめっちゃいて、そのゲーム内でなんかカードがもらえるんだけど、
C0584  00:36:18.64–00:36:20.96  ゲーム内でなんかカードがもらえるんだけど、
C0585  00:36:20.96–00:36:22.32  そのカードを集めたりする。
H0625  00:36:21.21–00:36:24.49  そのカード集めたりするえっ誰が敵だった?
C0586  00:36:22.88–00:36:23.68  え、誰が敵だった?
C0587  00:36:25.52–00:36:26.32  ゲンスルーだった。
H0626  00:36:25.69–00:36:26.25  元スルーだった
C0588  00:36:26.96–00:36:27.68  ゲンスルーね。
H0627  00:36:27.69–00:36:27.93  ね。
C0589  00:36:28.16–00:36:29.76  ゲンスルー、なんだ、ゲンスルー。
H0628  00:36:28.49–00:36:30.17  現するなんだ剣する。
C0590  00:36:30.32–00:36:31.28  爆弾やろうよ、爆弾やろう。
H0629  00:36:30.49–00:36:34.17  爆弾やろ爆弾捕まえたってやつえマジ覚えてないわ。
C0591  00:36:31.28–00:36:32.48  ボマー捕まえたってやつ。
C0592  00:36:32.72–00:36:34.16  え、マジ覚えてないわ。
C0593  00:36:34.48–00:36:36.16  ドッジボールの話面白かったな。
H0630  00:36:34.78–00:36:36.46  ドッジボールの話面白かったな
C0594  00:36:36.56–00:36:38.56  え、なんだけど、ドッジボールの話って。
H0631  00:36:37.18–00:36:40.46  あれだけお得な人ってやばい募集してねえなこれ
C0595  00:36:39.04–00:36:40.32  やばい、募集してねえな、これ。
C0596  00:36:40.32–00:36:41.68  ホワイトゴレインね。
H0632  00:36:40.94–00:36:45.50  ホワイトゴレンでねブラックゴレーンかホワイトゴレそうだそうだ1入れ替えるやつね
C0597  00:36:41.84–00:36:43.20  ブラックゴレインとホワイトゴレイン。
C0598  00:36:43.20–00:36:44.24  ああ、そうだ、そうだ。
C0599  00:36:44.40–00:36:45.28  位置入れ替えるやつね。
C0600  00:36:46.48–00:36:50.48  いやあのなんかさ裸の筋肉ムキムキマンみたいなそれはひそかそれはひそかね
H0633  00:36:46.70–00:36:51.90  あのなんかさ、裸の筋肉ムキムキマンみたいなそれはひそかねえひそかってあれじゃないの、
C0601  00:36:50.64–00:36:54.96  ひそかってあれじゃないのトランプじゃないのひそかじゃなくてもっと筋肉ムキムキマン
H0634  00:36:51.90–00:36:52.70  トランプじゃないの?
H0635  00:36:52.86–00:36:56.22  密かじゃなくてもアイランドの時は裸だったそう、
C0602  00:36:55.76–00:36:58.80  そうあの外で戦うさあのなんか
H0636  00:36:56.22–00:36:58.22  あの外で戦うさあの
H0637  00:36:58.78–00:36:59.66  なんかみんな
C0603  00:36:59.44–00:37:06.08  みんな外で戦ってるよ草原で戦うあのうわ最後のところねうわえっ誰だ
```

#### T00:37

```text
H0638  00:37:00.46–00:37:02.46  知ってるよ草原で戦
H0639  00:37:03.82–00:37:04.46  後のところね。
H0640  00:37:05.05–00:37:05.21  うわ
H0641  00:37:05.85–00:37:06.33  誰だ
C0604  00:37:07.36–00:37:10.48  芸人旅団のムキムキかと思ったビスケ
H0642  00:37:07.69–00:37:10.57  芸人旅団の向き向きかと思ったビスケ
H0643  00:37:11.29–00:37:14.33  ビンビスケが裸だったら問題だろ
C0605  00:37:11.92–00:37:17.68  ビスケが裸だったら問題だろやばいよねやべえだろビスケ違う?
H0644  00:37:14.97–00:37:17.69  やばいよねやべえだろビスケ違う
C0606  00:37:18.20–00:37:20.60  先生が読んだ同人誌の話でしょ
H0645  00:37:18.57–00:37:20.73  先生が読んだ同人誌の話でしょ
C0607  00:37:22.11–00:37:29.00  裸のビーすけが出てくるの嫌やわ芋繊そんなのあるかな芋繊完全にしてよう
H0646  00:37:22.33–00:37:27.29  裸のビスケが出てくるの嫌やわ芋せんそんなのあるかな
C0608  00:37:30.28–00:37:34.68  わ何だあれ犬に餌あげてなかったっけうわ何だか忘れたわ
H0647  00:37:30.81–00:37:32.73  んだあれ、犬に餌あげてなかったっけ?
H0648  00:37:33.39–00:37:35.39  うわ、なんだか忘れたわ。
C0609  00:37:35.24–00:37:42.28  えっとあの草原でさいつもいるさなあ男の人草原でいつもいる男の人何か違くない?
H0649  00:37:35.55–00:37:38.91  えっと、あの、草原でさ、いつもいるさなあ、
H0650  00:37:38.91–00:37:39.95  男の人。
H0651  00:37:40.27–00:37:42.59  草原でいつもいる男の人違くない?
C0610  00:37:42.52–00:37:48.44  何かあの柔道やってるみたいなうわ忘れたわ何だっけ?
H0652  00:37:42.67–00:37:43.31  なんか、あの
H0653  00:37:43.95–00:37:46.75  柔道やってるみたいな、うわ、忘れたな
H0654  00:37:47.79–00:37:49.23  でも裸じゃないな、そいつ。
C0611  00:37:48.67–00:37:49.56  そいつ。
H0655  00:37:49.47–00:37:50.67  裸じゃないかも。
C0612  00:37:49.56–00:37:50.52  裸じゃないかも。
H0656  00:37:50.75–00:37:52.19  え、目が死んでる?
C0613  00:37:50.76–00:37:51.64  え、目が死んでる。
H0657  00:37:52.51–00:37:55.23  これはリスナーが一番詳しいからナックルだって。
C0614  00:37:52.52–00:37:54.68  これはリスナーが一番詳しいから、ナックルだって。
C0615  00:37:55.24–00:37:55.96  あ、ナックル。
H0658  00:37:55.39–00:37:58.67  あ、ナックルナックルね、ナックルかナックルね。
C0616  00:37:55.96–00:37:57.00  あ、ナックル。
C0617  00:37:57.08–00:37:57.80  ナックルか。
C0618  00:37:58.04–00:37:58.52  ナックルね。
C0619  00:37:58.52–00:37:59.48  グリードアイランドじゃない。
H0659  00:37:58.75–00:37:59.39  ヒードアイランド
C0620  00:37:59.48–00:38:00.76  グリードアイランド違うわ。
H0660  00:37:59.79–00:38:00.91  リードアイランド違うわ。
```

#### T00:38

```text
C0621  00:38:00.76–00:38:02.44  ナックルありへんだけどな、普通に。
H0661  00:38:00.99–00:38:02.75  ナックルありへんだけどな、普通に。
H0662  00:38:02.83–00:38:03.95  うん知らない、誰?
C0622  00:38:02.84–00:38:03.72  知らない、誰。
C0623  00:38:04.36–00:38:05.08  ナックル。
H0663  00:38:04.76–00:38:07.24  ラックル、あ、そうそうそうそうそうそうそうそう、
C0624  00:38:05.08–00:38:07.24  あ、そうそうそうそうそうそう、これ。
H0664  00:38:07.24–00:38:07.80  これ。
C0625  00:38:07.64–00:38:09.72  それグリードアイランドじゃないけどね、全く。
H0665  00:38:07.96–00:38:09.96  それグリーンアイランドじゃないけどね、全く。
C0626  00:38:09.96–00:38:11.32  あ、違う、ありへんね、それ。
H0666  00:38:10.60–00:38:11.48  ありへんね、それ
H0667  00:38:12.12–00:38:12.28  か
C0627  00:38:12.52–00:38:12.76  うん。
C0628  00:38:13.96–00:38:17.08  うわ、脳みそをいじられてるやつとかしか覚えてねえな。
H0668  00:38:14.04–00:38:17.32  うわ、脳みそをいじられてるやつとかしか覚えてねえな。
C0629  00:38:17.24–00:38:18.52  さあ、それもありへんやん。
H0669  00:38:17.40–00:38:18.76  そう、それもあり変やもん。
C0630  00:38:18.92–00:38:19.80  完全にありへん。
H0670  00:38:19.08–00:38:21.88  完全にありへんありへん好きだわ。
C0631  00:38:19.80–00:38:21.24  ありへん、ありへん好きだわ。
H0671  00:38:22.20–00:38:24.12  ありすぎ絶対知らないじゃん
C0632  00:38:22.76–00:38:23.96  絶対知らないじゃん。
C0633  00:38:25.96–00:38:27.88  でもあそこの記憶が鮮明。
H0672  00:38:26.36–00:38:28.36  あそこの記憶が鮮明。
C0634  00:38:28.60–00:38:29.24  マジで。
H0673  00:38:28.84–00:38:29.96  マジで。
C0635  00:38:29.32–00:38:29.80  確かにな。
C0636  00:38:29.88–00:38:31.00  一番最後の方だから。
H0674  00:38:30.04–00:38:31.08  一番最後の方だから
C0637  00:38:31.00–00:38:32.92  うわ、飲みすじらいさん誰だっけ?
H0675  00:38:31.80–00:38:34.36  飲みすじらいさん誰だっけピッコロみたいな名前の。
C0638  00:38:32.92–00:38:34.20  ピッコロみたいな名前の。
C0639  00:38:34.92–00:38:37.16  あー、あの弓弓矢のやつね。
H0676  00:38:35.24–00:38:37.40  あー、あの弓弓矢のやつね。
C0640  00:38:37.32–00:38:37.96  ポックルポックル。
H0677  00:38:37.48–00:38:38.04  ポックルック。
C0641  00:38:37.96–00:38:38.68  あ、ポックルだ。
H0678  00:38:38.12–00:38:39.24  あ、ポックルだ。
C0642  00:38:38.68–00:38:39.40  うん。
H0679  00:38:39.32–00:38:45.32  うん、マジでハンターハンター読まないともう募集して意味なくなってるわ。
C0643  00:38:41.88–00:38:44.68  マジでハンター×ハンター読まないともう募集した意味なくなってるわ。
C0644  00:38:46.36–00:38:47.00  バフ切れてる。
H0680  00:38:46.44–00:38:47.32  バフ切れてる。
C0645  00:38:47.00–00:38:49.48  めっちゃ見てたけど、覚えてねえよ。
H0681  00:38:47.80–00:38:50.60  めっちゃ見てきたけど、覚えてねえマジで覚えてねえわ
C0646  00:38:49.48–00:38:50.60  マジで覚えてねえわ。
C0647  00:38:51.24–00:38:52.04  なんか突然
H0682  00:38:51.32–00:38:53.56  なんか突然ハンターみたいな。
H0683  00:38:54.20–00:38:56.28  突然死んだ女の子いなかった?
C0648  00:38:54.44–00:38:55.56  死んだ女の子いなかった?
C0649  00:38:56.34–00:38:56.90  誰だろう?
H0684  00:38:56.44–00:38:58.52  誰だろう大体突然死ぬ
C0650  00:38:59.30–00:39:01.14  突然死んだ女の子。
H0685  00:38:59.64–00:39:06.36  突然死んだ女の子死ぬのみたいなさ、山の中ざっくりしすぎてない。
```

#### T00:39

```text
C0651  00:39:03.22–00:39:04.74  雑にしすぎてな。
C0652  00:39:04.98–00:39:06.82  蜂の子じゃねえ。
C0653  00:39:07.14–00:39:07.94  蜂
H0686  00:39:07.45–00:39:07.69  そうか
H0687  00:39:09.21–00:39:11.77  8で、あの、蛇に殺されて、蛇に殺されたんで、
C0654  00:39:09.30–00:39:12.18  で蛇に殺されたのって蛇じゃねえか。
H0688  00:39:11.77–00:39:12.49  蛇じゃねえか。
C0655  00:39:12.98–00:39:13.54  あれね。
H0689  00:39:13.29–00:39:15.53  あれ死に方すんだっけ名前忘れた
C0656  00:39:15.54–00:39:16.50  あれね。
C0657  00:39:16.66–00:39:17.38  ポンズだって。
H0690  00:39:16.89–00:39:21.05  ポン酢だってポン酢あポンズ、ポンズポンズポンペアの子ね。
C0658  00:39:17.38–00:39:18.18  ポンズ。
C0659  00:39:18.34–00:39:19.22  ポンズかポンズか。
C0660  00:39:19.46–00:39:20.18  ポンズいったな。
C0661  00:39:21.06–00:39:21.86  確かにネタバレだと。
H0691  00:39:21.13–00:39:23.45  確かにネタバレだとえリサは読んでないの?
C0662  00:39:21.86–00:39:22.82  え、リサは読んでないの?
C0663  00:39:23.94–00:39:25.54  あのうち、あのアニメス。
H0692  00:39:24.09–00:39:25.93  あのチアのアニメス。
C0664  00:39:25.78–00:39:27.30  ああ、はいはいはいはい。
H0693  00:39:26.09–00:39:27.37  ああ、はいはいはいはい
C0665  00:39:28.90–00:39:30.26  あれのグリーンアイランド編まで。
H0694  00:39:29.05–00:39:30.65  あれのグリーンアイランド編マネ。
C0666  00:39:32.02–00:39:37.22  9番のアニメ面白いよ9番見てみたいんだよなクラピカがめっちゃイケメンだから、
H0695  00:39:32.25–00:39:33.85  吸盤のアニメ面白いよ。
H0696  00:39:34.09–00:39:35.53  そう、9番見てみたいんだよな。
H0697  00:39:35.61–00:39:36.17  クラピカがめっちゃ
H0698  00:39:36.50–00:39:39.62  めっちゃイケメンだから、それだけ見たいへーイケメンなんだ
C0667  00:39:37.22–00:39:39.46  それだけ見たいへえイケメンなんだ
C0668  00:39:39.86–00:39:43.78  何か9番の方がイケメン度高い何かクラピカめっちゃ人気だよな
H0699  00:39:40.10–00:39:44.10  なんか吸盤の方がイケメン度高いなんかクラピカめっちゃ人気だよな
C0669  00:39:44.66–00:39:47.30  えっ分かるクラピカああいうの女子好きだよ。
H0700  00:39:44.74–00:39:47.86  えわかる、クラピカの女子好きだよ。
C0670  00:39:48.10–00:39:49.94  女子が好きなのってキルアじゃないんだ。
H0701  00:39:48.34–00:39:51.30  女子が好きなのってキラーじゃないんだ、私はキラーが好きです
C0671  00:39:49.94–00:39:51.14  私はキルアが好きです。
C0672  00:39:53.30–00:39:56.66  親父ならまあまあまあまあどっちもイルミーの方が好きだけど、
H0702  00:39:53.30–00:39:53.78  親父だらけ
H0703  00:39:55.30–00:39:57.70  イルミーの方が好きだけど、キラーより
C0673  00:39:56.66–00:39:57.46  キルアより
C0674  00:39:58.50–00:40:04.74  えっあれがいい音が聞こえるおばさんああおばさんじゃないよ小麦?
H0704  00:39:58.74–00:39:59.62  多分あれがいい
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 00:40–00:50

[00:40](#t0040) · [00:41](#t0041) · [00:42](#t0042) · [00:43](#t0043) · [00:44](#t0044) · [00:45](#t0045) · [00:46](#t0046) · [00:47](#t0047) · [00:48](#t0048) · [00:49](#t0049)

#### T00:40

```text
H0705  00:40:00.26–00:40:02.10  音が聞こえるおばさん。
H0706  00:40:02.26–00:40:04.74  ああおばさんじゃないよ。
C0675  00:40:05.06–00:40:06.02  小麦じゃない。
H0707  00:40:05.30–00:40:07.62  小麦じゃない戦慄じゃないの?
C0676  00:40:06.10–00:40:07.30  え、旋律じゃないの。
C0677  00:40:07.46–00:40:08.50  あ、旋律だ。
H0708  00:40:07.78–00:40:10.90  あ、戦慄だ戦慄って女なの?
C0678  00:40:08.82–00:40:10.34  旋律って女なの。
C0679  00:40:11.06–00:40:11.86  え、男なの。
H0709  00:40:11.06–00:40:12.26  え、男なの?
C0680  00:40:12.26–00:40:13.06  あれ、女です。
H0710  00:40:12.42–00:40:16.42  あれ女ですなんか呪いであの姿になってんじゃないの
C0681  00:40:13.14–00:40:14.26  なんか呪いで。
C0682  00:40:14.26–00:40:14.82  女だった。
C0683  00:40:14.82–00:40:15.06  そう
C0684  00:40:17.62–00:40:18.18  そうそう。
H0711  00:40:17.86–00:40:20.82  そうそうあれあの人いいなんかちょっと強そう
C0685  00:40:18.34–00:40:20.66  あの、あの人いい、なんかちょっと強そう。
C0686  00:40:26.10–00:40:28.66  でも、幻影旅団の団長が一番人気そうじゃない、
H0712  00:40:26.10–00:40:33.38  でも現旅団の団長が一番人気そうじゃない女子人気うわ確かにもう顔クソクラ顔いいしな
C0687  00:40:28.66–00:40:29.38  女子人気。
C0688  00:40:29.38–00:40:30.82  いや、確かに、もう。
C0689  00:40:31.22–00:40:31.62  顔。
C0690  00:40:31.70–00:40:32.34  そう、クララ。
C0691  00:40:32.42–00:40:33.06  顔いいしな。
C0692  00:40:33.62–00:40:34.02  うん。
C0693  00:40:34.74–00:40:36.42  なんかちょっと影あるし。
H0713  00:40:34.82–00:40:36.42  なんかちょっと影あるし。
H0714  00:40:37.11–00:40:37.35  暑い。
C0694  00:40:37.32–00:40:38.76  確かにクロロ熱い
H0715  00:40:37.51–00:40:39.35  確かにクロラ熱い。
C0695  00:40:40.36–00:40:41.72  リモセンは誰が好きなのよ。
H0716  00:40:40.47–00:40:42.39  レモン線は誰が好きなのよ。
C0696  00:40:42.68–00:40:44.36  だから裸になったビスケでしょ
H0717  00:40:42.87–00:40:44.47  だから裸になったビスケでしょ?
H0718  00:40:44.55–00:40:44.87  うん
C0697  00:40:46.44–00:40:51.16  マニアックなのやめてマジで原作界から取り出してくんのやめて。
H0719  00:40:46.71–00:40:48.31  マニアックなのやめてマジ
H0720  00:40:49.19–00:40:51.43  原作外から取り出してくんのやめて。
C0698  00:40:53.32–00:40:54.04  最悪。
H0721  00:40:53.67–00:40:54.47  最悪。
C0699  00:40:54.52–00:40:57.40  ウィング好きだったウィングマジ分かんない
H0722  00:40:54.71–00:40:55.83  ウイング好きやったウイング。
H0723  00:40:56.63–00:40:57.59  マジわかんない。
H0724  00:40:57.67–00:41:02.15  え、女の子から聞くこのキャラ好きは結構なんか分かるけど。
C0700  00:40:57.80–00:41:01.72  女の子から聞くこのキャラ好きは結構何か分かるけど
```

#### T00:41

```text
C0701  00:41:02.92–00:41:05.32  男目線の好きなキャラは分かんない
H0725  00:41:03.11–00:41:04.71  男目線の好きなキャラ
H0726  00:41:05.51–00:41:05.99  に似てるわ。
C0702  00:41:06.44–00:41:08.28  ウィングって誰だっけウィング?
H0727  00:41:06.76–00:41:08.52  ウィングって誰だっけ、ウィング。
C0703  00:41:08.48–00:41:10.64  ウィングってなんか念をね教えてくれる人がゴンたち。
H0728  00:41:08.60–00:41:10.44  ウイングってなんか念をね、教えてくれる人、
H0729  00:41:10.44–00:41:10.92  ボンたちに
C0704  00:41:11.52–00:41:13.28  ああ、この人ね。
H0730  00:41:12.60–00:41:13.24  この人ね
C0705  00:41:14.56–00:41:16.00  この人いいよね。
H0731  00:41:14.76–00:41:18.20  この人いいよねちょっとあれだよね、なんだろう、
C0706  00:41:16.08–00:41:18.64  ちょっとあれだよね、なんだろう、色気あるよね。
H0732  00:41:18.20–00:41:18.92  色気あるよね。
C0707  00:41:18.88–00:41:21.68  そう、初めて出てきた時、こいつかっけえなってなったわ。
H0733  00:41:19.00–00:41:22.12  そう、初めて出てきた時、こいつかっけえなってなったわ。
C0708  00:41:21.92–00:41:23.12  待って、マジで覚えてない。
C0709  00:41:23.12–00:41:23.92  この人いた?
C0710  00:41:25.20–00:41:26.24  いたいたいたいた。
H0734  00:41:25.24–00:41:26.20  いたいたいたいた
C0711  00:41:26.32–00:41:28.08  あの、めっちゃレオリオじゃない?
H0735  00:41:27.16–00:41:30.12  めっちゃレオリオじゃない雰囲気天空闘技場みたいな
C0712  00:41:28.08–00:41:28.64  雰囲気。
C0713  00:41:28.64–00:41:29.92  天空闘技場みたいな。
C0714  00:41:30.48–00:41:32.56  ああ、確かにめっちゃレオリオやわ。
H0736  00:41:31.00–00:41:34.04  確かにめっちゃレオリオやわレオリオか俺。
C0715  00:41:32.72–00:41:33.60  レオリオか、俺。
C0716  00:41:34.24–00:41:34.72  確かにな。
H0737  00:41:34.65–00:41:41.61  確かになレオリーのあのノリ欲しいものぶん殴るだよ減するゲーム原するやばいいいな減数。
C0717  00:41:35.04–00:41:36.16  レオリオのあの能力欲しい。
C0718  00:41:36.16–00:41:37.76  レオリオかゲンスルーだよ、ゲンスルー。
C0719  00:41:38.00–00:41:39.92  ゲンスルーやばい。
C0720  00:41:40.16–00:41:41.28  いいな、ゲンスルー。
C0721  00:41:41.84–00:41:42.56  やりてえ。
H0738  00:41:42.09–00:41:44.17  やりてえヶ月爆発させてえもんな
C0722  00:41:42.68–00:41:44.12  か月爆発させてもんな。
C0723  00:41:46.36–00:41:47.48  か月の頭吹き飛ばして。
H0739  00:41:46.57–00:41:47.77  月頭吹き飛ばして
C0724  00:41:49.48–00:41:51.56  暗黒大陸編マジで読んでないわ、俺。
H0740  00:41:49.77–00:41:51.85  暗黒大陸編マジで読んでないわ俺。
C0725  00:41:51.72–00:41:53.64  いや、本当に、てか読まないとな。
H0741  00:41:51.93–00:41:54.09  いや、本当にてか読まないとな。
H0742  00:41:54.25–00:41:56.57  知らねえよ暗黒大陸ぐらいで
C0726  00:41:54.84–00:41:57.80  暗黒大陸ぐらいで読んでないんだよな。
H0743  00:41:57.21–00:41:57.93  読んでないんだよな。
C0727  00:41:57.96–00:41:59.32  え、それアニメにないやつ。
H0744  00:41:58.01–00:41:59.61  え、それアニメにないやつ?
C0728  00:41:59.64–00:42:00.44  アニメないんじゃね。
H0745  00:41:59.69–00:42:00.49  アニメないんじゃね?
```

#### T00:42

```text
C0729  00:42:00.44–00:42:01.08  あ、あんのかな。
H0746  00:42:00.57–00:42:03.29  あんのかなえ今現在進行形で連載
C0730  00:42:01.64–00:42:04.04  え、今現在進行形で連載してるの何。
C0731  00:42:04.04–00:42:04.92  今暗黒大陸。
H0747  00:42:04.24–00:42:05.20  今、暗黒大陸
C0732  00:42:04.92–00:42:06.92  暗黒大陸編がずっと続いてる。
H0748  00:42:06.00–00:42:07.60  がずっと続いてるんだ
C0733  00:42:07.80–00:42:09.56  え、読もうかな、漫画。
H0749  00:42:09.20–00:42:09.60  漫画
C0734  00:42:10.12–00:42:12.52  王位継承編ガチで小説ぐらい文字数ある。
H0750  00:42:10.24–00:42:13.20  王位継承編、ガチで小説ぐらい文字数がある。
C0735  00:42:13.24–00:42:14.12  やばいよなんだよな。
H0751  00:42:13.36–00:42:18.00  やばい読みなんだよなそれで俺読むのをやめちゃったんだよわかるうちも寝落ちしたんだよな、
C0736  00:42:14.12–00:42:16.04  それで俺読むのをやめちゃったんだよな。
C0737  00:42:16.04–00:42:16.52  いや、わかる。
C0738  00:42:16.52–00:42:18.60  うちも寝落ちしたんだよな、文字多くて。
H0752  00:42:18.00–00:42:19.12  文字多くて。
C0739  00:42:19.48–00:42:20.52  めちゃめちゃ面白い。
H0753  00:42:19.60–00:42:20.96  めちゃめちゃ面白い。
C0740  00:42:21.08–00:42:22.52  疲れるってやめちゃったんだよ。
H0754  00:42:21.28–00:42:22.24  疲れるつってやめちゃ
H0755  00:42:22.24–00:42:22.56  ったんだよね。
C0741  00:42:22.52–00:42:23.32  絶対読んだほうがいい。
H0756  00:42:22.64–00:42:23.76  絶対読んだ方がいい。
C0742  00:42:23.64–00:42:25.56  人生九割損してるから、あれ読まない。
H0757  00:42:23.84–00:42:25.68  人生9割損してるから、あれ読まない。
C0743  00:42:25.56–00:42:26.28  いや、そんなことない。
H0758  00:42:25.76–00:42:27.28  いや、そんなこと読まないと。
C0744  00:42:26.28–00:42:27.00  読まないと。
C0745  00:42:27.64–00:42:29.40  でも、今読んでもさ、その、なんていうの、
H0759  00:42:27.68–00:42:29.60  でもさ、今読んでもさ、そのなんて言うの?
C0746  00:42:29.40–00:42:32.12  また続き出た時にさ、複雑だから忘れちゃうじゃん。
H0760  00:42:29.68–00:42:32.00  また続き出た時にさ、複雑だから忘れちゃうじゃん。
C0747  00:42:32.44–00:42:33.32  そうなんだよな。
H0761  00:42:32.64–00:42:35.84  そうなんだよな?
C0748  00:42:33.40–00:42:34.84  そう、本当にそうなんだよ。
C0749  00:42:36.36–00:42:38.04  もう、終わってから読んだほうがいいな。
H0762  00:42:36.48–00:42:38.24  もう終わってから読んだ方がいいな。
C0750  00:42:38.20–00:42:39.08  そう、終わってから読み。
H0763  00:42:38.32–00:42:43.28  そう、終わってから読みそうかわかんないからでも終わるのかわかんないんだよ。
C0751  00:42:39.80–00:42:40.92  でも、終わるのかわかんないんだよ。
C0752  00:42:42.75–00:42:43.16  それは。
C0753  00:42:43.16–00:42:43.72  あれ知ってる。
H0764  00:42:43.36–00:42:44.40  あれ知ってる?
C0754  00:42:44.28–00:42:45.08  あのさ。
H0765  00:42:44.56–00:42:48.24  あのさ、昔の侍じゃないけどさ、あの
C0755  00:42:45.46–00:42:50.66  昔の侍じゃないけどさ、あの双子のさ、双子じゃない、
H0766  00:42:48.40–00:42:53.28  双子のさ、双子じゃない、顔が似てる人を王様にしようとしてさ
C0756  00:42:50.66–00:42:54.90  顔が似てる人を王様にしようとしてさ、あれ?
H0767  00:42:54.56–00:42:55.84  あれ、キングダム?
C0757  00:42:54.90–00:42:55.54  キングダム?
C0758  00:42:55.78–00:42:56.10  そう!
H0768  00:42:55.92–00:42:56.08  そう
C0759  00:42:56.50–00:42:57.14  キングダム!
H0769  00:42:56.72–00:42:57.28  キングダム
C0760  00:42:57.94–00:42:58.98  俺めっちゃ見てるよ。
H0770  00:42:58.08–00:43:02.08  俺めっちゃ似てるようちもキングダムめっちゃ70巻ぐらいまでは読んだ。
C0761  00:42:59.22–00:43:02.02  うちもキングダムめっちゃ70巻ぐらいまでは読んだ。
```

#### T00:43

```text
C0762  00:43:02.42–00:43:08.18  ラブマンめっちゃ読んだのにさ、最新巻出てみようと思ったら内容何も覚えてなかった。
H0771  00:43:02.67–00:43:04.19  ラジオめっちゃ読んだのに
H0772  00:43:05.47–00:43:08.59  最新刊出てみようと思ったら、内容何も覚えてなかった。
C0763  00:43:08.58–00:43:11.22  いやそう、だからそれになるから今読んでない。
H0773  00:43:08.67–00:43:11.47  いや、そうだから、それになるから今読んでない。
C0764  00:43:11.38–00:43:12.65  いやそうなんだよな。
H0774  00:43:11.55–00:43:15.47  いや、そうなんだよな何十巻とかなってことマジ忘れるんや。
C0765  00:43:13.14–00:43:15.30  何十巻とかなってくるとマジ忘れるんや。
C0766  00:43:15.30–00:43:17.14  終わってないとそうなっちゃうよね。
H0775  00:43:15.55–00:43:16.91  終わってないとそうなっちゃう
H0776  00:43:16.91–00:43:17.55  よね。
H0777  00:43:17.63–00:43:20.35  ラムキングダムは特に内容忘れやすい気がする。
C0767  00:43:18.68–00:43:20.20  特に内容忘れやすい気がする。
C0768  00:43:20.20–00:43:23.72  キングダム誰が死んで誰が生きてるのかはマジでわかんなくなる。
H0778  00:43:20.43–00:43:23.95  キングダム誰が死んで誰が生きてんのかマジでわかんなくなる。
C0769  00:43:24.36–00:43:29.80  戦闘シーン中心だからその話の流れってよりは戦闘系だから忘れやすい。
H0779  00:43:24.59–00:43:27.39  戦闘シーン中心だから、その話の流れってよりは
H0780  00:43:28.35–00:43:29.95  戦闘系だから忘れやすい。
C0770  00:43:30.52–00:43:31.72  でもあれ面白くない?
H0781  00:43:30.74–00:43:34.10  でも、あれ面白くないすごい面白いキングダムおもろい
C0771  00:43:31.80–00:43:32.20  すごい。
C0772  00:43:32.52–00:43:33.00  面白い。
C0773  00:43:33.08–00:43:34.20  キングダムは面白い。
C0774  00:43:39.00–00:43:40.76  いや、かげつキングダム誰好きなん?
H0782  00:43:39.14–00:43:41.06  や、ヶ月キングダム誰好きなん?
C0775  00:43:41.00–00:43:41.64  それで言うと。
H0783  00:43:41.14–00:43:41.86  それで言うと
C0776  00:43:44.44–00:43:47.96  キングダムはさすがに王毅が一番人気なんじゃん。
H0784  00:43:44.74–00:43:48.10  キングダムはさすがに大きが一番人気なんちゃう
C0777  00:43:48.60–00:43:49.64  やっぱ王毅が。
H0785  00:43:48.74–00:43:51.62  やっぱ大きなガリオガリオガリオガリオ?
C0778  00:43:49.64–00:43:50.20  ガリオ?
C0779  00:43:50.60–00:43:50.92  ガリオ?
C0780  00:43:50.92–00:43:51.32  ガリオ?
C0781  00:43:51.56–00:43:51.88  ガリオ?
C0782  00:43:52.28–00:43:52.60  ガリオ?
C0783  00:43:53.16–00:43:53.64  ガリオ?
H0786  00:43:53.38–00:43:54.26  ガリオ?
C0784  00:43:54.36–00:43:55.40  ガリオっていんの?
H0787  00:43:54.58–00:43:55.86  ガリオっていんの?
C0785  00:43:55.56–00:43:59.48  タリオタリオタリオタリオタリオって誰だっけ?
H0788  00:43:57.94–00:43:58.42  タリオ?
H0789  00:43:58.50–00:44:00.10  タリオって誰だっけ?
```

#### T00:44

```text
C0786  00:44:01.40–00:44:02.68  みんな覚えてないやん
H0790  00:44:01.90–00:44:02.94  みんな覚えてないや
C0787  00:44:04.04–00:44:09.80  何だタリオタリオタリオってやついんだよねそれはさ何国何国の武将なの?
H0791  00:44:04.22–00:44:04.54  なんだ
H0792  00:44:05.58–00:44:05.98  リオ?
H0793  00:44:06.86–00:44:07.34  ってやつだよね
C0788  00:44:09.88–00:44:15.64  あの戦国戦国戦国戦国なんか名前がなんか戦国っぽくなくない?
H0794  00:44:10.70–00:44:13.66  戦国戦国戦国戦国なんか名前
H0795  00:44:14.30–00:44:15.98  なんか戦国っぽくなくない?
C0789  00:44:15.88–00:44:16.60  適当じゃね?
H0796  00:44:16.06–00:44:16.78  適当じゃね?
C0790  00:44:16.92–00:44:17.72  適当だなこいつ
H0797  00:44:17.10–00:44:21.10  適当だなこいつ結構結構見てきたんだよねキングダム。
C0791  00:44:18.92–00:44:22.44  結構見てきたんだよねキングダムああじゃあ最新刊のこと?
H0798  00:44:21.34–00:44:22.70  ああ、じゃあ最新刊ってこと?
C0792  00:44:22.76–00:44:25.00  あそう割と見てるから見てないじゃん
H0799  00:44:22.78–00:44:23.98  あ、そう、割と見てるから
H0800  00:44:25.58–00:44:26.38  絶対見てねえ。
C0793  00:44:26.18–00:44:27.86  ちょっと海外の地位入ってそうじゃない?
H0801  00:44:26.46–00:44:28.86  ちょっと海外の血入ってそうじゃないタリオ。
C0794  00:44:27.86–00:44:28.89  タリオ。
C0795  00:44:28.90–00:44:29.62  タリオ、海外。
C0796  00:44:30.02–00:44:32.10  カタカナ以外でタリオ書けない。
H0802  00:44:31.92–00:44:32.56  かけないよね
C0797  00:44:34.10–00:44:36.50  絶対いないから、大体漢字一文字とか。
H0803  00:44:34.48–00:44:36.80  絶対いないから、大体漢字1文字とか
C0798  00:44:36.50–00:44:40.18  漢字一文字でタリオを表現できないわ。
H0804  00:44:38.00–00:44:40.32  漢字1文字でタリオを表現できないわ
C0799  00:44:42.98–00:44:43.62  タリオって
H0805  00:44:43.20–00:44:43.84  タリオってな
C0800  00:44:44.66–00:44:44.74  何?
C0801  00:44:44.82–00:44:46.18  どこから生まれたやつなの?
H0806  00:44:45.76–00:44:49.20  るやつそれはさ、どういう戦い方すんのタリオは。
C0802  00:44:46.18–00:44:48.34  それはさ、どういう戦い方するの?
C0803  00:44:48.34–00:44:48.82  タリオは。
C0804  00:44:49.22–00:44:52.10  なんかめちゃくちゃ長い剣持って戦うんだよね。
H0807  00:44:49.44–00:44:52.56  なんかめちゃくちゃ何回剣持って戦うんだよね。
C0805  00:44:52.82–00:44:53.70  魔法系ではない?
H0808  00:44:53.04–00:44:54.80  魔法系だよね、どっちかというと。
C0806  00:44:53.70–00:44:54.26  どっちかっていうと。
H0809  00:44:54.88–00:44:55.68  魔法系だよね。
C0807  00:44:55.54–00:44:57.06  魔法系って何?
H0810  00:44:55.84–00:44:57.60  魔法系って何?
C0808  00:44:57.62–00:44:59.06  そんなやついたっけ?
H0811  00:44:57.92–00:44:59.52  そんなやついたっけ?
```

#### T00:45

```text
C0809  00:45:00.32–00:45:01.92  逆に魔法系いたか?
H0812  00:45:00.48–00:45:02.08  逆に魔法系いたか?
C0810  00:45:03.76–00:45:05.92  違う漫画の話してるだろ絶対。
H0813  00:45:04.13–00:45:06.13  違う漫画の話してるだろ絶対。
H0814  00:45:06.21–00:45:09.01  何の話してんだよお前キングダムしてるよね、
C0811  00:45:07.92–00:45:09.44  キングダムしてるよ多分みんなより。
H0815  00:45:09.01–00:45:09.73  多分みんなより。
C0812  00:45:09.76–00:45:09.92  え?
H0816  00:45:09.81–00:45:11.33  え、ボールだねお前それだから。
C0813  00:45:11.36–00:45:14.80  じゃあもしかして後半魔法系になるってこと?
H0817  00:45:11.49–00:45:15.09  じゃもしかして後半魔法系になるってこと?
C0814  00:45:15.29–00:45:15.60  いや
C0815  00:45:16.88–00:45:18.08  違う。
C0816  00:45:18.40–00:45:19.76  明治出てくんのこれ。
H0818  00:45:19.09–00:45:19.81  出てくんのこれ。
H0819  00:45:19.89–00:45:23.57  お前だから違う違う戦後いいよ、もうお前時代は。
C0817  00:45:20.88–00:45:22.48  戦後いいよもうお前。
H0820  00:45:23.65–00:45:26.29  え、キングダム完結したら教えて。
C0818  00:45:24.08–00:45:26.08  キングダム完結したら教えて。
C0819  00:45:26.40–00:45:27.68  完結したら読むわ。
H0821  00:45:26.61–00:45:27.97  完結したら読むわ。
C0820  00:45:27.92–00:45:29.44  あ、オッケーオッケーオッケー。
H0822  00:45:28.13–00:45:29.97  オッケー、オッケー、オッケーしそう?
C0821  00:45:29.44–00:45:29.84  しそう?
C0822  00:45:29.84–00:45:30.80  雰囲気的に。
H0823  00:45:30.13–00:45:31.01  雰囲気的に。
C0823  00:45:31.04–00:45:32.47  いやまあでもほぼ終盤かな今。
H0824  00:45:31.09–00:45:32.61  いや、まあでもほぼ終盤かな、今。
H0825  00:45:32.94–00:45:34.46  あ、もしあ、そうなんだ。
C0824  00:45:33.24–00:45:34.12  あ、そうなんだ。
C0825  00:45:34.44–00:45:35.88  で、好きなのはAPタリオね。
H0826  00:45:34.54–00:45:36.14  で、好きなのはapタリオね
C0826  00:45:37.08–00:45:37.40  え、
H0827  00:45:37.82–00:45:37.90  弱
C0827  00:45:38.68–00:45:40.04  弱いAPタリオ。
H0828  00:45:39.10–00:45:40.54  いapタリオ。
C0828  00:45:41.48–00:45:42.60  弱そうすぎない、なんか。
H0829  00:45:41.66–00:45:43.26  弱そうすぎないなんか。
C0829  00:45:43.64–00:45:44.36  なるほどね。
H0830  00:45:43.82–00:45:45.18  なるほどね、覚えとくわ。
C0830  00:45:44.44–00:45:45.00  覚えとくわ。
C0831  00:45:45.25–00:45:47.24  え、キングダムハーツの話してる?
H0831  00:45:45.42–00:45:47.82  え、キングダムハーツの話してる?
C0832  00:45:48.12–00:45:48.28  え?
H0832  00:45:48.14–00:45:48.78  え?
C0833  00:45:49.08–00:45:49.24  え?
H0833  00:45:49.10–00:45:49.50  え?
C0834  00:45:49.56–00:45:49.80  え?
H0834  00:45:49.58–00:45:50.14  え?
C0835  00:45:49.96–00:45:50.92  キングダムハーツ?
H0835  00:45:50.22–00:45:52.78  キングダムハーツそんなわけないでしょそれは
C0836  00:45:51.00–00:45:52.20  そんなわけないでしょ。
C0837  00:45:52.20–00:45:56.27  それは、キングダムハーツの話してたらやばいよ。
H0836  00:45:53.90–00:45:56.46  これでキングダムハーツの話してたらやばいよ
C0838  00:45:56.84–00:45:58.36  アンジャッシュとかの騒ぎじゃない?
H0837  00:45:57.10–00:45:58.46  アンジャッシュとかやっぱ騒ぎじゃない?
H0838  00:45:58.62–00:46:01.34  わかる怖い怖いよ、ホラーになってる。
C0839  00:45:59.08–00:45:59.96  怖い、怖いよ。
C0840  00:45:59.96–00:46:00.84  ホラーになってる。
```

#### T00:46

```text
C0841  00:46:01.64–00:46:02.28  怖いな。
H0839  00:46:01.82–00:46:03.90  怖いな本当にいるのタリオ。
C0842  00:46:02.36–00:46:03.32  え、本当にいるの?
C0843  00:46:03.32–00:46:03.80  タリオ。
C0844  00:46:04.12–00:46:05.00  キングダムハーツ。
H0840  00:46:04.47–00:46:06.71  キングダムいない調べるよ。
C0845  00:46:05.82–00:46:09.58  調べるよじゃあねえキングのネタバレだから
H0841  00:46:06.79–00:46:07.11  じゃあ
H0842  00:46:08.15–00:46:09.91  キングダムネタバレだから
H0843  00:46:11.19–00:46:14.79  海外最新刊あれこれあれなのかな、かなから来るのかなね、
C0846  00:46:12.06–00:46:13.82  あれこれあれなのかなかなかなくんのかな
C0847  00:46:14.46–00:46:19.18  ねえかなえさん待ち今かなえさんでもしばらくいないって言っててもなんかボイス取ってく
H0844  00:46:14.79–00:46:16.23  金井さん待ち今。
H0845  00:46:17.19–00:46:19.91  でもしばらくいないって言ってても、なんかボイス取ってくるって言ってましたか?
C0848  00:46:19.18–00:46:20.14  るって言っても先やっちゃう?
C0849  00:46:20.22–00:46:23.67  うん早くやれることやっとく早く行こう早く今何だろうなでも
H0846  00:46:20.39–00:46:22.15  うん、早くやれることやっとく?
H0847  00:46:22.23–00:46:24.07  結構早い今なんだろうなでも
C0850  00:46:25.42–00:46:32.14  中の人とかかね出てこないけど調べてもいねえじゃねえかよエピタリオ出てこないけど
H0848  00:46:25.59–00:46:27.19  中の人とかかね、やるって。
H0849  00:46:28.15–00:46:31.19  調べてもいねえじゃねえかよ、ピタリオ。
H0850  00:46:31.27–00:46:32.39  出てこないけど
C0851  00:46:32.78–00:46:33.66  調べても
H0851  00:46:33.03–00:46:34.15  調べても。
C0852  00:46:35.42–00:46:39.98  何だっけ西と東と内々とみたいなのあるんだよね確かそうそうそう。
H0852  00:46:35.79–00:46:38.91  なんだっけ、え、西塔東と内々みたいなのがあるんだよね、
H0853  00:46:38.99–00:46:39.23  確か
C0853  00:46:39.98–00:46:42.46  スプレッドシートに画像貼ってくれてる。
H0854  00:46:40.51–00:46:43.79  スプレッドシートに画像貼ってくれる画像貼って貼ってある
C0854  00:46:42.46–00:46:43.58  画像貼って貼ってある。
C0855  00:46:44.61–00:46:47.82  ナイナイトは人配置しないみたいだね。
H0855  00:46:44.91–00:46:48.35  内々は人配置しないみたいだね。
C0856  00:46:48.38–00:46:49.34  ナイナイトはいない。
H0856  00:46:48.51–00:46:48.67  ない
H0857  00:46:50.59–00:46:54.75  メイズメイズ上西塔東とナイナイト4つかな、
C0857  00:46:51.34–00:46:54.86  メイズ上、西と東とナイナイト4つかな、確か。
H0858  00:46:54.75–00:46:55.39  確か。
C0858  00:46:55.26–00:46:55.50  うん。
H0859  00:46:55.47–00:46:59.95  うんそうだよね、ないと無しだから
C0859  00:46:56.22–00:46:56.54  そうだよね。
C0860  00:46:58.38–00:46:59.82  で、ナイナイトなしだから、
```

#### T00:47

```text
C0861  00:47:01.50–00:47:02.78  他の3つで回す。
H0860  00:47:01.63–00:47:02.51  他の3つでも
H0861  00:47:04.43–00:47:07.39  141516に乗せるってことは多分そうだよね、
C0862  00:47:04.54–00:47:07.10  141516に乗せるってことだよね。
H0862  00:47:07.39–00:47:07.47  この
C0863  00:47:07.58–00:47:09.82  これが212で乗せるってことだよね。
H0863  00:47:08.35–00:47:11.39  212で乗せるってことやね、ひだ、左からてか西から
C0864  00:47:09.82–00:47:11.34  左からってか、西から。
C0865  00:47:11.92–00:47:14.48  一六が一番熱いってことは正面が一番熱く見れるってことだよね。
H0864  00:47:12.11–00:47:14.67  16が一番熱いってことは正面が一番熱く見れるってことよね。
C0866  00:47:15.52–00:47:16.56  正面とシャッターか。
H0865  00:47:15.63–00:47:17.15  正面とシャッターか。
C0867  00:47:17.51–00:47:18.08  うんうん。
H0866  00:47:17.63–00:47:18.11  うんうん
C0868  00:47:18.64–00:47:20.72  まあ裏口から出ないからってことだよね。
H0867  00:47:18.91–00:47:21.07  裏口から出ないからってことだよね、多分ね。
C0869  00:47:20.72–00:47:20.88  と。
C0870  00:47:21.76–00:47:24.00  ないないと、西と、メイズと。
H0868  00:47:21.95–00:47:24.11  ないないと2人メイクと
C0871  00:47:24.88–00:47:26.56  これガレージってマジどっから入るんだ。
H0869  00:47:24.99–00:47:26.91  これガレージってマジどっから入るんだ?
C0872  00:47:26.96–00:47:30.48  ガレージはこっからだけど、多分開いてないから。
H0870  00:47:27.15–00:47:30.99  ガレージはこっからだけど、多分開いてないからえですよね
C0873  00:47:30.48–00:47:31.44  え、ですよね。
C0874  00:47:31.68–00:47:32.08  うん。
C0875  00:47:32.64–00:47:34.08  始まらないと開かないと。
H0871  00:47:32.91–00:47:34.19  始まらないと開いてないんだ。
C0876  00:47:34.64–00:47:36.08  え、爆破させないといけないんじゃない。
H0872  00:47:34.70–00:47:36.30  え、爆破させないといけないんじゃない?
C0877  00:47:36.32–00:47:37.76  正面車詰めたりする。
H0873  00:47:36.38–00:47:37.90  これ正面車詰めたりする?
C0878  00:47:37.92–00:47:39.20  あ、受注する前にやって。
H0874  00:47:37.98–00:47:39.50  あ、受注する前にやってよ。
C0879  00:47:39.20–00:47:42.72  正面の車は詰まってない。
H0875  00:47:39.66–00:47:41.02  正面の車は
H0876  00:47:41.66–00:47:42.78  詰まってない。
C0880  00:47:42.72–00:47:44.96  爆破するんだったら。
H0877  00:47:43.10–00:47:47.02  爆破するんだったら、え、あれ通知行くってことでしょ?
C0881  00:47:45.34–00:47:46.78  え、あれ通知行くってことでしょう。
C0882  00:47:47.50–00:47:51.26  前やった時なんか車中に突っ込んで詰めてたような記憶。
H0878  00:47:48.46–00:47:51.42  やった時なんか車中に突っ込んで詰めてたような記憶。
C0883  00:47:51.26–00:47:54.46  え、メイズってさ、ここ開かないよね。
H0879  00:47:51.50–00:47:54.94  でもメイズってさ、ここ開かないよね。
H0880  00:47:56.38–00:47:59.10  お、ここ閉めてできるよね、メイズって確か。
C0884  00:47:56.86–00:47:58.78  ここ閉めてできるよね、メイズって確か。
C0885  00:47:59.18–00:47:59.74  開かねえや、なんか。
H0881  00:47:59.26–00:48:00.06  開かねえやなんか
```

#### T00:48

```text
C0886  00:48:00.86–00:48:03.34  こっちから行けはするんだよ。
H0882  00:48:01.18–00:48:03.74  こっちから行けはするんだよ。
C0887  00:48:03.66–00:48:04.30  ここの。
H0883  00:48:03.82–00:48:04.54  ここの。
C0888  00:48:05.02–00:48:07.50  ギミックを解いていくと、ここが開くようになって。
H0884  00:48:05.37–00:48:08.25  ギミックを解いていくと、ここが開くようになって、
C0889  00:48:08.46–00:48:10.62  で、そこ、そこが、あの。
H0885  00:48:08.57–00:48:12.89  で、そこ、そこが、あの、ガレージに続いてる
C0890  00:48:11.34–00:48:12.62  ガレージに続いてる。
C0891  00:48:13.02–00:48:13.42  なるほど。
H0886  00:48:13.29–00:48:16.89  その左の扉なるほどねえここって開けないこともできるよね。
C0892  00:48:13.42–00:48:13.98  左の扉。
C0893  00:48:13.98–00:48:14.62  なるほどね。
C0894  00:48:14.78–00:48:16.46  え、ここって開けないこともできるよね。
C0895  00:48:16.94–00:48:20.06  開けないことができるけど、通知が早くなるって感じですね。
H0887  00:48:17.05–00:48:17.37  開け
H0888  00:48:17.37–00:48:20.57  ないことができるけど、通知が早くなるって感じですね。
C0896  00:48:20.38–00:48:22.14  ああ、そうなんだ。
H0889  00:48:20.73–00:48:22.41  ああ、そうなんだ。
C0897  00:48:22.30–00:48:22.70  そう。
H0890  00:48:22.57–00:48:25.53  そう、私は開けなんかここを開けずに、あの、
C0898  00:48:22.86–00:48:27.66  私は開け、なんかここを開けずに、あのもうガレージ刺繍でやったかな。
H0891  00:48:25.53–00:48:28.17  もうガレージシシュでやったかな。
C0899  00:48:28.62–00:48:31.18  あ、多分、その、それでやるんじゃない。
H0892  00:48:28.65–00:48:29.13  あ、多
H0893  00:48:29.13–00:48:31.29  分、その、それでやるんじゃない?
C0900  00:48:31.18–00:48:34.14  だって、この正面に車詰まってる画像ないから。
H0894  00:48:31.37–00:48:34.49  だって、この正面に車詰まってる画像ないから。
C0901  00:48:35.34–00:48:37.34  ここ開けないで、ガレージ刺繍なんじゃね。
H0895  00:48:35.66–00:48:37.98  ここ開けないで、ガレージ死なんじゃね?
C0902  00:48:39.18–00:48:39.98  かもな。
H0896  00:48:39.42–00:48:39.98  かもない
C0903  00:48:40.38–00:48:42.94  いや、どっちあるかわかんないんだよな、私。
H0897  00:48:40.62–00:48:43.50  や、どっちあるかわかんないんだな、私なこれ
C0904  00:48:44.46–00:48:46.06  え、かなえさんは。
H0898  00:48:44.62–00:48:45.82  えっ叶えさんは
C0905  00:48:47.44–00:48:48.24  はーい。
H0899  00:48:48.70–00:48:51.42  いるかなさん、メイズってどっちでやる予定なの?
C0906  00:48:48.96–00:48:51.28  花さん、メイズってどっちでやる予定なの?
C0907  00:48:51.28–00:48:56.64  あの配電盤ハッキングするのか、あのガレージのシャッター爆破させるのか、
H0900  00:48:51.50–00:48:54.38  あの、配電版ハッキングするのか、あの、ガレージ
H0901  00:48:55.10–00:48:58.62  のシャッター爆破させるのか、どっち方式でやる?
C0908  00:48:56.64–00:48:58.08  どっち方式でやる?
```

#### T00:49

```text
C0909  00:49:01.52–00:49:02.16  予定。
H0902  00:49:01.66–00:49:02.14  予定
C0910  00:49:03.76–00:49:05.36  ラウドの予定で組んでるよ。
H0903  00:49:04.06–00:49:05.66  ラウドの予定で組んでるよ。
C0911  00:49:05.68–00:49:06.56  あ、ごめん、ラウドなんだ。
H0904  00:49:05.74–00:49:07.66  あ、ごめん、ラウドなんだ、オッケー。
C0912  00:49:08.56–00:49:10.00  すみません、ラウドって何ですか?
H0905  00:49:08.62–00:49:10.46  すいません、ラウドって何ですか?
C0913  00:49:10.80–00:49:12.56  あのシャッター爆破の方です。
H0906  00:49:10.94–00:49:12.86  あのシャッター爆破の方です。
C0914  00:49:12.72–00:49:16.72  だけど、ラウドの方がシンプルで、サイレントの方が難しいけど、
H0907  00:49:12.94–00:49:17.02  だけどラウドの方がシンプルで、サイレントの方がなんかこの難しいけど、
H0908  00:49:17.02–00:49:18.94  しゅ、勝率良かったらみたいな感じで。
C0915  00:49:17.12–00:49:18.16  勝率よかった。
C0916  00:49:18.92–00:49:22.12  ラウドはこの正面のさっきの開かないよねって言ってたとこはどうなの?
H0909  00:49:19.02–00:49:20.62  え、ラウドはこの正面のさっきの
H0910  00:49:20.62–00:49:22.30  開かないよねって言ってたとこはどうなの、
C0917  00:49:22.12–00:49:22.52  開くの?
H0911  00:49:22.30–00:49:23.82  開くのがラウドです。
C0918  00:49:22.68–00:49:23.56  がラウドです。
C0919  00:49:23.80–00:49:24.04  多分。
H0912  00:49:23.90–00:49:24.46  多分。
C0920  00:49:24.52–00:49:25.24  あのガレージバカ。
H0913  00:49:24.54–00:49:25.66  あのガレージ爆破。
C0921  00:49:25.72–00:49:27.24  あ、ガレージが開いて。
H0914  00:49:25.74–00:49:27.50  あ、ガレージが開いて。
H0915  00:49:27.66–00:49:31.50  うんで、このメイズのさ、あ、ベイズバンクの室内は?
C0922  00:49:27.72–00:49:28.04  うん。
C0923  00:49:28.04–00:49:30.92  え、で、このメイズのさ、メイズバンクの室内は?
C0924  00:49:32.36–00:49:36.44  室内は回収で使うけど、まあ金持ち以外はそんなに関係ないかも。
H0916  00:49:32.62–00:49:34.38  室内は回収で使うけど。
H0917  00:49:34.78–00:49:36.70  まあ、金持ち以外そんなに関係ないかも。
C0925  00:49:36.60–00:49:37.48  ああ、なるほどね。
H0918  00:49:36.78–00:49:37.82  ああ、なるほどね、はいはい。
C0926  00:49:37.48–00:49:37.72  はいはい。
C0927  00:49:37.72–00:49:39.72  じゃあもうほんとガレージ刺繍戦ね。
H0919  00:49:37.90–00:49:39.82  じゃあ、もうほんとガレージ刺繍戦ね。
C0928  00:49:39.72–00:49:42.68  ガレージと多分この屋上とかから車線通して。
H0920  00:49:39.90–00:49:43.02  ガレージと、多分この屋上とかから車線通して。
C0929  00:49:43.08–00:49:44.20  はいはいはいはい。
H0921  00:49:43.18–00:49:44.54  はいはいはいはい。
C0930  00:49:44.44–00:49:45.64  パシみたいな感じなのかな?
H0922  00:49:44.70–00:49:46.22  パシみたいな感じなのかな感覚。
C0931  00:49:45.64–00:49:46.20  感覚的に。
C0932  00:49:46.20–00:49:48.52  じゃあもう警察がめっちゃここの前に来るやつね。
H0923  00:49:46.30–00:49:46.78  でも警
H0924  00:49:46.78–00:49:49.58  察がめっちゃここの前に来るやつねだと思う。
C0933  00:49:49.12–00:49:49.60  だと思う。
C0934  00:49:49.60–00:49:53.28  これさ、そもそもなんかスプレッドシートはこれトラックで塞いでたけど、
H0925  00:49:49.66–00:49:51.98  これさ、そもそもなんかスプレッドシーター、
H0926  00:49:51.98–00:49:54.94  これトラックで塞いでたけど、トラックで塞いじゃうってこと?
C0935  00:49:53.35–00:49:54.72  トラックで塞いじゃうってこと。
C0936  00:49:54.96–00:49:55.92  多分トラックで塞ぐんじゃない。
H0927  00:49:55.02–00:49:56.06  多分トラックで塞ぐんだよね。
C0937  00:49:55.92–00:50:00.16  中に車全部入れてから、最後にこの横にトラックつけて。
H0928  00:49:56.14–00:49:58.62  中に車全部入れてから、最後にこの横
H0929  00:49:58.78–00:50:00.30  にトラックつけて。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 00:50–01:00

[00:50](#t0050) · [00:51](#t0051) · [00:52](#t0052) · [00:53](#t0053) · [00:54](#t0054) · [00:55](#t0055) · [00:56](#t0056) · [00:57](#t0057) · [00:58](#t0058) · [00:59](#t0059)

#### T00:50

```text
C0938  00:50:00.56–00:50:01.60  あ、その時間あんのかな。
H0930  00:50:00.86–00:50:02.62  その時間あんのかなじゃない?
C0939  00:50:02.08–00:50:02.56  じゃない。
C0940  00:50:02.56–00:50:04.00  ラウドでやるんだったら。
H0931  00:50:02.78–00:50:04.46  これラウドでやるんだったら。
C0941  00:50:06.32–00:50:09.12  え、これ、え、通知ってからこのシャッター開くの。
H0932  00:50:06.68–00:50:09.72  え、これ通知行ってからこのシャッター開くの?
C0942  00:50:09.92–00:50:14.24  通知のと同時にシャッターに、あ、てか、このシャッター爆発すると、
H0933  00:50:10.20–00:50:12.68  通知のと同時にシャッターに、あ、
H0934  00:50:12.68–00:50:15.88  てかこのシャッター爆発すると多分通知が飛ぶんだと思うは
C0943  00:50:14.24–00:50:15.44  多分通知が飛ぶんだと思う。
C0944  00:50:15.52–00:50:16.32  は、なるほど。
C0945  00:50:16.40–00:50:17.44  え、じゃ、迅速。
H0935  00:50:16.76–00:50:16.84  じ
C0946  00:50:17.44–00:50:20.08  早、え、めっちゃ迅速に入れなきゃいけないってこと。
H0936  00:50:17.64–00:50:20.28  早めっちゃ迅速に入れなきゃいけないってこと?
C0947  00:50:20.40–00:50:21.20  なるほどね。
H0937  00:50:20.68–00:50:23.16  なるほどね、前準備とかないやつね。
C0948  00:50:21.20–00:50:23.04  前準備とかないやつね。
C0949  00:50:23.10–00:50:25.18  しかもやる練習とかもできないから。
H0938  00:50:23.32–00:50:25.48  しかもやる練習とかもできないから。
C0950  00:50:25.42–00:50:25.90  確かに。
H0939  00:50:25.56–00:50:27.40  確かに中がどうなってるかも。
C0951  00:50:26.30–00:50:27.34  中がどうなってるかも。
C0952  00:50:27.34–00:50:30.54  やばいやばい、ジャーニー一台しか入んないとかなる可能性あるってことでしょう。
H0940  00:50:27.48–00:50:29.64  やばいやばい、ジャーニー1台しか入んないとかなる可
H0941  00:50:29.64–00:50:30.68  能性あるってことでしょ。
C0953  00:50:30.78–00:50:31.50  遅かったら。
H0942  00:50:31.00–00:50:32.44  遅かったらあるある
C0954  00:50:31.82–00:50:32.54  あるあるある。
C0955  00:50:32.78–00:50:33.18  怖。
H0943  00:50:33.08–00:50:35.32  怖え待って車庫じゃねえや。
C0956  00:50:33.50–00:50:35.10  え、待って、車庫じゃねえや。
C0957  00:50:35.34–00:50:36.06  ガレージどこだこれ。
H0944  00:50:35.40–00:50:36.28  ガレージどこだこれ。
C0958  00:50:36.06–00:50:38.46  用意できるのは前を塞ぐトラック。
C0959  00:50:38.94–00:50:40.30  すみません、ジャーニー持ってきます。
H0945  00:50:39.05–00:50:40.89  すいません、ジャニー持ってきます徒歩で。
C0960  00:50:40.30–00:50:40.70  どこで。
C0961  00:50:40.70–00:50:41.18  お願いします。
H0946  00:50:40.97–00:50:41.21  お願いします
C0962  00:50:42.14–00:50:42.86  どっか送ろうか。
H0947  00:50:42.17–00:50:43.21  どっか送ろうか?
C0963  00:50:43.66–00:50:44.70  ガレージまで送ってください。
H0948  00:50:43.69–00:50:44.81  ガレージまで送ってください。
C0964  00:50:44.78–00:50:45.58  はい、了解です。
H0949  00:50:44.89–00:50:45.77  はい、了解です
C0965  00:50:46.14–00:50:48.86  え、ついでにラムも行って、角間が取り行こう。
H0950  00:50:46.49–00:50:49.37  ついでにラムも行って、角膜が取りに行こう。
C0966  00:50:50.14–00:50:51.18  なるほどね。
H0951  00:50:50.33–00:50:51.29  なるほどね
H0952  00:50:53.53–00:50:55.05  えラムちゃん、アジト戻るの?
C0967  00:50:53.62–00:50:54.90  ラムチアジト戻るの?
C0968  00:50:55.14–00:50:57.78  メイズバンクの地上初めてだめっちゃ楽しみ
H0953  00:50:55.37–00:50:57.13  メイズバンクの地上初めてだ。
H0954  00:50:57.21–00:50:57.93  めっちゃ楽しみ。
H0955  00:50:59.45–00:50:59.93  あ、これだ。
C0969  00:50:59.86–00:51:00.82  どっちのですか?
```

#### T00:51

```text
H0956  00:51:00.09–00:51:01.13  どっちのですか?
C0970  00:51:01.14–00:51:07.30  あとAR了解です確かにうちも一回アジト戻らんとなアジトまで送ろうか
H0957  00:51:01.29–00:51:02.01  あーと、エア
H0958  00:51:02.65–00:51:03.77  了解です。
H0959  00:51:04.09–00:51:06.33  確かにうちも1回アジト戻らんとな。
H0960  00:51:06.41–00:51:07.29  アジトまで送ろうか?
C0971  00:51:07.94–00:51:11.62  いや大丈夫じゃあに一回つけてから自分のパラゴンで取りに行くわ
H0961  00:51:08.15–00:51:08.79  いや、大丈夫。
H0962  00:51:08.87–00:51:12.23  じゃあね、1回つけてから、自分のパラゴンで取りに行くわ。
C0972  00:51:17.06–00:51:20.34  ありがとうはいどういたしましてドアー
H0963  00:51:17.27–00:51:18.23  ありがとう。
H0964  00:51:18.39–00:51:19.11  はい、どういたしまして
H0965  00:51:20.23–00:51:20.47  ドア
C0973  00:51:21.86–00:51:23.06  ありがとうほい
H0966  00:51:22.07–00:51:22.87  ありがとう。
C0974  00:51:31.44–00:51:34.24  警察でもメイズ1回やったことある気がすんな。
H0967  00:51:31.75–00:51:36.87  警察でもメリズ1回やったことある気がすんななんかガレージ前で死んだような気するわ。
C0975  00:51:34.24–00:51:36.32  なんかガレージ前で死んだような気するわ。
C0976  00:51:40.16–00:51:41.12  ここやべえんだよな。
H0968  00:51:40.46–00:51:41.42  ここやべえんだよな。
C0977  00:51:41.12–00:51:41.52  ここ。
H0969  00:51:41.50–00:51:42.14  ここ。
C0978  00:51:41.52–00:51:44.48  多分ギャングもやばいし、警察もやばいんだよな。
H0970  00:51:42.46–00:51:45.34  多分ギャングもやばいし、警察もやばいんだよなここ。
C0979  00:51:44.48–00:51:44.80  ここ。
C0980  00:51:53.36–00:51:54.56  ご飯買ってきます。
H0971  00:51:53.66–00:51:54.70  ご飯買ってきます。
C0981  00:51:54.56–00:51:55.92  ない人いますか?
H0972  00:51:54.78–00:51:56.14  ない人いますか?
C0982  00:51:59.14–00:51:59.78  欲しいです。
H0973  00:51:59.34–00:52:00.38  欲しいです。
```

#### T00:52

```text
C0983  00:52:03.86–00:52:04.98  こんなんだっけ、奥の車。
H0974  00:52:04.06–00:52:05.50  こんなんだっけ、僕の車。
C0984  00:52:06.66–00:52:07.62  一回帰ります。
H0975  00:52:06.78–00:52:07.42  1回帰ります
C0985  00:52:08.34–00:52:10.10  え、奥も記憶ないんだけど、奥の車。
H0976  00:52:08.54–00:52:09.58  僕もう記憶ないんだけど。
H0977  00:52:10.48–00:52:12.64  え、私これプリちゃんだと思ってたんだけど。
C0986  00:52:10.58–00:52:12.26  え、私これプリちゃんだと思ってたんだけど。
H0978  00:52:12.80–00:52:13.04  そうだ
H0979  00:52:13.04–00:52:26.28  よ
H0980  00:52:26.28–00:52:39.52  ね。
C0987  00:52:37.52–00:52:40.96  うちはガレージ配置ジャーニー裏
H0981  00:52:40.55–00:52:41.59  ジャニーラ。
C0988  00:52:43.04–00:52:49.36  だからもうガレージがだからこれ死んだら終わりだもんな何かめっちゃ大事な配置についてる
H0982  00:52:43.19–00:52:45.59  だからもうガレージャだから、これ死んだら終わりだもんな
H0983  00:52:46.39–00:52:49.83  なんかめっちゃ大事な配置についてる。
C0989  00:52:57.84–00:52:58.72  そんなにいっぱいあるの?
C0990  00:52:59.76–00:53:01.60  アサルトライフル。
```

#### T00:53

```text
H0984  00:53:00.07–00:53:01.91  アサルトライフル。
C0991  00:53:02.80–00:53:04.48  これガレージはさ丸グレの方がいい?
H0985  00:53:02.87–00:53:05.11  これガレージはさ、マルグレの方がいい?
C0992  00:53:05.44–00:53:06.48  えっとね
H0986  00:53:05.59–00:53:06.63  えっとねー
C0993  00:53:08.56–00:53:09.52  分からんでも
H0987  00:53:08.93–00:53:10.05  分からんでも
C0994  00:53:10.64–00:53:14.64  ガレージのあの左張り付きはいはいはいはい
H0988  00:53:11.01–00:53:13.25  ガレージの、あの、左張り付き
H0989  00:53:13.89–00:53:14.93  はいはいはいはい
C0995  00:53:16.08–00:53:21.12  ジャーニー裏2人と多分このジャーニーの1個手前の壁左張り付き
H0990  00:53:16.37–00:53:20.53  ジャーニーラ2人と、多分このジャーニーの1個手前の壁、
H0991  00:53:20.53–00:53:21.33  左張り付き
C0996  00:53:22.32–00:53:24.72  はいはいはいはいが最強ポジらしいんだけど、
H0992  00:53:22.45–00:53:25.01  はいはいはいはいが最強ポジらしいんだけど、
C0997  00:53:24.80–00:53:31.72  ここね確かねあのグレが飛んでくるけど、グレの音しないらしいやばくねそれ。
H0993  00:53:25.01–00:53:26.61  ここね、確かね、あの
H0994  00:53:28.21–00:53:30.77  グレが飛んでくるけど、グレの音しないらしい。
H0995  00:53:31.09–00:53:32.21  やばくね、それ。
C0998  00:53:32.20–00:53:36.20  だから多分目視で確認してスライディングで避けるみたいな。
H0996  00:53:32.37–00:53:36.29  だから多分目視で確認してスライディングで避けるみたいな。
C0999  00:53:36.92–00:53:38.12  うわ死にそうめっちゃ。
H0997  00:53:37.09–00:53:38.77  うわ、死にそう、めっちゃ。
C1000  00:53:39.00–00:53:42.36  なんかここのでも左張り付きの人が一番最強な人が入るみたいな。
H0998  00:53:39.09–00:53:42.93  なんかここのでも左針付きの人が一番最強な人が入るみたいな。
C1001  00:53:43.40–00:53:44.92  スモークとか持っといた方がいいかな。
H0999  00:53:43.65–00:53:45.41  スモークとか持っといた方がいいかな。
C1002  00:53:45.96–00:53:46.76  マジでわからん。
H1000  00:53:46.21–00:53:48.13  マジでわからん、スモーク持っとく?
C1003  00:53:46.76–00:53:47.64  スモーク持っとく?
C1004  00:53:48.60–00:53:49.24  えわかんない。
H1001  00:53:48.93–00:53:49.41  わかんない。
C1005  00:53:49.32–00:53:54.04  スモークがさなんかバロラントみたいに有効活用されてるのまだ見たことないんだよね。
H1002  00:53:49.65–00:53:53.01  スモークがさ、なんかバロラントみたいに有効活用されてんの、
H1003  00:53:53.01–00:53:54.45  まだ見たことないんだよね。
C1006  00:53:54.44–00:53:56.12  まあ利的になることしかわかんないよね。
H1004  00:53:54.53–00:53:56.29  ま、利的になることしかわかんないよね。
C1007  00:53:56.20–00:53:57.24  いやそうわかんない。
H1005  00:53:56.37–00:53:59.89  いや、そう、わかんない、ワンチャンリ的になったらマジで怖い。
C1008  00:53:57.24–00:53:59.40  ワンチャン利的になったらマジで怖い。
```

#### T00:54

```text
C1009  00:54:01.16–00:54:02.84  逆に持っとかなければいいかも。
H1006  00:54:01.33–00:54:03.41  逆に持っとかなければいいかも。
C1010  00:54:05.24–00:54:10.28  グレもさ、味方に投げそうで怖いから屋上組の人みんな絶対EMPやった方がいいかも
H1007  00:54:05.56–00:54:07.40  グレもさ、僕味方に投げそうで怖い。
H1008  00:54:07.40–00:54:10.92  これ屋上組の人、みんな絶対empやった方がいいかも。
C1011  00:54:11.64–00:54:13.24  ヘリブレ絶対来るって言ってたから
H1009  00:54:11.80–00:54:13.80  ヘリブレ絶対来るって言ってたから。
H1010  00:54:14.76–00:54:17.00  オッケー一応マルグで持っとくか。
C1012  00:54:15.08–00:54:19.64  一応丸グレ持っとくかまあ一応持っとくか
H1011  00:54:17.32–00:54:17.56  まあ
H1012  00:54:18.68–00:54:19.64  一応持っとくか。
H1013  00:54:19.80–00:54:21.88  屋上からぶん投げられるのかな?
C1013  00:54:22.20–00:54:23.32  あ届くのかな
H1014  00:54:22.20–00:54:23.64  あ、届くのかな。
H1015  00:54:23.72–00:54:24.92  僕、ガレ、ガレージとか。
C1014  00:54:24.84–00:54:29.64  あそうかげつさんはガレージはいはいはいまあでも絶対あった方がいいなグレ
H1016  00:54:25.00–00:54:25.80  あ、そう。
H1017  00:54:25.96–00:54:27.24  影さんはガレージ。
H1018  00:54:27.80–00:54:30.12  はいはいはい、までも絶対あった方がいいなこれ。
C1015  00:54:30.20–00:54:33.56  まあ一応じゃあ4個持っとくわ持つ次レッドリバイブ
H1019  00:54:30.20–00:54:30.60  ま、一
H1020  00:54:30.60–00:54:31.96  応じゃ4個持っとくわ。
H1021  00:54:32.04–00:54:32.44  もう次。
H1022  00:54:33.05–00:54:33.85  1人バイブ
C1016  00:54:36.14–00:54:40.70  中の人はあれ使わないからEMP使わないからグレ持ってていいんじゃね?
H1023  00:54:36.25–00:54:40.81  中の人はあれ使わないから、emp使わないからグレ持ってていいんじゃね?
C1017  00:54:41.26–00:54:43.98  じゃあスモークとグレ2個ずつ持っとくわ。
H1024  00:54:41.29–00:54:44.01  あ、じゃスモークスモークとグレン2個ずつ持っとくわ。
C1018  00:54:43.98–00:54:49.50  いやでも確かにこれ左張り付き以外の人がグレ持つとめちゃくちゃ利的しそうだな。
H1025  00:54:44.09–00:54:47.85  いや、でも確かにこれ左針付き以外の人がグレ持つと、
H1026  00:54:47.85–00:54:48.17  めちゃ
H1027  00:54:48.17–00:54:53.93  くちゃ利敵しそうだな、グレジャーニージャーニーの人が多分投げたら、
C1019  00:54:50.38–00:54:50.78  グレ。
C1020  00:54:50.86–00:54:55.66  ジャーニーの人が多分投げたらワンチャン左前が吹き飛ぶから。
H1028  00:54:53.93–00:54:56.01  ワンチャン左前が吹き飛ぶから。
C1021  00:54:56.38–00:54:57.42  いや怖いねそれ。
H1029  00:54:56.41–00:54:57.45  いや、怖いね、それ。
C1022  00:54:57.50–00:55:00.38  いやまあ1個持っとくけどうち多分投げないわ。
H1030  00:54:57.53–00:55:00.17  いや、ま、も1個持っとくけど、うち多分投げ
```

#### T00:55

```text
H1031  00:55:00.17–00:55:02.25  ないわ、一応持っとく保険で。
C1023  00:55:00.62–00:55:02.14  一応持っとく保険で。
C1024  00:55:02.22–00:55:03.50  最悪使うぐらいにするわ。
H1032  00:55:02.41–00:55:03.53  最悪使うぐらいにするわ。
C1025  00:55:03.66–00:55:04.06  うん。
H1033  00:55:03.92–00:55:06.48  うん、多分最悪使うぐらいでいい気がするガレージ、
C1026  00:55:04.06–00:55:06.22  多分最悪使うぐらいでいい気がするガレージ組。
C1027  00:55:06.22–00:55:07.50  弾打った方が強えやこれ。
H1034  00:55:06.48–00:55:08.00  弾撃った方が強えやこれ。
C1028  00:55:07.90–00:55:09.50  最悪味方をぶっ飛ばすわけ多分。
H1035  00:55:08.08–00:55:09.84  最悪味方をぶっ飛ばすわけ多分。
C1029  00:55:09.82–00:55:10.22  分かった。
H1036  00:55:10.00–00:55:10.80  分かった。
C1030  00:55:28.22–00:55:30.22  えっと忘れ物は別にないよな。
H1037  00:55:28.40–00:55:30.32  えーと、忘れ物は別にないよな。
C1031  00:55:30.22–00:55:32.54  レッドリバイブ4畳あるし。
H1038  00:55:30.40–00:55:32.64  レッドリバイブ4条あるし。
C1032  00:55:34.14–00:55:35.26  ブラックアウト3。
H1039  00:55:34.45–00:55:36.37  ブラックアウト3、ブラックアウトというか、
C1033  00:55:35.50–00:55:37.34  ブラックアウトとかアーマー3個。
H1040  00:55:36.37–00:55:37.25  アーマー3個
C1034  00:55:41.00–00:55:41.72  こんなもんか。
H1041  00:55:41.09–00:55:42.37  こんなもんか。
C1035  00:55:43.32–00:55:44.04  ご飯ある。
H1042  00:55:43.49–00:55:47.65  ご飯ある、車もある、と着替えて。
C1036  00:55:45.00–00:55:45.71  車もある。
C1037  00:55:46.44–00:55:47.16  着替えて。
C1038  00:55:55.32–00:55:56.36  あ、グリーンも制したわ。
H1043  00:55:55.33–00:55:57.09  あ、グリーン忘れてたわ。
```

#### T00:56

```text
C1039  00:56:07.87–00:56:08.92  え、Pさんもいるよね。
H1044  00:56:08.17–00:56:09.21  pさんもいるよね
C1040  00:56:11.32–00:56:12.76  Pさん多いんだよな、Pさん。
H1045  00:56:11.45–00:56:12.89  pさん多いんだよな、pさん
C1041  00:56:14.16–00:56:14.80  ジョンセー。
H1046  00:56:14.17–00:56:17.13  いらっしゃいへいpさんと仲いい?
C1042  00:56:15.12–00:56:15.68  へい。
C1043  00:56:15.76–00:56:16.80  Pさんと仲いい?
C1044  00:56:17.04–00:56:17.92  Pさんって誰?
H1047  00:56:17.21–00:56:18.41  pさんって誰?
C1045  00:56:18.64–00:56:19.12  Pさん。
H1048  00:56:18.81–00:56:19.29  ピーさん
C1046  00:56:19.76–00:56:20.00  うん?
H1049  00:56:19.93–00:56:20.25  うん
C1047  00:56:20.40–00:56:20.56  うん?
C1048  00:56:21.76–00:56:22.08  なんて?
H1050  00:56:21.85–00:56:22.73  なんで?
C1049  00:56:24.56–00:56:25.04  なんて?
H1051  00:56:24.81–00:56:27.21  なんてマジでわかんないなんて言った?
C1050  00:56:25.12–00:56:26.00  マジでわかんない。
C1051  00:56:26.08–00:56:26.72  なんて言った?
C1052  00:56:28.08–00:56:28.40  お前。
C1053  00:56:29.76–00:56:31.60  あ、え、ちょっとグレ作っといてもらってもいい?
H1052  00:56:29.77–00:56:31.93  あ、そう、グレ作っといてもらってもいい?
C1054  00:56:31.92–00:56:32.32  あ、いいよ。
H1053  00:56:32.01–00:56:32.81  あ、いいよ。
C1055  00:56:32.80–00:56:33.68  絶対使いいっぱ
H1054  00:56:32.89–00:56:33.93  絶対使いっぱい。
C1056  00:56:34.95–00:56:35.04  い。
C1057  00:56:35.04–00:56:37.68  え、これさ、あの、今ちょうどグレの話してたんだけど、
H1055  00:56:35.08–00:56:38.04  え、これさ、あの、今ちょうどグレの話してたんだけど、
C1058  00:56:37.68–00:56:40.40  ガレージの人ってさ、それこそジャーニーの人がさ、
H1056  00:56:38.04–00:56:40.68  ガレージの人ってさ、それこそジャーニーの人がさ、
C1059  00:56:40.40–00:56:43.52  グレ投げようとしたら、ワンチャン左前が吹き飛ぶんじゃねって話してたんだけど。
H1057  00:56:40.68–00:56:44.04  グレ投げようとしたらワンチャン左前が吹き飛ぶんじゃねって話してたんだけど、
C1060  00:56:44.24–00:56:44.96  うまく投げろ。
H1058  00:56:44.36–00:56:45.24  うまく投げろ
C1061  00:56:46.54–00:56:50.94  あうまく投げたらこれさ奥まで届くジャーニー裏から通路まで
H1059  00:56:46.68–00:56:51.40  ああ、うまく投げたら、これさ、奥まで届くジャーニー裏から通路まで。
C1062  00:56:52.62–00:56:58.54  肩の強さ的に壁をこう反転させて投げるいやすげえ今フラなんだけどミニマップにこれも便
H1060  00:56:52.84–00:56:54.04  肩の強さ的に
H1061  00:56:54.84–00:56:56.28  壁をこう反転させてあげる。
H1062  00:56:56.36–00:56:58.76  いや、すげえ今フラなんだけど、ミニもっとにくと便利な
C1063  00:56:58.54–00:57:01.58  利なあまあうんもっと今日は持っといてる
H1063  00:56:59.64–00:57:01.80  うん、もっと今日は持っといてる。
```

#### T00:57

```text
C1064  00:57:03.42–00:57:06.70  あっまあリサにも1個渡すかアジトいる人いる?
H1064  00:57:03.63–00:57:05.31  あ、リサにも1個あったっすか?
H1065  00:57:05.63–00:57:07.87  アジトいる人いる1個ずつあ
C1065  00:57:07.74–00:57:11.98  あっオッケーアジトいるよARサプレッサー1個お願いしますはい
H1066  00:57:08.59–00:57:09.23  じといるよ
H1067  00:57:09.87–00:57:11.95  arbs1個お願いします。
H1068  00:57:12.03–00:57:13.55  はいこれありがとうございます
C1066  00:57:12.86–00:57:19.50  ありがとうございますえっと何時からと言われると9時40分でした何さんって言ってたの?
H1069  00:57:14.67–00:57:20.03  何時からと言われると9時40分でしたで何さんだ何さんって言ってたの?
C1067  00:57:20.26–00:57:23.54  いや、デッピーさんとトッピーさんとネッピーさんいるじゃん。
H1070  00:57:20.35–00:57:26.67  いや、ペッピーさんとトッピーさんとネッピーさんいるじゃんの中ののpさん多く
C1068  00:57:23.69–00:57:24.74  うん、の中の?
C1069  00:57:25.22–00:57:27.54  の、ピーさん多くて、もうどれが誰だか、
H1071  00:57:26.67–00:57:31.07  てもうどれが誰だか誰がふざけてんのかわかんないよっていう話をしててあそういうことね
C1070  00:57:27.54–00:57:30.18  誰がふざけてるのか分かんないよっていう話をしてて。
C1071  00:57:30.26–00:57:31.14  ああ、そういうことね。
C1072  00:57:31.14–00:57:33.45  ピーさんがふざけてさ、ダッピーさんとかになってる可能性もあるじゃん。
H1072  00:57:31.47–00:57:33.55  さんがふざけてさ、ダッピーさんとかになった可能性もあるじゃん。
C1073  00:57:33.45–00:57:34.02  うん。
H1073  00:57:34.16–00:57:37.44  うん、フラッシュhdからマジ多いねって。
C1074  00:57:34.26–00:57:37.30  ラッシュHUDから、マジ多いねっていう話をしてた。
C1075  00:57:37.30–00:57:38.42  ああ、そういうことね。
H1074  00:57:37.52–00:57:38.96  あ、そういうことね。
C1076  00:57:38.98–00:57:39.70  そうそうそう。
H1075  00:57:39.12–00:57:40.08  そうそうそう。
C1077  00:57:40.18–00:57:41.06  いや、紛らわしい。
H1076  00:57:40.24–00:57:41.60  いや、紛らわしい。
C1078  00:57:44.74–00:57:47.46  これ、てかさ、サプレッサーつける意味って何なん?
H1077  00:57:44.80–00:57:49.60  これてかさ、サプレッサーつける意味って何なんか上から2つ発砲通知が行かない。
C1079  00:57:47.85–00:57:49.22  発砲通知がいかない。
C1080  00:57:49.46–00:57:50.02  そんだけ?
H1078  00:57:49.68–00:57:50.48  そんだけ?
C1081  00:57:50.62–00:57:53.34  じゃあもう中で戦う人は別にサプレッサーいらんの?
H1079  00:57:50.72–00:57:53.92  じゃあもう中で戦う人は別にサプレッサーいらんの?
C1082  00:57:54.22–00:57:59.10  まあ言ってしまえば一応集団も変わるよああありがとうこれやると
H1080  00:57:54.40–00:57:56.72  まあ、言ってしまえば一応集団も変わるよ。
H1081  00:57:56.80–00:57:58.40  あ、変わるありがとう。
H1082  00:57:58.56–00:57:59.04  これやると
C1083  00:57:59.73–00:58:04.62  北の方角がグレで寝てほしいんだよねえっグレってここで寝れる?
H1083  00:57:59.84–00:58:00.56  北の方が変わる。
```

#### T00:58

```text
H1084  00:58:00.64–00:58:00.88  あ、で
H1085  00:58:01.52–00:58:02.88  グレンで寝てほしいんだよね。
H1086  00:58:03.51–00:58:05.11  え、グレってここで寝れる?
C1084  00:58:05.10–00:58:10.94  あっちで寝てる一番左の台でオート寝りできるあっそっかうちこの前左で寝てたんだ
H1087  00:58:05.27–00:58:06.79  あっちで1番左オッ。
H1088  00:58:06.87–00:58:08.63  一番左の台でオート練りできる。
H1089  00:58:08.71–00:58:11.59  あ、そっか、うちこの前左で寝てたんだ。
C1085  00:58:14.78–00:58:16.46  銅と鋼鉄
H1090  00:58:14.95–00:58:16.47  銅と鋼鉄
C1086  00:58:17.58–00:58:17.66  え
C1087  00:58:19.26–00:58:19.98  入れなきゃいけないね
H1091  00:58:19.35–00:58:20.71  入れなきゃいけないね。
H1092  00:58:21.03–00:58:21.75  磨きさん。
C1088  00:58:21.74–00:58:22.30  はいはいはい
H1093  00:58:21.83–00:58:22.63  はいはいはい
C1089  00:58:24.06–00:58:28.94  磨きさんはいはいはいはい屋上ってEMPオンリーでいいんでしたっけ?
H1094  00:58:24.23–00:58:24.95  磨きさん。
H1095  00:58:25.03–00:58:25.83  はいはいはいはい
H1096  00:58:26.63–00:58:29.11  屋上ってemp オンリーでんでしたっけ?
C1090  00:58:28.94–00:58:30.30  グレは下ですよね
H1097  00:58:29.19–00:58:30.55  グレは下ですよね?
C1091  00:58:31.34–00:58:34.62  多分EMPとグレでもどっちも持てんじゃない
H1098  00:58:31.60–00:58:34.88  多分、いいえ、あれ、empとグレでもどっちも持てんじゃない?
C1092  00:58:36.62–00:58:37.50  22で持てない?
H1099  00:58:36.80–00:58:37.68  22で持ってない?
C1093  00:58:38.86–00:58:40.14  持っちゃっていいんです
H1100  00:58:39.60–00:58:40.64  持っちゃっていいんですか、屋上
C1094  00:58:41.26–00:58:41.42  か?
C1095  00:58:41.58–00:58:42.14  いいんじゃない?
H1101  00:58:41.76–00:58:43.04  いいんじゃない、一応で
C1096  00:58:42.14–00:58:42.86  一応で
C1097  00:58:44.06–00:58:47.58  使うにしろ使わないしろ多分EMPだと思うけど使うの
H1102  00:58:44.24–00:58:47.20  使うにしろ使わないにしろ、多分empだと思うけど、
H1103  00:58:47.20–00:58:47.92  使うの。
C1098  00:58:47.74–00:58:50.62  言ってたよなぶつかったあとであのホントにもう
H1104  00:58:48.00–00:58:52.32  言ってたよな、ぶつかった後で、あの、本当にもうピンクとは思いませんでした。
C1099  00:58:50.94–00:58:52.94  ピンクとは思いませんでしたありがとうございます
H1105  00:58:52.40–00:58:52.80  ありがとうございます
C1100  00:58:55.44–00:58:57.44  ピンクじゃない方が問題だろ、この場合。
H1106  00:58:55.68–00:58:57.92  ピンクじゃない方が問題だろ、この場合。
```

#### T00:59

```text
C1101  00:59:00.88–00:59:02.24  申し訳ございません。
H1107  00:59:01.12–00:59:02.32  申し訳ございません。
C1102  00:59:03.04–00:59:03.60  いいよ、いいよ。
H1108  00:59:03.28–00:59:04.24  いいよ、いいよ。
C1103  00:59:04.08–00:59:05.04  何でもします。
H1109  00:59:04.32–00:59:10.88  何でもします、
C1104  00:59:10.16–00:59:13.28  かなかな、一応アジトの鍵、後で渡したい。
H1110  00:59:10.88–00:59:13.52  一応アジトの鍵、後で渡したい。
C1105  00:59:13.45–00:59:14.31  あ、オッケー、オッケー、
H1111  00:59:13.60–00:59:14.88  ああ、オッケー、オッケー、オッケー。
C1106  00:59:16.00–00:59:17.03  オッケー。
C1107  00:59:17.03–00:59:18.08  あ、クリーバー買いに行ってる。
H1112  00:59:17.12–00:59:18.64  アクリーバ買いに行ってる。
C1108  00:59:18.96–00:59:19.28  オッケ
H1113  00:59:19.12–00:59:19.84  オッケー。
C1109  00:59:22.07–00:59:22.16  ー。
C1110  00:59:25.60–00:59:26.24  持てぬ。
H1114  00:59:25.92–00:59:26.48  持てぬ
C1111  00:59:27.76–00:59:28.16  ゼロ。
H1115  00:59:28.00–00:59:28.72  ゼロ?
C1112  00:59:29.44–00:59:29.84  一。
H1116  00:59:29.68–00:59:29.76  1
C1113  00:59:34.48–00:59:35.12  持てない。
H1117  00:59:34.60–00:59:35.48  もう打てない。
C1114  00:59:35.84–00:59:37.12  これヘリ誰がやるの?
H1118  00:59:36.04–00:59:37.64  これ、ヘリ誰がやるの?
C1115  00:59:39.28–00:59:40.16  これはバグ?
H1119  00:59:40.04–00:59:40.52  バグ?
C1116  00:59:42.72–00:59:43.68  あっそういうことか。
H1120  00:59:42.76–00:59:44.68  あ、そういうことかなんで?
C1117  00:59:44.16–00:59:44.40  何で?
C1118  00:59:44.40–00:59:44.72  やる
C1119  00:59:45.76–00:59:45.92  よ。
C1120  00:59:49.76–00:59:50.80  これで転送できる。
H1121  00:59:49.96–00:59:51.72  これで戦争聞こえなかった
C1121  00:59:50.80–00:59:51.36  聞こえなかった。
C1122  00:59:51.36–00:59:51.60  稲
C1123  00:59:53.60–00:59:54.72  見がやるよ、稲見が。
H1122  00:59:53.64–00:59:55.32  稲見がやるよ稲が。
C1124  00:59:56.32–00:59:56.80  間に合う?
H1123  00:59:56.44–00:59:57.16  間に合う?
C1125  00:59:56.80–01:00:00.00  もう稲見はずっといるよ、みんなの心の中に。
H1124  00:59:57.56–00:59:58.12  って言ってた。
H1125  00:59:58.20–01:00:00.76  もう稲見はずっといるよ、みんなの心の中に。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 01:00–01:10

[01:00](#t0100) · [01:01](#t0101) · [01:02](#t0102) · [01:03](#t0103) · [01:04](#t0104) · [01:05](#t0105) · [01:06](#t0106) · [01:07](#t0107) · [01:08](#t0108) · [01:09](#t0109)

#### T01:00

```text
C1126  01:00:01.12–01:00:01.36  ある。
C1127  01:00:04.03–01:00:06.10  EMP持ってってない人いる屋上で
H1126  01:00:04.37–01:00:06.69  emp持ってってない人いる屋上で。
H1127  01:00:09.09–01:00:10.45  今日は持ってってる俺。
C1128  01:00:10.50–01:00:15.86  EMPマジ見せるの大事だからマジ使う衣装を相手に見せたらヘリブレ減るから
H1128  01:00:10.69–01:00:16.29  empマジ見せるの大事だから、マジ使う意思を相手に見せたらヘリブレ減るから、
C1129  01:00:16.50–01:00:21.54  一発目は軽い気持ちで誰か打った方がいいよすいませんEMP取り返って大丈夫ですかこれ
H1129  01:00:16.77–01:00:19.17  1発目は軽い気持ちで誰か打った方がいいよ。
H1130  01:00:19.33–01:00:21.09  すみません、emp取り替えて大
H1131  01:00:21.09–01:00:22.05  丈夫ですか、これ。
C1130  01:00:23.46–01:00:27.22  多分まだ全然時間あるかな影木さんクリアホワイト持った?
H1132  01:00:23.49–01:00:25.49  多分まだ全然時間あるかな。
H1133  01:00:25.57–01:00:27.49  かちさん、クリアホワイト持った?
C1131  01:00:29.06–01:00:32.90  ありますこれ傭兵は誰が来る?
H1134  01:00:29.25–01:00:29.97  あります。
H1135  01:00:32.05–01:00:33.57  傭兵は誰が来るの?
C1132  01:00:34.47–01:00:35.26  あ、ごめんなさい。
C1133  01:00:35.26–01:00:36.78  エニーがこれ1位にしてたから。
C1134  01:00:36.78–01:00:42.14  傭兵はだから、あのヘリがやる人いないんだったらヘリ探してて。
H1136  01:00:37.97–01:00:41.17  傭兵はだから、あの、ヘリがやる人いないんだったら、
H1137  01:00:41.17–01:00:42.53  ヘリ探してて、
C1135  01:00:43.18–01:00:44.06  あ、ヘリが来る。
H1138  01:00:43.25–01:00:44.61  あ、ヘリーが来る。
C1136  01:00:48.14–01:00:49.42  今誰がヘリやるのかな?
H1139  01:00:48.29–01:00:50.69  今、誰がヘリやるのかなっていう話。
C1137  01:00:49.66–01:00:50.30  っていう話。
C1138  01:00:52.06–01:00:55.42  それの答えによってヘリ要員の傭兵を探さないといけなくて。
H1140  01:00:52.29–01:00:55.97  それの答えによってヘリ用意の傭兵を探さないといけなくて。
H1141  01:00:56.45–01:00:58.21  ああ、ラットさんいないのか。
C1139  01:00:56.46–01:00:57.66  あ、ラットさんいないのか?
```

#### T01:01

```text
C1140  01:01:01.82–01:01:03.10  俺は先輩どうすか?
H1142  01:01:01.90–01:01:03.34  これは先輩、どうすか
C1141  01:01:09.20–01:01:11.04  クルハさんガレージ守るんですよね。
H1143  01:01:09.82–01:01:11.18  さん、ガレージ守るんですよね?
C1142  01:01:11.28–01:01:14.08  そう、ガレージ配置はガレージなんだけど。
H1144  01:01:11.58–01:01:14.22  そう、ガレージ、配置はガレージなんだけど。
C1143  01:01:16.64–01:01:19.44  ね、あのガレージやりたかったらガレージ大丈夫です。
H1145  01:01:16.94–01:01:19.66  あの、ガレージやりたかったら、ガレージ大丈夫です、
C1144  01:01:19.60–01:01:20.72  あの傭兵探すんで。
H1146  01:01:19.74–01:01:21.26  あの、傭兵探すんで。
C1145  01:01:21.52–01:01:23.76  あ、でもいなかったら別にヘリでも大丈夫。
H1147  01:01:21.58–01:01:24.30  あ、でもいなかったら、別にヘリでも大丈夫。
C1146  01:01:25.60–01:01:28.00  ジャニーを誰かに任せればいいだけだから。
H1148  01:01:25.90–01:01:28.38  ジャニーを誰かに任せればいいだけだから。
C1147  01:01:30.32–01:01:30.80  ちょっと待って。
H1149  01:01:30.63–01:01:32.55  ちょっと待って、緑の薬。
C1148  01:01:31.12–01:01:31.92  緑の薬。
C1149  01:01:36.16–01:01:37.76  あれ、緑薬あったかな。
H1150  01:01:36.23–01:01:37.75  あれ、緑薬あったかな
C1150  01:01:40.00–01:01:40.72  そもそも。
H1151  01:01:40.31–01:01:41.35  そもそも。
C1151  01:01:45.34–01:01:49.58  傭兵をあの探さないといけないんで、やるかやらないかも。
H1152  01:01:45.59–01:01:49.67  傭兵を、あの探さないといけないんで、やるかやらないか。
C1152  01:01:49.58–01:01:52.06  ヘリ乗れる人1人あれしてもいいかもね。
H1153  01:01:49.75–01:01:52.55  ヘリ乗れる人1人あれしてもいいかもね。
C1153  01:01:53.18–01:01:55.82  じゃあ傭兵でヘリ要員探すよ。
H1154  01:01:53.19–01:01:56.31  一体傭兵でヘリ要員探すよ。
C1154  01:01:56.23–01:01:58.78  うん、1人だけヘリ要員探してヘリ1で大丈夫。
H1155  01:01:56.39–01:01:58.87  うん、1人だけヘリ要員探してヘリ1で大丈夫。
C1155  01:01:58.78–01:01:59.26  OK。
H1156  01:01:58.95–01:01:59.27  ok。
H1157  01:01:59.65–01:02:02.45  え、で、あれだよね、あの、傭兵3人でいいんだよね、
C1156  01:01:59.66–01:02:02.14  で、あれだよね、あの傭兵3人でいいんだよね、
```

#### T01:02

```text
C1157  01:02:02.14–01:02:02.62  合計。
H1158  01:02:02.45–01:02:03.17  合計。
C1158  01:02:06.54–01:02:12.30  えっと、今、あっちさんが来れなくて、カミーとはもうそろそろ多分来ると思うから。
H1159  01:02:06.77–01:02:08.69  えっと、今さんが
H1160  01:02:09.33–01:02:13.73  来れなくて、神糸はもうそろそろ多分来ると思うじゃあいいと思う。
C1159  01:02:12.30–01:02:13.18  ああ、じゃあいいと思う。
C1160  01:02:13.88–01:02:17.56  紙糸も一応なんかあのシンプルな配置にしてあるからそのあれないよね
H1161  01:02:13.97–01:02:16.77  神とも一応なんかあのシンプルな配置にしてあるから、
H1162  01:02:16.77–01:02:18.05  そのないよねと思って。
C1161  01:02:18.20–01:02:23.56  見てないよね長くが必要ないというか、その射撃のセンスだけでいける配置にはしてあるはず。
H1163  01:02:18.85–01:02:20.69  長くが必要ないというか、その
H1164  01:02:21.49–01:02:23.97  射撃のセンスだけでいける配置にはしてあるはず。
C1162  01:02:23.96–01:02:24.52  多分ないか
H1165  01:02:24.05–01:02:24.85  多分ないか
H1166  01:02:25.81–01:02:26.13  オッケー
C1163  01:02:28.76–01:02:30.92  ないねあああるわファストグリーン
H1167  01:02:28.85–01:02:31.01  ないね、ああ、あるわそこに。
C1164  01:02:32.20–01:02:38.68  20分だし1個で足りるな20分たって籠城してることはないだろさすがに
H1168  01:02:32.46–01:02:34.86  20分だし、1個で足りるな。
H1169  01:02:35.02–01:02:38.94  20分経って籠城してることはないだろ、さすがに
C1165  01:02:40.52–01:02:43.48  20分籠城してたらもう自利品な気がする
H1170  01:02:40.78–01:02:44.06  20分籠城してたら、もうジリ貧な気がする。
```

#### T01:03

```text
C1166  01:03:15.78–01:03:15.86  ウ
C1167  01:03:17.86–01:03:18.98  ィズバンクどこ?
H1171  01:03:18.05–01:03:19.49  メーズバンクどこ?
C1168  01:03:31.68–01:03:35.92  もっと下、もっと左下、もっとじゃない、一個左下か。
H1172  01:03:32.04–01:03:36.60  もっと下、もっと左下、もっとじゃない、1個左下か。
C1169  01:03:41.04–01:03:42.32  地図がわかんねえ地図が。
H1173  01:03:41.24–01:03:43.08  地図がわかんねえ、地図が。
C1170  01:03:53.68–01:03:54.00  エ
C1171  01:03:55.44–01:04:00.64  ディが1枚、レース党がエディさん、西党が上戸さんと誰か。
H1174  01:03:59.01–01:04:00.93  東塔が上戸さんと誰か
```

#### T01:04

```text
C1172  01:04:03.39–01:04:04.83  東棟が誰か誰か
H1175  01:04:03.65–01:04:04.93  東塔が誰か誰か。
C1173  01:04:07.79–01:04:10.91  ガレージは4人になるんかな左が
H1176  01:04:08.05–01:04:10.05  ガレージは4人になるんかな、これ。
C1174  01:04:12.27–01:04:12.51  上
C1175  01:04:13.55–01:04:15.47  戸さん14が
C1176  01:04:16.83–01:04:22.51  決まったガレージがメイズウェイがエンジンガレージが
C1177  01:04:26.12–01:04:27.88  ないないとかになるかもなワンちゃん
H1177  01:04:27.65–01:04:28.05  ワンちゃん。
C1178  01:04:29.08–01:04:32.36  ないないとは使わないはずだよあっ使わないのかうん
H1178  01:04:29.39–01:04:30.91  ないないと使わないはずだよ。
H1179  01:04:31.15–01:04:32.91  あ、使わないのかうん。
C1179  01:04:37.24–01:04:38.36  これラム金持ち?
H1180  01:04:37.39–01:04:38.67  これラム金持ち?
C1180  01:04:39.00–01:04:44.04  うんえっ終わってどっちかってことかな多分どっちかってことだと思う
H1181  01:04:39.15–01:04:39.39  うん
H1182  01:04:40.27–01:04:42.67  えおわってどっちかってことかな。
H1183  01:04:42.75–01:04:44.59  多分どっちかってことだと思う。
C1181  01:04:45.88–01:04:46.92  何で逃げんだろう
H1184  01:04:46.03–01:04:47.47  何で逃げんだろう。
H1185  01:04:47.95–01:04:48.99  ま、バイクじゃない?
C1182  01:04:47.96–01:04:50.36  バイクじゃないですかバイクなりそうな気するけど
H1186  01:04:49.15–01:04:50.51  バイクになりそうな気するけど
C1183  01:04:51.00–01:04:54.57  ここから地下行けるからねその線路ここ入れんの?
H1187  01:04:51.15–01:04:53.71  こっから地下行けるからね、その線路、駅から。
H1188  01:04:54.03–01:04:55.15  ここ入れんの、これ
C1184  01:04:54.66–01:04:54.90  これ
C1185  01:04:56.74–01:05:01.70  ここにいっぱいいそうだけど何かラムのイメージで正面じゃなくてガレージからじゃない
H1189  01:04:56.99–01:04:58.35  ここにいっぱいいそうだけど。
H1190  01:04:58.71–01:04:59.75  なんかラムのイメージ
```

#### T01:05

```text
H1191  01:05:00.55–01:05:01.59  じゃなくて、ガレージからじゃない
C1186  01:05:04.18–01:05:04.34  の?
H1192  01:05:04.39–01:05:07.11  のねこれガレージ逃げじゃないんだ。
C1187  01:05:05.30–01:05:05.46  ガ
C1188  01:05:07.06–01:05:08.10  レージ逃げじゃね?
H1193  01:05:07.27–01:05:08.63  ガレージ逃げじゃね?
C1189  01:05:08.66–01:05:13.22  ガレージ逃げでここ通れなそうだけどな警察張ってそうじゃね?
H1194  01:05:08.87–01:05:13.59  ガレージ逃げでここ通れなそうだけどな、警察貼ってそうじゃね?
C1190  01:05:15.13–01:05:16.42  えっ地下地下?
H1195  01:05:15.19–01:05:16.63  え、地下地下
C1191  01:05:17.62–01:05:18.74  うん地下地下
H1196  01:05:17.75–01:05:19.35  うん、地下地下。
C1192  01:05:19.94–01:05:26.16  ここからだと教会前も近いよ入り口ユニオン地下かなえくんどこら辺に現地来れそう?
H1197  01:05:19.99–01:05:22.47  ここからだと教会前も近いよ。
H1198  01:05:22.55–01:05:23.75  入り口ユニオン地下。
H1199  01:05:24.23–01:05:26.47  金井君、どこらに元気これそう?
C1193  01:05:26.16–01:05:31.68  あと5分ぐらい
H1200  01:05:31.23–01:05:32.35  あと5分ぐらい。
C1194  01:05:33.20–01:05:33.60  OK
H1201  01:05:33.47–01:05:33.87  オッケー
C1195  01:05:35.92–01:05:38.80  かなえくんが来るまでにちょっとかなえくんが説明しやすい状況にしとこう。
H1202  01:05:35.95–01:05:39.23  金井君が来るまでにちょっと金井君が説明しやすい状況にしとこう。
C1196  01:05:39.12–01:05:42.08  どこまで理解しておいたらこっちの方で理解した
H1203  01:05:39.31–01:05:40.19  どこまで理解しておいた
C1197  01:05:43.84–01:05:47.60  こっちの名前OKラウドアプローチのじゃあ手引きを軽く読んどこう
H1204  01:05:44.03–01:05:44.91  星7 ok。
H1205  01:05:44.99–01:05:48.03  ラウダアプローチのじゃあ手引きを軽く読んどこう。
H1206  01:05:48.11–01:05:49.95  はい、そこ流しみだけ。
C1198  01:05:48.16–01:05:54.96  はいちょっと流し見だけはいかなえさんこれラブ金持ちするしないどっちになってる?
H1207  01:05:50.03–01:05:50.59  はい。
H1208  01:05:50.67–01:05:54.27  金井さん、これ選ぶ金持ちするしないどっち?
H1209  01:05:54.35–01:05:55.23  どっちになってる?
C1199  01:05:54.96–01:05:55.84  しない方でいいよ
H1210  01:05:55.31–01:05:55.95  2人の方でいい
H1211  01:05:55.95–01:05:56.11  よ
C1200  01:05:58.32–01:06:00.16  これ2人じゃなくてどっちか1人?
H1212  01:05:58.35–01:06:00.59  これ2人じゃなくてどっちが1人?
```

#### T01:06

```text
C1201  01:06:02.88–01:06:04.16  うん、どっちか1人で大丈夫
H1213  01:06:03.01–01:06:04.77  うん、どっちか1人で大丈夫。
C1202  01:06:06.32–01:06:08.00  うんラウド
C1203  01:06:10.16–01:06:13.76  ああ金井さんお願いします了解よし
H1214  01:06:10.37–01:06:11.81  金井さんお願いします。
H1215  01:06:12.37–01:06:13.09  了解。
H1216  01:06:13.41–01:06:14.21  よし。
C1204  01:06:15.12–01:06:16.40  ラウドアプロー
H1217  01:06:15.33–01:06:16.37  ラウドアプローチ
H1218  01:06:17.17–01:06:17.49  も
C1205  01:06:18.00–01:06:18.08  チ
C1206  01:06:20.80–01:06:22.08  そうねああ
H1219  01:06:21.17–01:06:21.81  そうね。
H1220  01:06:21.89–01:06:22.29  ああ
C1207  01:06:23.20–01:06:27.60  確かに外に回って1回回ってシャッター爆破してみたいなやってたな
H1221  01:06:23.41–01:06:24.77  確かに外に回
H1222  01:06:25.73–01:06:28.13  ってシャッター爆破してみたいなやってたな。
C1208  01:06:28.24–01:06:30.72  うん何かあったねあったなあ
H1223  01:06:28.45–01:06:29.97  うん、なんかあったね。
H1224  01:06:30.05–01:06:30.69  あったな。
H1225  01:06:31.59–01:06:34.87  あったよねなんかこういうの見ると、あったなってなるよね。
C1209  01:06:32.28–01:06:34.60  こういうの見るとあったなってなるよね
C1210  01:06:34.84–01:06:40.68  うんこれもうさすでにもうリログしといていい俺怖いからリログこれあれ必須?
H1226  01:06:34.95–01:06:37.83  うん、いや、これもうさ、すでにもうリログしといていい、
H1227  01:06:37.83–01:06:38.63  俺怖いから。
H1228  01:06:38.71–01:06:40.55  え、リロクこれ、あれ必須?
C1211  01:06:40.68–01:06:45.80  いや何かさ前カラスの時リログしたんだよな全員大型毎回いると思います
H1229  01:06:40.71–01:06:41.91  いや、なんかさ、前
H1230  01:06:42.55–01:06:44.31  カラスの時にリログしたんだよな、全員。
H1231  01:06:44.47–01:06:46.47  大型毎回いると思います。
H1232  01:06:46.63–01:06:48.39  いや、あ、毎回した方がいいややっぱ一応ね、
C1212  01:06:46.68–01:06:48.92  いやあ毎回いるのがやっぱ一応ね書いてあるその
H1233  01:06:48.39–01:06:48.95  書いてあるその
C1213  01:06:49.56–01:06:55.00  何かさメイズかなんかさシャッターの爆破にバグあるみたいなあったよねえっ
H1234  01:06:49.75–01:06:54.71  なんかさ、メイズかなんかさ、シャッターの爆破に場があるみたいなあったよね。
H1235  01:06:54.79–01:06:55.43  え?
C1214  01:06:55.40–01:06:59.88  書いてないから多分大丈夫だよね確かに書いてないよね誰かがどっかに書いてたんよな問い
H1236  01:06:55.59–01:06:59.83  書いてないから、多分大丈夫、誰かがどっかに書いてたんよな、
H1237  01:06:59.83–01:07:01.11  問い合わせんところかな。
C1215  01:06:59.88–01:07:00.92  合わせのところかな
```

#### T01:07

```text
C1216  01:07:02.04–01:07:06.14  うちどっかで文章を見たんだよなほう。
H1238  01:07:02.05–01:07:04.85  でもうちどっかで文章見たんだよな。
H1239  01:07:05.17–01:07:05.49  ほう
C1217  01:07:06.14–01:07:06.62  じゃあ。
C1218  01:07:08.62–01:07:09.02  どうだ。
H1240  01:07:08.77–01:07:09.57  どうだ?
C1219  01:07:10.78–01:07:11.66  俺なんか前。
H1241  01:07:10.85–01:07:17.41  俺なんか前あ、メイズのシャッター爆発できてできなかったみたいなのが1人いる
C1220  01:07:11.82–01:07:17.18  あ、メイズのシャッター爆発できて、できなかったみたいなのが一人いる。
C1221  01:07:17.66–01:07:18.22  ああ。
H1242  01:07:18.05–01:07:18.37  のかな
C1222  01:07:19.10–01:07:19.58  俺前。
C1223  01:07:20.54–01:07:23.66  ユニオンやった時の、三回ぐらいエラーで入れなくなって、
H1243  01:07:20.69–01:07:24.69  ユニオンやった時な3回ぐらいエラーで入れなくなってリロックしようと思ったら、
C1224  01:07:23.66–01:07:25.50  リロックしようと思ったら、それ怖かったからさ。
H1244  01:07:24.69–01:07:26.05  それ怖かったからさ。
C1225  01:07:26.54–01:07:27.26  早めにやりたいんだよ。
H1245  01:07:26.69–01:07:27.49  早めにやりたいんだよ。
C1226  01:07:27.26–01:07:28.94  とりあえず、リモセン行っといてもいいかも。
H1246  01:07:27.73–01:07:29.17  とりあえずリモ線行っといてもいいかも。
C1227  01:07:28.94–01:07:30.14  うん、ちょっと行ってくるわ。
H1247  01:07:29.25–01:07:30.45  うん、俺ちょっと行ってくるわ。
C1228  01:07:30.54–01:07:32.06  備えあれば、なんてやらですな。
H1248  01:07:30.69–01:07:32.13  備えあればなんてやらですな。
C1229  01:07:32.14–01:07:32.54  おいおい。
H1249  01:07:32.21–01:07:32.61  おいおい。
C1230  01:07:33.02–01:07:35.02  ああ、一人だけだ。
H1250  01:07:33.21–01:07:34.41  ああ、人もやれば嬉しいな。
H1251  01:07:34.49–01:07:35.13  1人だけだ
C1231  01:07:43.84–01:07:46.32  ピピピピピピピピピピ
H1252  01:07:44.09–01:07:44.65  ピピピ
H1253  01:07:45.69–01:07:46.65  ピピピ
C1232  01:07:47.44–01:07:48.00  はあ
H1254  01:07:47.61–01:07:47.77  は
C1233  01:07:49.92–01:07:53.36  りささこれ右左どっちがいいとかある
H1255  01:07:50.09–01:07:51.13  リサさ、これ
H1256  01:07:52.09–01:07:53.61  右左どっちがいいとかある?
H1257  01:07:53.69–01:07:58.17  しゃあのスカレージのチャーに右左どっち全然どっちでもいいっしょ
C1234  01:07:54.56–01:07:59.12  ガレージのジャーニー右左どっち全然どっちでもいいっすよじゃあ
H1258  01:07:59.13–01:07:59.45  じゃあ
```

#### T01:08

```text
C1235  01:08:01.20–01:08:03.36  うんこれ何だったっけ、配電盤の方。
H1259  01:08:01.47–01:08:03.47  うん、これなんだったっけ、配電版の方?
C1236  01:08:03.36–01:08:07.12  うち入って左に止めるわガレージ側から入って左。
H1260  01:08:03.55–01:08:05.55  うち入って左に止めるわ。
H1261  01:08:05.71–01:08:07.71  もうガレージ側から入って左。
C1237  01:08:07.76–01:08:09.36  入って右で止めますねうん
H1262  01:08:07.87–01:08:09.15  入って右で止めますね。
H1263  01:08:09.23–01:08:12.75  うんで、奥が
C1238  01:08:11.98–01:08:12.54  で奥が
H1264  01:08:14.03–01:08:15.79  どこだっけ、こ、どこのポジション行けばいいんだ、
C1239  01:08:14.06–01:08:18.62  どこだっけどこのポジションいけばいいんだこれ多分ジャーニーの前の壁の張り付きのとこ
H1265  01:08:15.79–01:08:15.95  これ。
H1266  01:08:16.03–01:08:19.15  多分ジャーニーの前の壁の貼り付きのとこかな。
C1240  01:08:18.62–01:08:20.54  かなあオッケーオッケーオッケーちょっとそれ
H1267  01:08:19.23–01:08:20.67  あ、ok okオッケー、ちょっとそれ
C1241  01:08:21.58–01:08:28.62  あのパラゴンの対岸緑のパラゴン止まってるところの対岸のまずそう反対側
H1268  01:08:22.67–01:08:24.19  パラゴンの対岸、
H1269  01:08:24.83–01:08:27.95  緑のパラゴン止まってるとこの対岸、まずそう、
H1270  01:08:28.11–01:08:29.07  反対側。
C1242  01:08:29.82–01:08:31.66  はいはいはいこっからカバーしてくれるんだ
H1271  01:08:30.07–01:08:32.31  はいはいはい、こっからカバーしてくれるんだ。
C1243  01:08:33.26–01:08:37.42  でもなんかグレクルらしいからなグレクルったえっこっちってスモーク持てない?
H1272  01:08:33.27–01:08:36.07  でもなんかグレくるらしいからなぁグレクト、
H1273  01:08:36.07–01:08:37.91  え、こっちってスモーク持てない?
C1244  01:08:37.42–01:08:37.50  い
C1245  01:08:39.02–01:08:42.38  やでもこれなんかさっきねその話をかけさせてたんだけどこれなんか
H1274  01:08:39.03–01:08:42.39  いやでもこれなんかさっきね、その話をかけそうとしてたんだけど、
H1275  01:08:42.39–01:08:44.71  こうなんかでもスモークどれぐらい届く方がさ、
C1246  01:08:42.66–01:08:45.54  スモークどれぐらい届く方がさ分かってないじゃんあんまり
H1276  01:08:44.71–01:08:46.47  分かってないじゃん、あんまり使ったことないで
C1247  01:08:45.78–01:08:50.10  使ったことないですワンチャン手前に落ちたらめちゃくちゃ利的じゃねえみたいなそう利的
H1277  01:08:46.79–01:08:49.51  ワンチャン手前に落ちたらめちゃくちゃ利的じゃねみたいな。
H1278  01:08:49.59–01:08:50.95  そう、利的グレー
C1248  01:08:50.58–01:08:53.78  グレーだったらどうしようって思うねいやそうめっちゃ利的グレーになり
H1279  01:08:51.11–01:08:55.83  だったらどうしようって思うでそう、めっちゃ利益グレーになり的スモーク咲いちゃいそうで、
C1249  01:08:53.94–01:08:59.06  利的スモーク炊いちゃいそうでちょっと怖いなってなってるでもこれ多分
H1280  01:08:55.83–01:08:57.59  ちょっと怖いなってなってる。
H1281  01:08:57.67–01:08:59.03  でも、これ多分
```

#### T01:09

```text
C1250  01:09:00.26–01:09:04.98  うちらの方が絶対その車線的には強いから弾打った方が強いんじゃないかな
H1282  01:09:00.53–01:09:03.25  うちらの方が絶対その車線的には強いから、
H1283  01:09:03.25–01:09:05.17  弾打った方が強いんじゃないかな
C1251  01:09:07.70–01:09:08.90  スモークとか投げないで
H1284  01:09:07.97–01:09:09.01  スモークとか投げないで。
C1252  01:09:10.34–01:09:11.70  何かグレーが来た時に
H1285  01:09:10.53–01:09:12.13  なんかグレが来た時に、その
C1253  01:09:12.82–01:09:15.30  奥の区画に逃げる時に車線がめっちゃ通るから
H1286  01:09:12.85–01:09:15.57  奥の区画に逃げる時に、車線がめっちゃ通るから
C1254  01:09:17.14–01:09:20.50  そのまあいいか確かにそのタイミングでスモークとか投げてる余裕ねえわ
H1287  01:09:17.33–01:09:21.49  そのまあいいか、確かにそのタイミングでスモークとか投げてる余裕ねえわない、
C1255  01:09:21.06–01:09:25.46  ない多分うちらがカバーしてあげる方が熱いと思う後ろ側から
H1288  01:09:21.49–01:09:24.85  多分、うちらがカバーしてあげる方が熱いと思う、
H1289  01:09:24.85–01:09:25.65  後ろ側から
C1256  01:09:26.50–01:09:26.90  頑張って
H1290  01:09:26.61–01:09:27.33  頑張ってきます。
C1257  01:09:28.26–01:09:33.06  確かにそのグレーが来たタイミングで後ろにいるかげつさんにカバーしてもらってうちらが1
H1291  01:09:28.56–01:09:32.72  確かに、そのグレが来たタイミングで、後ろにいる花月さんにカバーしてもらって、
H1292  01:09:32.72–01:09:34.16  うちらが1個奥に引くと
C1258  01:09:33.22–01:09:33.86  個奥に引くと
C1259  01:09:35.14–01:09:37.54  ジャニーの裏まで届かないんじゃない?
H1293  01:09:35.28–01:09:38.16  あジャニーの裏まで届かないんじゃないてか、
C1260  01:09:37.70–01:09:42.26  てかジャニー裏まで届く頃にはうちらのうちらから見えてて打てそうだけど
H1294  01:09:38.16–01:09:40.16  ジャニー浦まで届く頃には、うちらの
H1295  01:09:40.80–01:09:42.64  うちらから見えてて、打てそうだけど
C1261  01:09:43.22–01:09:48.02  えっあっいいですいいですこの画像あるじゃないですかこの画像の
H1296  01:09:44.16–01:09:46.72  あ、いいですこの画像あるじゃないですか。
H1297  01:09:46.80–01:09:48.00  この画像の
H1298  01:09:48.96–01:09:52.00  え、手前奥側がうちらが入る
C1262  01:09:49.08–01:09:51.80  手前奥側がうちらが入る
H1299  01:09:53.28–01:09:57.52  え、あれだよ、あのパラゴン側がシャッター出口で、
C1263  01:09:53.32–01:09:58.68  えっあれだよあのパラゴン側がシャッター出口であの警察が入ってくるんだよ
H1300  01:09:57.52–01:09:58.88  あの、警察が入ってくるんだよ。
C1264  01:09:59.48–01:10:02.68  そのうちらが爆破して入るとこってことですよねそうそうそうそう
H1301  01:09:59.77–01:10:02.01  そのうちらが爆破して入るとこってことですよね。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 01:10–01:20

[01:10](#t0110) · [01:11](#t0111) · [01:12](#t0112) · [01:13](#t0113) · [01:14](#t0114) · [01:15](#t0115) · [01:16](#t0116) · [01:17](#t0117) · [01:18](#t0118) · [01:19](#t0119)

#### T01:10

```text
H1302  01:10:02.09–01:10:03.21  そうそうそうそう。
C1265  01:10:03.24–01:10:08.20  だからうちらはこのもうほんとに画像の手前側スクリーンショット撮ってる側に
H1303  01:10:03.45–01:10:06.89  だからうちらはこのもう本当に画像の手前側、
H1304  01:10:06.89–01:10:08.41  スクリーンショット撮ってる側
C1266  01:10:08.60–01:10:14.04  貼り付けてる向こう寄りの方ってことかそうそうそうああ逆だと思ってたそういうことかシ
H1305  01:10:09.69–01:10:11.37  に張り付いての方ってことか。
H1306  01:10:11.45–01:10:11.93  そうそうそう。
H1307  01:10:12.01–01:10:14.01  ああ、逆がそういうことか。
C1267  01:10:14.04–01:10:16.04  ャッター側の方で戦えばいいんか
H1308  01:10:14.25–01:10:16.57  シャッター側の方で戦えばいいんか。
H1309  01:10:16.65–01:10:19.05  だから画像の左翼はこれ、穴開く前のシャッターってことだよね、
C1268  01:10:16.68–01:10:19.70  画像の左奥はこれ穴開く前のシャッターってことだよね恐らくうん、
H1310  01:10:19.05–01:10:19.45  おそらく。
H1311  01:10:19.53–01:10:21.21  うん、穴開く前のシャッター。
C1269  01:10:19.70–01:10:20.66  花開く前のシャッター。
C1270  01:10:21.14–01:10:22.50  こんな狭かったっけ、ところで。
H1312  01:10:21.37–01:10:21.69  こんな
H1313  01:10:21.69–01:10:23.13  狭かったっけ、ところで。
C1271  01:10:24.58–01:10:25.14  ところで。
H1314  01:10:24.89–01:10:29.61  ところで、シャッターがうち中入っ中で戦ったことないからわかんないんだよな。
C1272  01:10:25.54–01:10:26.26  シャッターが。
C1273  01:10:26.50–01:10:29.38  うち中入っ、中で戦ったことないから、わかんないんだよな。
C1274  01:10:29.62–01:10:32.42  こんな狭かった、あんま、わかんねえな、行ってみないと。
H1315  01:10:29.69–01:10:30.97  え、こんな狭かったあんま。
H1316  01:10:31.51–01:10:33.19  わかんねえな、行ってみないと。
C1275  01:10:35.62–01:10:37.21  じゃあ、ラムチが正しいよ。
H1317  01:10:35.91–01:10:37.67  じゃあラボ地が正しいよ
C1276  01:10:40.98–01:10:44.18  アメイズバンクルール違反して、冷や汗かいた覚えあるな、
H1318  01:10:41.35–01:10:44.47  メイズバンクルール違反して冷や汗かいた覚えあるな、
C1277  01:10:44.18–01:10:44.66  めっちゃ。
H1319  01:10:44.47–01:10:45.19  めっちゃ。
C1278  01:10:47.14–01:10:48.50  なん、何を違反したんですか。
H1320  01:10:47.67–01:10:48.55  何を違反したんですか?
C1279  01:10:48.50–01:10:50.02  いや、前さ、ドライブバイだった。
H1321  01:10:48.63–01:10:50.95  いや、前さ、ドライブバイだったんだけど、
C1280  01:10:50.68–01:10:55.48  2年前のギャングの時、あのさヘリ乗ってる人は地上にいる人撃っちゃいけないみたいな
H1322  01:10:50.95–01:10:55.67  2年前のギャングの時、あのさ、ヘリ乗ってる人は地上にいる人打っちゃいけないみたいな。
C1281  01:10:57.00–01:10:58.52  あったんよで
H1323  01:10:57.11–01:10:58.07  あったんよ。
H1324  01:10:59.19–01:10:59.75  なんか聞こえる。
```

#### T01:11

```text
C1282  01:11:00.20–01:11:05.48  あえて警察でのりあきさんがヘリ乗ってたんだけどヘリとヘリ同士で撃っちゃってて
H1325  01:11:00.51–01:11:03.63  ああやって警察でのり明さんがヘリ乗ってたんだけど、
H1326  01:11:03.63–01:11:05.95  ヘリとヘ同士で打っちゃってて、
C1283  01:11:07.48–01:11:13.00  のりあきさんが屋上に止まったのでもうちもうさ余韻で撃っててさずっと
H1327  01:11:07.55–01:11:11.39  のり明さんが屋上に泊まったのでもうちもさ、
H1328  01:11:11.71–01:11:13.23  余韻で打っててさ、ずっと
C1284  01:11:13.88–01:11:17.00  のりあきさんダウンしちゃってラッターさんに「それでやばいそれやばい」みたいな「
H1329  01:11:14.03–01:11:16.27  りさんダウンしちゃってラッパーさんに、それでやばい、
H1330  01:11:16.27–01:11:17.23  それやばいみたいな
C1285  01:11:18.84–01:11:22.20  一応降りてるから撃っちゃダメ」ってなってのりあきさんにめっちゃ謝った覚えある「マジ
H1331  01:11:18.99–01:11:20.59  一応降りてるから、打っちゃダメってなって、
H1332  01:11:20.59–01:11:22.11  乗り屋さんめっちゃ謝った覚えある。
H1333  01:11:22.19–01:11:23.87  マジごめんなさい、マジごめんなさいって。
C1286  01:11:22.20–01:11:23.40  ごめんなさいマジごめんなさい」って。
C1287  01:11:23.74–01:11:26.30  まあでもわざとじゃないならしょうがないですよね。
H1334  01:11:23.95–01:11:26.51  まあでも大阪じゃないならしょうがないですよね。
C1288  01:11:26.70–01:11:29.98  やっぱアドレナリン弾打ち出すと人ってアドレナリンが止まらなくて。
H1335  01:11:26.83–01:11:30.03  やっぱアドレナリン弾打ち出すと、人ってアドレナリンが止まらなくて。
C1289  01:11:30.38–01:11:31.50  おかしくなっちゃいますよね。
H1336  01:11:30.53–01:11:32.21  これがおかしくなっちゃいますよね。
C1290  01:11:31.50–01:11:32.22  うん。
C1291  01:11:33.18–01:11:34.30  すいません、何ですか。
H1337  01:11:33.49–01:11:34.77  すいません、何ですか?
C1292  01:11:37.42–01:11:38.62  すいません、僕たちの
H1338  01:11:37.65–01:11:38.93  すいません、僕たちの
C1293  01:11:39.66–01:11:41.50  話を盗み聞きしないでください。
H1339  01:11:39.89–01:11:41.97  話を盗み聞きしないでください。
C1294  01:11:42.54–01:11:45.26  でも地上に降りてるから今回はルール違反しようがない。
H1340  01:11:42.61–01:11:45.89  でも地上に降りてるから、今回はルール違反しようがない。
C1295  01:11:46.54–01:11:47.82  連携が大事なんですよ。
H1341  01:11:46.85–01:11:48.37  連携が大事なんですよ。
C1296  01:11:49.90–01:11:51.50  背中合わせの関係だもんね。
H1342  01:11:50.13–01:11:51.97  背中合わせの関係だもんね。
```

#### T01:12

```text
C1297  01:12:01.10–01:12:05.02  東と誰も配置されてないけど、傭兵入れるのかな?
H1343  01:12:01.50–01:12:02.14  東と
H1344  01:12:02.78–01:12:05.74  誰も配置されてないけど、傭兵入れんのかな?
C1298  01:12:05.02–01:12:12.70  傭兵入れるか、多分僕とかプリちゃんあたりかなのフレックス組が入るのかな?
H1345  01:12:06.86–01:12:09.26  傭兵入れるか、多分僕とか
H1346  01:12:10.30–01:12:10.78  プリちゃん
H1347  01:12:11.42–01:12:12.70  のフレックス組が入ってます。
H1348  01:12:12.78–01:12:12.94  あの
C1299  01:12:13.82–01:12:15.18  エリ要員が見つかりません。
H1349  01:12:13.90–01:12:15.82  エリ要員が見つかりません。
C1300  01:12:17.82–01:12:19.58  エリ要員が見つからないときた。
H1350  01:12:17.98–01:12:19.50  エリ要員が見つからない時
C1301  01:12:20.70–01:12:21.98  電話かけてみるね。
H1351  01:12:20.94–01:12:23.26  電話かけてみるね、出るかわかんないけど。
C1302  01:12:21.98–01:12:23.02  出るかわかんないけど。
C1303  01:12:24.94–01:12:26.62  ラディはどうしてんのよ。
H1352  01:12:25.18–01:12:27.02  ラディはどうしてんのよ。
C1304  01:12:28.32–01:12:29.52  警察にいたらどうしよう。
H1353  01:12:28.66–01:12:30.18  警察にいたらどうしよう。
C1305  01:12:31.36–01:12:31.84  いないわ。
H1354  01:12:31.46–01:12:32.50  いないわ。
C1306  01:12:33.60–01:12:37.20  え、でもなんかラティって傭兵か。
H1355  01:12:33.62–01:12:36.34  え、でもなんかラティって傭兵
H1356  01:12:36.98–01:12:37.30  か
H1357  01:12:39.86–01:12:40.82  だしょうよ。
C1307  01:12:40.56–01:12:46.32  スーパー店員やめててワンチャンスーパー店員のとこに出てない可能性かけてみるだけか
H1358  01:12:40.98–01:12:44.02  スーパー店員辞めてて、ワンチャンスーパー店員のとこに出て
H1359  01:12:44.18–01:12:47.06  ない可能性かけてみるだけかけてみよう
C1308  01:12:46.40–01:12:46.72  けてみよう。
C1309  01:12:47.76–01:12:49.19  なんかこの前ラティ
H1360  01:12:47.86–01:12:48.66  なんかこの前
C1310  01:12:50.80–01:12:52.40  ギャングの服着てたけど。
H1361  01:12:51.06–01:12:52.90  ギャングの服着てたけど。
C1311  01:12:53.44–01:12:54.00  傭兵じゃなかった。
H1362  01:12:53.54–01:12:54.26  傭兵じゃなかったよね。
C1312  01:12:54.00–01:12:54.96  傭兵だと思うよ。
H1363  01:12:54.34–01:12:55.22  傭兵だと思うよ。
C1313  01:12:56.56–01:12:58.96  なんかさ、何人かさ、もうあの、
H1364  01:12:56.88–01:12:59.68  なんかさ、何人かさ、もう、あの、
C1314  01:12:59.44–01:13:02.48  もうインできないから終わりますみたいな人いるじゃないですか。
H1365  01:12:59.68–01:13:02.48  もうインできないから終わりますみたいな人いるじゃないですか
```

#### T01:13

```text
C1315  01:13:03.10–01:13:03.50  ギャング?
H1366  01:13:03.28–01:13:03.84  ギャング?
C1316  01:13:03.66–01:13:07.42  ごめん、私が当たった日と別のところに今から行くから無理だと。
H1367  01:13:03.92–01:13:07.04  ごめん、私が当たった日と別のところに今から行くから、
H1368  01:13:07.04–01:13:10.00  無理だとでした金持ちをやめたんだ。
C1317  01:13:07.42–01:13:09.90  すまねえ、俺は金持ちをやめたんだ。
C1318  01:13:09.90–01:13:11.98  うわぁ、ガレージやりたかったけど。
H1369  01:13:10.08–01:13:12.48  うわー、カレージやりたかったけど。
C1319  01:13:12.94–01:13:13.50  すいません。
H1370  01:13:13.12–01:13:13.92  すいません。
C1320  01:13:14.46–01:13:15.98  全然大丈夫です。
H1371  01:13:14.72–01:13:16.16  全然大丈夫です。
C1321  01:13:15.98–01:13:17.26  ヘリでもいいですか?
H1372  01:13:16.24–01:13:17.60  ヘリでもいいですか?
C1322  01:13:17.58–01:13:18.06  はい。
H1373  01:13:17.76–01:13:19.04  はい、お願いします。
C1323  01:13:18.14–01:13:18.86  お願いします。
C1324  01:13:18.86–01:13:19.82  ありがとうございます。
H1374  01:13:19.12–01:13:19.92  ありがとうございます。
H1375  01:13:20.24–01:13:21.12  一人呼ぼうかよ。
C1325  01:13:20.78–01:13:22.54  俺が金持ちなんだ。
H1376  01:13:21.20–01:13:22.16  俺が金持ちだ
C1326  01:13:22.94–01:13:23.82  ヘリいない。
H1377  01:13:23.12–01:13:23.84  ヘリいない
H1378  01:13:24.72–01:13:25.52  展開になっちまう。
C1327  01:13:26.22–01:13:26.54  え?
H1379  01:13:26.56–01:13:28.32  え、無理でしょ、警察だから。
C1328  01:13:26.62–01:13:27.02  無理でし
H1380  01:13:28.80–01:13:30.40  お前らひりつきてんだろ
C1329  01:13:29.90–01:13:30.30  ょ、
C1330  01:13:31.58–01:13:32.30  警察だから。
C1331  01:13:32.38–01:13:33.82  何でもありやん、それ。
H1381  01:13:32.56–01:13:34.16  なんでも何でもありやんそれ。
C1332  01:13:37.54–01:13:38.42  どういうことな
H1382  01:13:37.76–01:13:38.64  どういうことなの?
C1333  01:13:40.01–01:13:40.18  んだ?
H1383  01:13:40.16–01:13:41.12  傭兵混ぜたです。
C1334  01:13:41.06–01:13:41.70  お願いします。
H1384  01:13:41.20–01:13:42.16  お願いします。
H1385  01:13:42.64–01:13:43.36  お願いします。
C1335  01:13:42.98–01:13:43.86  お願いします。
H1386  01:13:44.08–01:13:44.48  ありがとうございます
C1336  01:13:44.50–01:13:45.78  お願いします。
C1337  01:13:46.26–01:13:47.06  お願いします。
C1338  01:13:50.82–01:13:53.94  確かに警察が傭兵行っちゃダメってルールあるか?
H1387  01:13:50.88–01:13:53.92  確かに警察が傭兵行っちゃダメってルールあるか。
C1339  01:13:56.42–01:13:57.70  わあ、ジャーニーやりたかった。
H1388  01:13:56.55–01:13:58.15  うわあザーニーやりたかった
C1340  01:13:58.82–01:14:00.42  いないのか、マジでヘリ乗れる人。
H1389  01:13:59.03–01:14:01.75  いないのかマジでヘリのレベルシャカさんが来てくれたら
```

#### T01:14

```text
C1341  01:14:00.42–01:14:00.98  シャ
H1390  01:14:02.87–01:14:04.31  シカさん来ねえだろ
C1342  01:14:02.98–01:14:04.18  クさん来ねえだろ。
C1343  01:14:05.54–01:14:06.58  警察傭兵。
H1391  01:14:05.75–01:14:06.71  警察傭兵
C1344  01:14:08.98–01:14:10.18  しゃべんなきゃバレないんじゃね?
H1392  01:14:09.27–01:14:11.35  喋んなきゃバレないんじゃね、白田さん。
C1345  01:14:10.18–01:14:10.74  シャカさん。
H1393  01:14:13.11–01:14:14.47  え、もう決まったんすか?
C1346  01:14:13.14–01:14:14.50  え、もう決まったんすか?
C1347  01:14:14.50–01:14:19.06  ちなみにもう一人だけ当たれるっちゃ当たれるような気がしてるけど、
H1394  01:14:14.63–01:14:18.39  え、ちなみにもう1人だけ当たれるっちゃ当たれるような気がしてる
H1395  01:14:19.11–01:14:20.79  ちょっと待ってちょっと待ってちょっと待って、
C1348  01:14:19.30–01:14:22.26  ちょっと待って、ちょっと待って、今、かなえさんが聞いてくれてるから、
H1396  01:14:20.79–01:14:23.19  今かなえさんが聞いてくれてるから、それが終わってからに
C1349  01:14:22.34–01:14:23.46  それが終わってからにして。
C1350  01:14:23.86–01:14:26.02  それ聞いて意味あんのかよ。
H1397  01:14:24.25–01:14:26.57  それ聞いて意味あんのかよ。
H1398  01:14:27.85–01:14:28.41  わかんないだろ
C1351  01:14:28.98–01:14:29.78  いや、無理だろ。
H1399  01:14:29.05–01:14:29.93  いや、無理だろ
C1352  01:14:29.78–01:14:31.54  当たり前だろ。
H1400  01:14:30.81–01:14:31.61  当たりめえだろ
C1353  01:14:31.70–01:14:31.86  だ
C1354  01:14:33.78–01:14:34.26  ろうね。
H1401  01:14:34.01–01:14:35.53  だろうねだろうね
C1355  01:14:34.66–01:14:35.22  だろうね。
H1402  01:14:36.33–01:14:37.69  え金さん、これさ
C1356  01:14:36.34–01:14:37.70  え、かなえさん、これさ。
C1357  01:14:38.58–01:14:41.86  ネクロってヘリどうどうです?
H1403  01:14:38.89–01:14:42.33  ネクロってヘリとどうです?
C1358  01:14:47.14–01:14:49.86  もう乗れるんじゃん、アタックヘリじゃなかったらいいんじゃない?
H1404  01:14:47.29–01:14:50.17  もう乗れるんじゃん、アタックエンジンなかったらいいんじゃない?
C1359  01:14:50.18–01:14:51.54  しゃべれる人だったらいいと思う。
H1405  01:14:50.57–01:14:51.69  喋れる人だったらいいけど。
C1360  01:14:53.46–01:14:54.89  ごめん、サップもらっていいかな、エサ。
H1406  01:14:53.72–01:14:55.48  ごめん、サプもらっていいかな餌。
C1361  01:14:55.13–01:14:55.70  うん、待って。
C1362  01:14:56.82–01:14:57.70  裏目そっちにいるよ。
H1407  01:14:57.00–01:14:58.28  ラーメンそっちにいるよ。
C1363  01:14:58.34–01:14:59.62  どうしようかな、わかんないな。
H1408  01:14:58.36–01:15:01.64  どうしようかな、わかんないなヘ乗んないからわかんない。
C1364  01:14:59.94–01:15:01.06  僕ヘリ乗んないからわかんない。
```

#### T01:15

```text
C1365  01:15:02.90–01:15:03.62  ここにいます。
H1409  01:15:03.08–01:15:04.12  ここにいます。
C1366  01:15:04.18–01:15:04.58  えっと、
C1367  01:15:07.86–01:15:08.18  ありがとう。
H1410  01:15:07.96–01:15:08.36  ありがとう
C1368  01:15:09.86–01:15:10.58  わかんないね。
H1411  01:15:10.12–01:15:11.16  わかんないね。
C1369  01:15:11.78–01:15:12.18  ネクロ?
H1412  01:15:11.88–01:15:12.44  ネクロ?
H1413  01:15:15.88–01:15:20.20  え、一応なんか警察一緒にやってた時もネクロヘリは乗ってはいたけど。
C1370  01:15:15.94–01:15:20.10  一応なんか警察一緒にやってた時もネクロヘリは乗ってはいたけど。
C1371  01:15:20.18–01:15:21.14  じゃあうまそう。
H1414  01:15:20.28–01:15:21.24  え、じゃあうまそう。
H1415  01:15:22.03–01:15:26.83  そうなんかね、igleasseとかアタックとか覚えてないんだよなえじゃあ聞いてみる?
C1372  01:15:22.18–01:15:25.14  IGLヘリやったかアタックヘリやったか覚えてないんだよな。
C1373  01:15:25.54–01:15:26.58  え、じゃあ聞いてみる?
C1374  01:15:26.74–01:15:30.58  あ、えっと、配置今からかなえくんがまだ説明してくれるの待ちだから。
H1416  01:15:26.91–01:15:30.75  あ、えっと、配置今から金井君がまだ説明してくれるの街だから、
C1375  01:15:30.66–01:15:31.14  どうですか?
H1417  01:15:30.83–01:15:33.71  そうですね、多分私より金井さんの方が詳しいと思うから。
C1376  01:15:31.38–01:15:33.70  たぶん私よりかなえさんの方が詳しいと思うから。
C1377  01:15:33.70–01:15:37.86  うまかった覚えはあるんだけど、分野がアタックヘリだったから。
H1418  01:15:34.35–01:15:38.19  覚えはあるんだけど、うん分野がアタックエリアだった1ヶ月
C1378  01:15:38.66–01:15:38.82  あー。
C1379  01:15:40.42–01:15:41.70  ちょっと待って、おいかげつ。
H1419  01:15:40.59–01:15:41.79  ちょっと待って追いかけて
C1380  01:15:42.22–01:15:48.54  警察の時割とIGL練習してたような気がしたけど金持ち自信ないの?
H1420  01:15:42.51–01:15:43.71  警察の時、割と
H1421  01:15:44.43–01:15:46.27  igl練してたような気がしたけど
H1422  01:15:47.63–01:15:49.07  金持ち自信ないの?
C1381  01:15:49.50–01:15:53.58  うん何かユニオンは練習してたから、やりたかったんだけど
H1423  01:15:50.42–01:15:54.02  なんか、ユニオンは練習してたからやりたかったんだけど。
C1382  01:15:56.22–01:15:57.66  うんえっここ入れんの?
H1424  01:15:56.42–01:15:59.30  うん、え、ここ入れんのこれこっから?
C1383  01:15:57.66–01:15:58.70  これこっから?
```

#### T01:16

```text
H1425  01:16:02.58–01:16:05.94  え、一旦電話してみますか、それとも別の人で行く?
C1384  01:16:02.62–01:16:05.50  いったん電話してみますか、それとも別の人で行く?
C1385  01:16:07.02–01:16:09.18  いや一回聞いてもらっていいですか?
H1426  01:16:07.22–01:16:09.62  いや、1回来てもらっていいですか?
C1386  01:16:09.66–01:16:11.58  OK何かうん
H1427  01:16:09.70–01:16:10.02  ok
C1387  01:16:15.92–01:16:18.64  まあ来たるユニオンのために備えとくわ
H1428  01:16:16.50–01:16:18.90  来たるユニオンのために備えとくわ。
C1388  01:16:20.32–01:16:21.04  うん何か
H1429  01:16:20.59–01:16:21.07  うんなんか
C1389  01:16:24.88–01:16:25.28  どういうこと?
H1430  01:16:24.91–01:16:25.55  どういうこと?
C1390  01:16:25.36–01:16:25.76  銃を?
C1391  01:16:29.44–01:16:31.04  うんはあ
C1392  01:16:32.88–01:16:34.00  いないわ、ごめんなさい
H1431  01:16:33.07–01:16:34.19  いないわ、ごめんなさい
C1393  01:16:35.92–01:16:36.64  ああフ
C1394  01:16:38.40–01:16:41.04  ォローに言われるってことだあっえっう
H1432  01:16:38.51–01:16:39.71  フォローに生まれるってことだ
C1395  01:16:42.56–01:16:44.24  んネルさんネルさんって聞いた?
H1433  01:16:43.95–01:16:44.59  って聞いた?
C1396  01:16:44.24–01:16:44.80  えっと
C1397  01:16:48.16–01:16:49.20  ユニオンよりはないね。
C1398  01:16:49.52–01:16:53.83  ユニオンの方がいけるって思えるけど、レイズ、
H1434  01:16:50.53–01:16:53.81  ゆにゃんの方がいけるって思えるけど、メイズ
C1399  01:16:54.48–01:16:55.44  もう一回かけてみる。
H1435  01:16:54.61–01:16:58.77  もう1回かけてみたらあれでもさ、多分大金すんじゃね?
C1400  01:16:55.92–01:16:58.56  あれでもさ、たぶん大金すんじゃね?
H1436  01:16:59.09–01:17:02.05  あ、そうなんかそれも思ったんだけど、ここ結構街中で、
C1401  01:16:59.20–01:17:04.64  それも思ったんだけど、ここ結構街中で、地下逃げじゃないと思ってたからやめたんだよな。
```

#### T01:17

```text
H1437  01:17:02.05–01:17:04.85  その地下逃げじゃないと思ってたからやめたんだよな。
C1402  01:17:05.19–01:17:07.92  地下逃げならだけど、地下逃げなら。
H1438  01:17:08.93–01:17:09.09  この
C1403  01:17:09.20–01:17:09.68  なるほどね。
C1404  01:17:09.68–01:17:11.60  街中のバイクはあんま自信ないかも。
H1439  01:17:09.73–01:17:12.13  街中のバイクあんま自信ないかも。
C1405  01:17:12.16–01:17:15.52  山道とかあったら、もう一回かけてみるだけかけてみるか。
H1440  01:17:12.29–01:17:17.25  山道とかあったらもう1回かけてみるだけかけてみるかえねなんかスーパーにいない
C1406  01:17:15.52–01:17:19.04  えねえねえ、20日、20日、ネルさん。
H1441  01:17:17.73–01:17:19.09  か初かねるさん
C1407  01:17:20.32–01:17:21.12  はい、では持ってます。
H1442  01:17:20.52–01:17:24.04  はい、電話ありがとうかなえさん、初カネルさん聞いてもいい?
C1408  01:17:21.48–01:17:23.56  かなえさん、はつかねるさん聞いてもいい?
C1409  01:17:23.97–01:17:25.48  いや、あれ、俺スマホ出す。
H1443  01:17:24.20–01:17:27.88  いや、スマホ出せるあの一旦電話かけてみる。
C1410  01:17:25.48–01:17:27.64  え、ま、いったん電話かけてみる。
C1411  01:17:28.28–01:17:29.00  聞いてる途中?
C1412  01:17:29.56–01:17:30.76  離席中だった可能性。
H1444  01:17:29.72–01:17:30.76  離席中だった可能性
C1413  01:17:30.76–01:17:32.28  あ、あの、あれ、無理だったって。
H1445  01:17:31.48–01:17:32.52  あれ無理だったって
C1414  01:17:32.68–01:17:33.96  あ、オッケー、じゃあ、聞いてみよう。
C1415  01:17:37.08–01:17:38.92  これね、確かに傭兵行ってるかもな。
H1446  01:17:37.16–01:17:39.48  これね、確かに傭兵行ってるかもな。
C1416  01:17:39.64–01:17:41.32  え、これ、一人だけでいいの、バイク。
H1447  01:17:39.64–01:17:41.00  え、これ1人だけでいいの?
H1448  01:17:41.08–01:17:42.92  バイク、ベイトバイクいらんの?
C1417  01:17:41.32–01:17:42.44  ベイトバイクいらんの?
C1418  01:17:43.16–01:17:43.80  別にいいんだ。
H1449  01:17:43.24–01:17:43.96  別にいいんだ。
H1450  01:17:44.28–01:17:46.20  ギミックの人もえ、いません。
C1419  01:17:45.16–01:17:45.88  え、いません。
C1420  01:17:46.20–01:17:47.00  あ、バイクなんだ。
H1451  01:17:46.28–01:17:47.24  あ、バイクなんだ。
C1421  01:17:47.16–01:17:47.64  ええん。
H1452  01:17:47.32–01:17:49.08  え、これ今空探してる感じですか
C1422  01:17:47.80–01:17:49.00  これ、今、空探してる感じですか?
C1423  01:17:49.40–01:17:49.88  そういうことです。
C1424  01:17:50.77–01:17:52.44  あ、じゃあ、プリさん、ちょっと、落ち着け。
H1453  01:17:51.14–01:17:52.82  ちょっとプリンさん、ちょっと落ち着け
C1425  01:17:53.56–01:17:56.28  え、おすすめのヘリノリさんいるんですか?
H1454  01:17:54.58–01:17:56.42  おすすめのヘリノリさんいるんですか?
C1426  01:17:56.52–01:17:58.60  もしかして、ラッタさんって連絡しました?
H1455  01:17:56.74–01:17:58.90  もしかしていますラタさんって連絡しました?
C1427  01:17:58.84–01:18:00.76  あ、あのね、いないっすね、たぶん。
H1456  01:17:58.98–01:18:00.82  あ、あのね、いないっすね、多分。
```

#### T01:18

```text
C1428  01:18:00.76–01:18:01.64  あ、いないっすね、青木さん。
H1457  01:18:00.90–01:18:01.30  あ、いないですね
C1429  01:18:01.64–01:18:03.64  あの、スマホ2つ持ってる方います。
H1458  01:18:02.10–01:18:03.86  スマホ2つ持ってる方います
C1430  01:18:04.44–01:18:04.84  ちょっといない。
C1431  01:18:05.08–01:18:05.56  なくね?
H1459  01:18:05.62–01:18:06.02  ね?
C1432  01:18:05.96–01:18:06.36  それは。
H1460  01:18:06.10–01:18:08.18  それはマジでいないわ。
C1433  01:18:06.60–01:18:07.56  マジでいないわ。
C1434  01:18:08.76–01:18:10.92  整理整頓しすぎて、スマホなくなっちゃった。
H1461  01:18:08.98–01:18:11.54  整理整頓しすぎてスマホなくなっちゃった。
C1435  01:18:12.44–01:18:12.84  ヘリみたい?
C1436  01:18:13.48–01:18:13.80  え?
H1462  01:18:13.54–01:18:14.18  え?
C1437  01:18:14.36–01:18:14.84  そんなことある?
H1463  01:18:14.50–01:18:14.90  そんなことある?
C1438  01:18:14.84–01:18:17.48  だって、自分のスマホあげたら、自分のアカウントで、
H1464  01:18:14.98–01:18:17.62  だって自分のスマホあげたら自分のアカウントで、
C1439  01:18:17.48–01:18:17.64  え?
H1465  01:18:17.62–01:18:18.58  え、待って、なんかうち
C1440  01:18:17.72–01:18:20.76  待って、なんかうち、2個持ってるうち。
H1466  01:18:19.22–01:18:20.58  に222個持ってる?
C1441  01:18:20.92–01:18:23.08  ちょうだい、ちょうだい、ちょうだい、ちょうだい。
C1442  01:18:23.56–01:18:24.92  なんでうち2個持ってんの?
H1467  01:18:23.75–01:18:25.11  なんでうち2個持ってんの?
C1443  01:18:24.92–01:18:25.40  ちょうだい。
C1444  01:18:25.88–01:18:27.88  人に盗、人のをあげるべき。
H1468  01:18:27.51–01:18:28.23  あげるべきありがとう
C1445  01:18:27.88–01:18:28.44  ありがとう。
C1446  01:18:28.92–01:18:29.48  すごい。
H1469  01:18:29.19–01:18:33.51  すごい、こんなにヘリっていないんだ救急隊の風磨さんは?
C1447  01:18:29.48–01:18:31.40  あ、こんなにヘリっていないんだ。
C1448  01:18:31.80–01:18:33.16  救急隊の風磨さんは。
C1449  01:18:33.40–01:18:34.68  救急隊ダメじゃね。
H1470  01:18:33.59–01:18:34.79  救急隊ダメじゃね?
C1450  01:18:34.76–01:18:35.72  あれ良くなっただけ。
H1471  01:18:34.87–01:18:35.91  あれ良くなったんだっけ?
C1451  01:18:36.12–01:18:37.64  あ、救急隊、救急隊オッケー。
H1472  01:18:36.95–01:18:38.39  救急隊okokなんだ
C1452  01:18:37.64–01:18:38.44  あ、オッケーなんだ。
C1453  01:18:38.44–01:18:40.92  救急隊にヘリみんな乗ってるから、慣れてんじゃね。
H1473  01:18:39.19–01:18:41.03  ヘリみんな乗ってるから慣れてんじゃね?
C1454  01:18:41.48–01:18:43.56  まあ、報告とかはまた別なのか。
H1474  01:18:41.67–01:18:43.83  ま報告とかはまた別なのか
C1455  01:18:46.60–01:18:47.64  え、でも、メイズ。
H1475  01:18:46.71–01:18:47.83  えでもメイズ
C1456  01:18:48.60–01:18:49.48  メイズって。
H1476  01:18:48.79–01:18:49.43  メイズって
C1457  01:18:49.72–01:18:52.92  あ、プリちゃん、それ、うちの花子の子供用携帯だわ。
H1477  01:18:49.96–01:18:53.16  あ、プリちゃん、それうちの花子の子供用携帯だわ。
C1458  01:18:53.08–01:18:54.20  メイズはサポートかな。
H1478  01:18:53.72–01:18:57.64  サポートかな上の屋上を殺させないためのヘリか嘘、
C1459  01:18:54.28–01:18:57.08  上の屋上を殺させないためのヘリ。
C1460  01:18:57.08–01:18:58.12  嘘、返さなくていい。
H1479  01:18:57.64–01:18:58.28  返さなくていい。
C1461  01:18:58.20–01:18:59.72  あ、じゃ、あれじゃない。
H1480  01:18:58.36–01:19:00.12  ああ、じゃああれじゃない?
```

#### T01:19

```text
H1481  01:19:00.44–01:19:01.96  え、ヘリが運転
C1462  01:19:00.48–01:19:03.92  ヘリが運転できればさ、よくないの?
H1482  01:19:01.96–01:19:02.60  できればさ
H1483  01:19:03.48–01:19:04.04  よくないの?
H1484  01:19:04.28–01:19:04.92  待ちした。
C1463  01:19:04.80–01:19:07.20  うわ、接続できねえからまず。
H1485  01:19:05.00–01:19:05.32  うわー
H1486  01:19:06.04–01:19:07.48  接続できねえからまず。
H1487  01:19:07.56–01:19:10.60  うんと避ければ、できればコールはした
C1464  01:19:07.68–01:19:10.48  よければ、できればコールはした
H1488  01:19:13.08–01:19:14.28  彼のレカさんとか
C1465  01:19:13.20–01:19:13.28  の。
C1466  01:19:13.28–01:19:16.40  麗華さんとか、麗華さんいたかな?
H1489  01:19:15.40–01:19:16.68  れかさんいたかな
C1467  01:19:18.00–01:19:20.00  麗華さん、今日なんかインしてない気がする。
H1490  01:19:18.12–01:19:20.12  レカさん、今日なんかいいにしてない気がする。
C1468  01:19:20.00–01:19:21.84  あっ、一回再起してくる方がいい。
H1491  01:19:20.20–01:19:20.44  あ。
H1492  01:19:20.95–01:19:23.27  1回再起してくる方いや、いないわ。
C1469  01:19:21.84–01:19:22.64  いや、いないわ。
C1470  01:19:27.68–01:19:31.92  風磨さんって、警察大型とか行ったことあんのかな?
H1493  01:19:27.91–01:19:28.87  風磨さんって
H1494  01:19:30.31–01:19:31.99  大型とかやったことあんのかな
C1471  01:19:32.98–01:19:36.10  ああ無線大型の無線に入ってるってことか
H1495  01:19:33.11–01:19:34.31  あ無線?
H1496  01:19:34.55–01:19:36.63  大型の無線に入ってるってことか?
C1472  01:19:41.62–01:19:47.22  これはいないいないのかもしれないすごいサプついてるのとついてないのとこんな音違う
H1497  01:19:41.75–01:19:44.15  これはいない、いないのかもしれない。
H1498  01:19:44.31–01:19:48.55  すごいサプついてるのとついてないのにこんな時はqちゃんとかかなえさん
C1473  01:19:47.62–01:19:48.58  のかなえさん
C1474  01:19:49.70–01:19:52.18  救急隊の人に手当たり次第にかけていいの?
H1499  01:19:49.99–01:19:52.23  救急隊の人に手当たり次第かけていいの?
C1475  01:19:52.74–01:19:57.78  いいよあいいんだOK何か犯罪やってる人から優先してかけてくれる
H1500  01:19:53.16–01:19:54.28  よあ、いいんだ。
H1501  01:19:54.36–01:19:55.40  okなんか
H1502  01:19:56.04–01:19:57.48  犯罪やってる人から優先してる
C1476  01:19:58.26–01:20:01.70  ガチで分からんそれは誰なのかQちゃんは?
H1503  01:19:58.52–01:20:00.68  ガチでわからん、それは誰なのか。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 01:20–01:30

[01:20](#t0120) · [01:21](#t0121) · [01:22](#t0122) · [01:23](#t0123) · [01:24](#t0124) · [01:25](#t0125) · [01:26](#t0126) · [01:27](#t0127) · [01:28](#t0128) · [01:29](#t0129)

#### T01:20

```text
H1504  01:20:01.16–01:20:02.12  qちゃんは?
C1477  01:20:02.10–01:20:06.66  じゃあQちゃんかけてみろえっいいんだよね救急隊のOKOK傭兵は救急隊の人
H1505  01:20:02.20–01:20:03.08  じゃqちゃんかけてみろ。
H1506  01:20:03.16–01:20:05.00  え、いいんだよね、救急隊の。
H1507  01:20:05.08–01:20:05.56  オッケー、オッケー。
H1508  01:20:05.64–01:20:06.76  洋平は救急隊は
C1478  01:20:07.70–01:20:09.78  全部あの来ていいコメントありがとう。
H1509  01:20:07.88–01:20:09.72  全部、あの、来ていいコメントは。
C1479  01:20:09.78–01:20:11.46  Qちゃん今何してる?
H1510  01:20:09.80–01:20:11.88  qちゃん、今何してる?
C1480  01:20:13.46–01:20:17.14  Qちゃんさメイズバンクのさヘリの傭兵来ない?
H1511  01:20:13.56–01:20:17.56  qちゃんさあ、メイズバンクのさ、ヘリの傭兵来ない?
C1481  01:20:18.26–01:20:25.62  うわメイズか私でもヘリガチでヘリアタックとかできないよなんか
H1512  01:20:18.52–01:20:20.68  うわーメイズか。
H1513  01:20:21.45–01:20:26.01  あ、でもヘリガチでヘリアタックとかできないよなんか
C1482  01:20:26.66–01:20:28.98  あの屋上の人たちが
H1514  01:20:26.81–01:20:28.89  あの屋上の人たちが
C1483  01:20:30.26–01:20:34.90  ヘリアタックされないようにあのヘリアタックっていうかブレキでされないようにカバー
H1515  01:20:30.49–01:20:32.73  ヘリアタックされないように、あの
H1516  01:20:32.89–01:20:36.25  ヘリアクてかブレキレされないようにカバーして欲しいのがメインっぽい。
C1484  01:20:34.90–01:20:39.06  してほしいのがメインっぽいあとは見れる時に周りの様子見てくれたらみたいな。
H1517  01:20:36.33–01:20:39.37  まああとは見れる時に周りの様子見てくれたらみたいな。
H1518  01:20:39.69–01:20:40.25  はるちゃん
C1485  01:20:39.70–01:20:40.10  ちゃん
C1486  01:20:41.46–01:20:41.86  はる
H1519  01:20:41.69–01:20:42.33  ある?
H1520  01:20:43.93–01:20:45.13  あ、あるいない?
C1487  01:20:43.94–01:20:44.58  あっはるいない
C1488  01:20:46.02–01:20:49.38  ちょっとさ2分後ぐらいにもう一回電話していい分かったありがとうはい、
H1521  01:20:46.09–01:20:48.01  ちょっとさ、2分後ぐらいにもう1回電話していい?
H1522  01:20:48.09–01:20:49.13  分かった、ありがとう。
H1523  01:20:49.21–01:20:50.33  はい、ごめんね。
C1489  01:20:49.38–01:20:49.78  ごめんね
C1490  01:20:57.46–01:20:57.78  どうでした?
H1524  01:20:57.65–01:20:58.45  どうでした?
C1491  01:20:58.66–01:21:01.86  えっとね2分後にもう一回電話するだってはい2分後
H1525  01:20:58.77–01:21:00.61  えっとね、2分後にもう1回電話するだって。
```

#### T01:21

```text
H1526  01:21:01.33–01:21:02.69  はい、日本語会社だよね
C1492  01:21:03.06–01:21:05.54  いやえっとかなえさんになりました
H1527  01:21:03.33–01:21:06.13  いや、えっと、金井さんになりました、
C1493  01:21:06.58–01:21:07.06  金持ち
H1528  01:21:06.77–01:21:07.17  金持ち
C1494  01:21:09.38–01:21:12.34  あ待って金持ちじゃなくなったことしか聞いてないから、
H1529  01:21:09.57–01:21:12.61  あー待って、金持ちじゃなくなったことしか聞いてないから、
C1495  01:21:12.34–01:21:14.20  聞いてきますさん
H1530  01:21:12.61–01:21:13.25  聞いてきます。
H1531  01:21:13.33–01:21:14.69  え、金井さん。
C1496  01:21:15.64–01:21:15.96  はい
H1532  01:21:15.81–01:21:16.45  はい。
C1497  01:21:17.32–01:21:20.36  これラムチは金持ちじゃないだけで回収はするの?
H1533  01:21:17.41–01:21:20.69  これ、ラムチは金持ちじゃないだけで、回収はするの?
C1498  01:21:21.56–01:21:22.12  いやしない
H1534  01:21:21.80–01:21:22.36  いやしない
C1499  01:21:33.00–01:21:39.80  これあれかジャニーは真ん中を頭にしてくっつけてこれパラゴンは2台なのかな入れんの
H1535  01:21:33.24–01:21:37.00  これ、あれか、ジャニーは真ん中を頭にしてくっつけて、
H1536  01:21:37.00–01:21:40.44  これパラゴンは2台なのかな、入れんの。
C1500  01:21:42.04–01:21:43.72  トラックこれか
H1537  01:21:42.28–01:21:44.36  トラック、あ、トラックこれか。
H1538  01:21:45.16–01:21:47.64  いや、多分前台は入らないから、あ、そう、
C1501  01:21:45.22–01:21:50.58  いや多分前代は入らないからあっそううちとりさの分入れてんのかなこれうんだと思います
H1539  01:21:47.64–01:21:49.64  うちとリサの分入れてんのかな、これ。
H1540  01:21:49.72–01:21:50.68  うん、だと思う。
C1502  01:21:51.54–01:21:54.34  あっ自分の分の車ああそういうことか持ってきてない?
H1541  01:21:51.64–01:21:53.08  あ、でも自分の分の車。
H1542  01:21:53.16–01:21:53.96  ああ、そういうことか。
H1543  01:21:54.04–01:21:54.52  できない?
C1503  01:21:54.50–01:21:59.54  あっうち車庫に送るよ送るよあっいいっすかえっと8013の相談してくださいよミー
H1544  01:21:54.76–01:21:56.28  私車庫に送るよ、送るよ。
H1545  01:21:56.36–01:21:59.96  あ、いいすか、えっと、8013の相談してくださいよ。
```

#### T01:22

```text
C1504  01:22:00.89–01:22:01.38  ファイ行くぞ
H1546  01:22:00.92–01:22:01.72  ミファ行くぞ
C1505  01:22:04.82–01:22:10.34  8013にお願いします8013あっはいはいはいそこに置いてきてるこれ乗れない1人乗り
H1547  01:22:05.08–01:22:06.52  8013にお願いします。
H1548  01:22:06.60–01:22:08.36  8013あ、はいはいはい。
H1549  01:22:08.68–01:22:09.24  そこに置いて。
H1550  01:22:09.32–01:22:10.04  あ、これ乗れない。
H1551  01:22:10.12–01:22:11.00  1人乗り。
C1506  01:22:12.18–01:22:14.50  あっ置いてきてんのねこれあっそうなんですよ
H1552  01:22:12.28–01:22:13.72  あ、置いてきてんのね、これ。
H1553  01:22:13.80–01:22:14.92  あ、そうなんですよ。
C1507  01:22:24.46–01:22:24.78  うん。
C1508  01:22:27.90–01:22:28.62  過ぎてる。
H1554  01:22:28.24–01:22:28.80  すぎるー。
C1509  01:22:28.62–01:22:28.70  お
C1510  01:22:35.58–01:22:36.86  さらせありがとうございます。
H1555  01:22:35.84–01:22:37.12  参戦ありがとうございます。
C1511  01:22:36.94–01:22:37.18  はい。
H1556  01:22:37.20–01:22:37.52  はい
C1512  01:22:38.30–01:22:38.94  おぞす。
H1557  01:22:38.40–01:22:39.36  おぞっす。
C1513  01:22:52.78–01:22:54.30  この近距離で道に迷った。
H1558  01:22:53.01–01:22:54.93  この近距離で道に迷った。
```

#### T01:23

```text
C1514  01:23:03.42–01:23:04.46  で、ここから金回収。
C1515  01:23:05.50–01:23:08.06  で、ここからいろいろあり、ウープもあり、
C1516  01:23:08.86–01:23:10.62  ポケモン終わったら出れるようになったら、
C1517  01:23:11.34–01:23:12.78  ここにあるトラックが。
C1518  01:23:12.78–01:23:14.54  高いそうだな、普通に。
H1559  01:23:13.89–01:23:14.29  普通。
C1519  01:23:14.62–01:23:15.26  めっちゃ強くね。
C1520  01:23:30.29–01:23:34.12  うん別にヘリ嫌がってないよどっちでもいいよって言ったさっき
H1560  01:23:30.36–01:23:33.96  うん、別にヘリ嫌がってないよ、どっちでどっちでもいいよってやった、
H1561  01:23:33.96–01:23:34.20  さっき
C1521  01:23:37.88–01:23:44.28  はいあっもしもしはいパルちゃんいけるってあっオッケーありがとう
H1562  01:23:38.04–01:23:40.60  はいあ、もしもしはい
H1563  01:23:41.24–01:23:42.68  はるちゃんいけるって。
H1564  01:23:42.76–01:23:44.44  あ、okありがとう。
C1522  01:23:44.60–01:23:49.16  Qちゃんまたじゃあ違う時一緒にやってねいやマジでヘリはちょっといけるわ聞こえてない
H1565  01:23:44.76–01:23:47.16  qちゃんまたじゃあ違う時一緒にやってね。
H1566  01:23:47.24–01:23:50.20  いや、マジでヘリは聞こえてない聞こえてない、
C1523  01:23:49.56–01:23:52.52  聞こえてないうんじゃあ弾打ちに来てまた
H1567  01:23:50.20–01:23:50.52  聞こえてない。
H1568  01:23:50.60–01:23:51.80  うん、じゃあ弾打ちに来て。
H1569  01:23:52.49–01:23:52.81  また
C1524  01:23:53.24–01:23:58.60  うん弾打ちに行くじゃあパルちゃんの連絡先渡すからパルちゃんにもあれでも救急隊だよね
H1570  01:23:53.45–01:23:54.81  うん、たまうちに行く。
H1571  01:23:55.13–01:23:58.81  パルちゃんの連絡先渡すから、パルちゃんにも行くあれでも救急隊だよね。
C1525  01:23:59.16–01:24:03.30  あっ救急隊救急隊はいはいはいじゃあうちが電話するわステートからオッケーオッケーはい
H1572  01:23:59.37–01:24:00.25  聞けた救急隊。
```

#### T01:24

```text
H1573  01:24:00.33–01:24:05.45  はいはいはい、じゃあうちが電話するわ、ステートから okはいないからヘリを貸してほ
C1526  01:24:03.30–01:24:03.86  ありがとう
H1574  01:24:05.45–01:24:05.77  しい。
C1527  01:24:05.62–01:24:08.18  はいオッケーじゃあねじゃあねえ
H1575  01:24:05.93–01:24:06.65  はい、ok
H1576  01:24:07.29–01:24:13.05  じゃあね、ヘリパルさんが来てくれる。
C1528  01:24:10.42–01:24:12.66  えっとねヘリパルさんが来てくれる
C1529  01:24:15.14–01:24:19.38  パルさんって救急隊の方ですよねそうそう救急隊傭兵オッケーらしい
H1577  01:24:15.29–01:24:17.37  パルさんって救急隊の方ですよね。
H1578  01:24:17.45–01:24:19.77  そうそう、救急隊傭兵okらしい。
C1530  01:24:20.18–01:24:22.66  あっ救急隊っていいんだ何回そのやり取りしてんね
H1579  01:24:20.25–01:24:22.89  あ、救急隊っていいんだ何回そのやり取りしてんねん。
C1531  01:24:24.34–01:24:28.74  んパルさん呼ぶねうちのうちの風呂が貸すわピンクのあっこれやこれ
H1580  01:24:24.48–01:24:25.84  なパルさん呼ぶね。
H1581  01:24:25.92–01:24:28.32  うちの、うちのフロー貸すわ、ピンクの。
C1532  01:24:29.22–01:24:31.54  あっ簡単にちょっと一回乗ってこれはい
C1533  01:24:33.12–01:24:38.72  なんか前セリーが救急隊の時にダメって言われてセリー救急隊やめてたから大丈夫になったよ
H1582  01:24:33.36–01:24:36.64  なんか前セリーが救急隊の時にダメって言われて、
H1583  01:24:36.64–01:24:38.72  セリー救急隊やめてるんで大丈夫だったよ
C1534  01:24:39.52–01:24:44.00  あっパルさんえっとメイズの傭兵お願いするっていう
H1584  01:24:39.68–01:24:43.12  あ、パルさん、えっと、メイズの傭兵お願い
H1585  01:24:43.76–01:24:44.40  するっていう
C1535  01:24:45.20–01:24:50.32  話のそうですそうですそうですえっと私のピンクフロガーを貸すので
H1586  01:24:45.36–01:24:45.92  話の。
H1587  01:24:46.48–01:24:50.32  そうです、そうです、そうです、えっと、私のピンクフロガーをちょっと貸すので
C1536  01:24:52.00–01:24:52.16  えっと
C1537  01:24:53.76–01:24:58.00  えっとあってか時間が21時40分からなんですよ結構すぐなんですけど大丈夫ですか
H1588  01:24:53.92–01:24:56.64  えっと、あ、てか時間が21時40分からなんですよ、
H1589  01:24:56.64–01:24:58.40  結構すぐなんですけど、大丈夫ですか?
C1538  01:24:58.32–01:25:02.72  大丈夫ですえっと服装からっすよね多分確かに
H1590  01:24:58.56–01:24:59.28  大丈夫です
```

#### T01:25

```text
H1591  01:25:00.48–01:25:02.08  服装からっすよね、多分。
H1592  01:25:02.40–01:25:03.28  確かに。
H1593  01:25:03.44–01:25:04.80  あ、なんかどっか貼ってますか?
C1539  01:25:03.54–01:25:07.70  何かどっか貼ってますかあの半グレみたいなちょっと待ってくださいね
H1594  01:25:04.88–01:25:05.04  あの
H1595  01:25:05.76–01:25:06.88  半グレみたいな。
H1596  01:25:06.96–01:25:07.92  ちょっと待ってくださいね
C1540  01:25:10.10–01:25:14.10  半グレ共通連絡にありますありますあります
H1597  01:25:10.32–01:25:12.08  ハングレ共通連絡に
H1598  01:25:13.20–01:25:14.56  あります、あります、あります。
C1541  01:25:14.74–01:25:19.22  ピンクギャング女性服ありますそしたら作ってもらったら
H1599  01:25:14.88–01:25:17.20  ピンクギャング女性服あります。
H1600  01:25:17.36–01:25:19.04  そしたら作ってもらったら
C1542  01:25:20.02–01:25:24.50  えっと7031の上のヘリガレージあるとこ
H1601  01:25:20.72–01:25:24.72  7031の上のヘリガレージあるとこ。
C1543  01:25:26.50–01:25:30.74  分かりますあっそうですそうですそうですそこで待ってるんで来てもらっても大丈夫ですか
H1602  01:25:26.76–01:25:28.52  おかわりありますあ、そうです、そうです、
H1603  01:25:28.52–01:25:28.84  そうです。
H1604  01:25:28.92–01:25:31.24  そこで待ってるんで、来てもらっても大丈夫ですか?
C1544  01:25:30.74–01:25:36.02  了解ですお願いしますはいありがとうございますではまたあとではい
H1605  01:25:31.32–01:25:31.88  了解です。
H1606  01:25:32.20–01:25:33.08  お願いします。
H1607  01:25:33.16–01:25:34.52  はい、ありがとうございます。
H1608  01:25:34.60–01:25:35.72  じゃあまた後で。
H1609  01:25:35.80–01:25:36.44  はい。
H1610  01:25:37.56–01:25:39.56  あ、もう無線のこと言い直された後で。
C1545  01:25:37.76–01:25:39.84  もう無線のこと言うの忘れちゃった。
H1611  01:25:39.72–01:25:40.52  いい方いますか?
C1546  01:25:40.48–01:25:41.76  いなかったら戻してきます。
H1612  01:25:40.68–01:25:42.28  いなかったら戻してきます。
C1547  01:25:42.72–01:25:44.08  パルさんにヘリ貸してきます。
H1613  01:25:42.92–01:25:44.28  カルサにヘリ貸してきます。
C1548  01:25:45.52–01:25:46.08  大丈夫。
H1614  01:25:45.72–01:25:46.60  大丈夫。
C1549  01:25:46.40–01:25:49.84  レッドリバイブ賞味期限結構あるやつ?
H1615  01:25:46.68–01:25:47.48  レッドリバイブ
H1616  01:25:48.60–01:25:50.36  賞味期限結構あるやつ。
C1550  01:25:50.96–01:25:52.56  3分の半分ないぐらい。
H1617  01:25:51.32–01:25:53.00  半分、半分ないぐらい。
H1618  01:25:53.08–01:25:53.24  これ
C1551  01:25:53.76–01:25:56.56  これもうあと2センチで切れちゃうから、ちょっともらっていい?
H1619  01:25:54.04–01:25:56.60  もうあと2線図で切れちゃうから、ちょっともらっていい?
```

#### T01:26

```text
C1552  01:26:08.76–01:26:10.44  待ってうち風呂があるよな。
H1620  01:26:08.85–01:26:10.69  待って、うち風呂があるよな。
C1553  01:26:10.60–01:26:11.48  昨日乗ったっけ?
H1621  01:26:10.77–01:26:12.05  昨日乗ったっけ?
C1554  01:26:14.68–01:26:15.72  びっくりした。
H1622  01:26:14.93–01:26:15.89  びっくりした。
C1555  01:26:15.72–01:26:16.36  そりゃそうか。
H1623  01:26:15.97–01:26:17.09  そりゃそうか。
C1556  01:26:23.72–01:26:24.60  98。
H1624  01:26:23.97–01:26:25.09  9 8。
C1557  01:26:25.96–01:26:26.84  修理してくるか。
H1625  01:26:26.34–01:26:28.34  修理してくるか、一応
C1558  01:26:27.64–01:26:28.04  一応。
C1559  01:26:30.92–01:26:32.92  100で渡したいところではある。
H1626  01:26:31.22–01:26:33.62  100で渡したいところではある。
C1560  01:26:34.60–01:26:37.96  出張メカニック呼びますけど、車直してほしい人いますか?
H1627  01:26:34.90–01:26:38.10  出張メカニック呼びますけど、車直してほしい人いますか?
C1561  01:26:38.28–01:26:39.88  はい、ヘリ直してほしいです。
H1628  01:26:38.42–01:26:40.18  はい、減り直してほしいです。
C1562  01:26:40.12–01:26:40.68  大丈夫です。
H1629  01:26:40.26–01:26:40.82  大丈夫です
```

#### T01:27

```text
C1563  01:27:02.52–01:27:02.76  今ね、
C1564  01:27:04.28–01:27:05.17  時給で言ったら、
C1565  01:27:06.28–01:27:07.48  どうだろう、もうちょっとで多分、
H1630  01:27:06.40–01:27:07.76  どうだろうもうちょっとで多分
C1566  01:27:08.84–01:27:11.16  1億円、1億円いかないくらいじゃないかな、
H1631  01:27:09.04–01:27:11.44  19000万1億かいかないくらいじゃないかな、
C1567  01:27:11.16–01:27:11.96  多分時給は。
H1632  01:27:11.44–01:27:12.16  多分時給は。
H1633  01:27:12.24–01:27:13.68  えー、じゃだいぶ来てんね。
C1568  01:27:13.78–01:27:16.26  だいぶね、来てると思うよ、さすがに。
H1634  01:27:14.00–01:27:16.88  だいぶね、来てると思うよ、さすがに。
C1569  01:27:17.86–01:27:18.18  はい。
H1635  01:27:18.00–01:27:18.64  はい!
C1570  01:27:19.14–01:27:19.54  もしもし。
H1636  01:27:19.28–01:27:20.16  もしもし。
C1571  01:27:20.02–01:27:20.26  はい。
H1637  01:27:20.24–01:27:20.88  はい。
C1572  01:27:21.06–01:27:22.34  あ、電話くれました?
H1638  01:27:21.20–01:27:22.72  あ、電話くれました?
C1573  01:27:23.86–01:27:24.74  あ、電話しました!
H1639  01:27:24.08–01:27:26.16  あ、電話しました電話しました。
C1574  01:27:25.38–01:27:25.86  電話しました!
C1575  01:27:25.86–01:27:27.38  えっと、あ、そうです。
H1640  01:27:26.24–01:27:28.00  えっと、あ、そうなんですか?
C1576  01:27:27.94–01:27:29.06  あ、そうです、そうです、そうです。
H1641  01:27:28.08–01:27:29.20  あ、そうです。
C1577  01:27:29.06–01:27:29.94  OK、OK、OK、OK。
H1642  01:27:29.28–01:27:32.00  ok ok okokまたはい、またお願いします。
C1578  01:27:30.02–01:27:30.42  また。
C1579  01:27:30.66–01:27:31.78  はい、またお願いします。
C1580  01:27:31.78–01:27:32.50  お願いします。
H1643  01:27:32.08–01:27:32.64  お願いします。
C1581  01:27:32.50–01:27:33.38  ありがとうございます。
H1644  01:27:32.72–01:27:33.28  ありがとうございます。
H1645  01:27:33.36–01:27:34.80  はい、失礼します。
C1582  01:27:33.62–01:27:34.50  失礼します。
C1583  01:27:34.82–01:27:35.30  失礼します。
H1646  01:27:34.96–01:27:35.36  失礼します
C1584  01:27:35.86–01:27:36.10  まあ
C1585  01:27:38.90–01:27:39.86  まあまあまあまあまあ。
H1647  01:27:39.04–01:27:40.08  まあまあまあまあまあまあ
C1586  01:27:40.98–01:27:42.18  ちょっと早かったか、切るの。
H1648  01:27:41.04–01:27:42.80  ちょっと早かったか、切るの。
C1587  01:27:42.66–01:27:46.18  えっとね、いや、ちょっとジャーニー動かすね。
H1649  01:27:42.88–01:27:43.76  えっとね、
H1650  01:27:44.48–01:27:46.24  先輩、ちょっとジャーニー動かすね。
C1588  01:27:46.18–01:27:46.74  はいはいはい。
H1651  01:27:46.32–01:27:46.96  はいはいはい。
C1589  01:27:47.06–01:27:49.45  ジャーニー入れるとき、多分2台同時だと、
H1652  01:27:47.28–01:27:51.44  ジャーニー入れる時、多分2台同時だと多分動けないと思うんで、
C1590  01:27:49.45–01:27:52.58  多分動けないと思うんで、俺は先輩から先に、
H1653  01:27:51.44–01:27:54.40  裏先輩から先にオケ順で入れましょう。
C1591  01:27:52.66–01:27:53.54  はい、オッケー、
C1592  01:27:54.58–01:27:55.06  はい。
H1654  01:27:54.84–01:27:55.24  はい。
C1593  01:27:55.14–01:27:58.10  そう、だし、俺、意外とあのV12エンジン、
H1655  01:27:55.40–01:27:58.36  そうだし、俺、意外と、あの、v12エンジン、
C1594  01:27:58.17–01:27:59.94  あの3台積んでるから、は?
H1656  01:27:58.36–01:27:59.88  あの、3台積んでるから。
H1657  01:27:59.96–01:28:01.64  はねあ、動いた。
```

#### T01:28

```text
C1595  01:28:00.58–01:28:01.06  あ、動いた。
C1596  01:28:02.26–01:28:05.54  すいません、ちょっとこのバイクどけてもろてもええですか?
H1658  01:28:02.44–01:28:05.96  すいません、ちょっとこのバイクどけてもろてもいいですか?
H1659  01:28:12.04–01:28:13.64  意外と見えないとこで。
C1597  01:28:16.34–01:28:16.74  ああ。
C1598  01:28:19.68–01:28:27.60  ああやばい横がこすれて太すぎああマジかよお前消せよあっそうでもこれは
H1660  01:28:19.88–01:28:23.56  ああ、やばい横がこすれて太すぎ。
H1661  01:28:24.86–01:28:26.22  マジかよ、お前消せよ。
C1599  01:28:36.96–01:28:38.48  やばいやばい一番やばいやば
H1662  01:28:37.10–01:28:38.30  やばい、やばい、一番やばい。
H1663  01:28:41.18–01:28:43.26  やばい、バルサンシャ来ちゃおうかな、これ。
C1600  01:28:41.20–01:28:42.56  いパルサンシャ来ちゃおうかなこれ
C1601  01:28:44.40–01:28:48.56  アストの鍵みんなあれ受け取り行くよ了解?
H1664  01:28:44.54–01:28:47.90  アストの鍵、みんな、あれ、受け取り行くよ。
H1665  01:28:48.38–01:28:48.78  了解。
H1666  01:28:48.86–01:28:51.90  あ、よい、行くよ、行くよ、行くよ、
C1602  01:28:49.08–01:28:49.48  はい。
C1603  01:28:50.04–01:28:53.48  はい、行くよ、行くよ、行くよ、行くよ、行くよ、
H1667  01:28:52.94–01:28:54.70  あ、てか723272。
C1604  01:28:53.48–01:28:55.64  行くよ、行くよ、
H1668  01:28:55.12–01:28:55.36  3人
H1669  01:28:56.32–01:28:56.40  3
C1605  01:28:56.68–01:28:59.40  行くよ、行くよ、行くよ、行くよ、行くよ、
H1670  01:28:57.04–01:28:59.20  鍵開けといてもらうことって可能
C1606  01:28:59.72–01:28:59.96  行
H1671  01:28:59.84–01:29:00.80  をか?
```

#### T01:29

```text
H1672  01:29:01.76–01:29:04.00  あのヘリの受け渡しある。
C1607  01:29:02.60–01:29:05.16  くよ、行くよ、行くよ、
H1673  01:29:04.16–01:29:05.04  傭兵の人
C1608  01:29:06.44–01:29:08.92  行くよ、行くよ、行くよ、行くよ、行くよ、
H1674  01:29:06.48–01:29:09.28  トラック見といてほしいな、消えるな、これ全員いなくなるとね。
C1609  01:29:09.24–01:29:09.96  行くよ。
H1675  01:29:09.36–01:29:10.64  私見とくよ。
C1610  01:29:11.11–01:29:11.99  鍵もらってるから。
H1676  01:29:11.28–01:29:12.24  鍵もらってるから。
C1611  01:29:12.31–01:29:13.90  あ、オッケーオッケーオッケー。
H1677  01:29:12.32–01:29:13.28  あ、オッケー、オッケー
C1612  01:29:13.91–01:29:14.87  金井君、バンチどこ?
H1678  01:29:13.92–01:29:15.28  金井君、バンチどこ?
C1613  01:29:15.59–01:29:18.23  7232、723、723、よくありがとう。
H1679  01:29:15.76–01:29:18.16  232723232ありがとう
H1680  01:29:19.28–01:29:22.72  行けるかな、ごめん、ちょっと遅くなってもいい影もらいに行くの。
C1614  01:29:19.30–01:29:19.70  いけるかな?
C1615  01:29:19.70–01:29:21.22  ごめんちょっと遅くなってもいい?
C1616  01:29:21.22–01:29:22.18  鍵もらいに行くの?
C1617  01:29:22.18–01:29:23.22  鍵
C1618  01:29:26.34–01:29:27.94  開けといてもらうか?
H1681  01:29:26.60–01:29:28.36  鍵開けといてももらうか。
C1619  01:29:28.26–01:29:31.70  開けといてもらえると嬉しいかもちょっとうちヘリの受け渡しがある。
H1682  01:29:28.44–01:29:29.96  開けといてもらえると嬉しいかも。
H1683  01:29:30.04–01:29:31.88  ちょっとうちヘリの受け渡しがある。
C1620  01:29:31.86–01:29:32.74  開けといてはあるかな?
H1684  01:29:32.04–01:29:33.96  開けといてはあるかなあ ok ok
C1621  01:29:32.90–01:29:37.86  あーOKOKOK72327232ちょっと待っててもいい?
H1685  01:29:35.16–01:29:37.88  723人、723人ちょっと待ってね。
C1622  01:29:37.86–01:29:42.90  一応開けとけるけどこれあのー鍵もらわないと家マーク出ないからそれだけ気をつけて。
H1686  01:29:37.96–01:29:39.72  一応開けとけるけど、これ、あの
H1687  01:29:40.68–01:29:43.48  鍵もらわないと家マーク出ないから、それだけ気をつけて。
C1623  01:29:44.10–01:29:45.78  あーはいはいはいなるほどね。
H1688  01:29:44.28–01:29:46.44  ああ、はいはいはいなるほどね。
C1624  01:29:46.66–01:29:47.06  あーわかった。
H1689  01:29:46.76–01:29:47.80  あ、分かった。
H1690  01:29:49.24–01:29:50.44  ま、金持ちじゃないからね。
C1625  01:29:49.38–01:29:53.22  金持ちじゃないからもう今傭兵の人と現地にいますか家分かんなくなったら死ぬわもう
H1691  01:29:50.52–01:29:52.04  今傭兵の人と現地にいますか?
H1692  01:29:52.12–01:29:54.04  いえ、わかんなかったシンバそのまま
C1626  01:29:53.46–01:29:58.98  そのままあっすいませんあのね出張メカニック呼んじゃったからあのゆらぎゆらちゃん来る
H1693  01:29:54.68–01:29:55.24  すいませんね。
H1694  01:29:55.78–01:29:59.46  超メカニック呼んじゃったから、あの、ゆらぎゆらちゃん来るんで、
C1627  01:29:58.98–01:30:02.02  んでちょっと待っててって言ってもらってもいいですか
H1695  01:29:59.46–01:30:02.42  ちょっと待っててって言ってもらってもいいですか?
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 01:30–01:40

[01:30](#t0130) · [01:31](#t0131) · [01:32](#t0132) · [01:33](#t0133) · [01:34](#t0134) · [01:35](#t0135) · [01:36](#t0136) · [01:37](#t0137) · [01:38](#t0138) · [01:39](#t0139)

#### T01:30

```text
C1628  01:30:03.78–01:30:04.34  すいません
H1696  01:30:03.94–01:30:04.82  すいません。
C1629  01:30:07.22–01:30:07.54  あっ
H1697  01:30:07.38–01:30:08.02  あ、
C1630  01:30:08.66–01:30:09.70  お願いします
H1698  01:30:08.90–01:30:09.54  お願いします
H1699  01:30:11.30–01:30:11.78  イブキ
H1700  01:30:14.58–01:30:16.42  もう1人ってヘリ誰ですか?
C1631  01:30:16.50–01:30:22.10  あっ1台ですヘリ待ってこれ渡したかなそうなんだなるほど渡したよなこれ渡せましたかね
H1701  01:30:16.58–01:30:18.90  あ、1台です、ヘリ待って、これ渡したから。
H1702  01:30:18.98–01:30:20.66  そうなんだどういうこと?
H1703  01:30:20.74–01:30:22.66  私よな、これ渡せましたかね?
C1632  01:30:22.74–01:30:23.54  かけれます鍵
H1704  01:30:22.90–01:30:23.78  かけれます鍵。
C1633  01:30:26.26–01:30:26.98  あ、かけれてる。
H1705  01:30:26.33–01:30:27.45  あ、かけれてる。
C1634  01:30:27.46–01:30:29.46  えっと一応これ98%になってて、
H1706  01:30:27.53–01:30:30.41  えっと、一応これ98%になってて、エンジンが、
C1635  01:30:29.54–01:30:33.86  エンジンがえっと出張メカニックの方が柳ゆらさんって方があの
H1707  01:30:30.49–01:30:33.69  えっと、出張メカニックの方が、ゆるぎゆらさんって方が、
H1708  01:30:33.69–01:30:33.85  あの
C1636  01:30:34.66–01:30:37.14  メイズバンク前に来てくれてるみたいなんで、
H1709  01:30:34.81–01:30:37.45  メイズバンク前に来てくれてるみたいなんで、
C1637  01:30:37.78–01:30:40.34  それにちょっと修理してもらった方がいいかもしれないです。
H1710  01:30:37.93–01:30:40.49  それにちょっと修理してもらった方がいいかもしれないです。
C1638  01:30:40.34–01:30:44.66  ちょっと間に合わなくて、えっと何か言おうとしたの忘れちゃったあ。
H1711  01:30:40.57–01:30:44.73  ちょっと間に合わなくて、えっと、なんか言おうとしたの忘れちゃった。
H1712  01:30:44.81–01:30:46.09  あ、無線が、
C1639  01:30:44.82–01:30:45.62  無線が。
H1713  01:30:48.09–01:30:51.13  あ、待って、武器持ってないですよね、そういえば。
C1640  01:30:48.10–01:30:49.94  あ、待って武器持ってないですよね。
C1641  01:30:49.94–01:30:50.58  そういえば。
C1642  01:30:51.86–01:30:54.10  ちょっと待って武器も持ってこなきゃえっとですね。
H1714  01:30:51.93–01:30:53.77  ちょっと待って、武器も持ってこなきゃ。
H1715  01:30:53.85–01:30:55.21  えっと、ですね、武器は持って
C1643  01:30:54.66–01:30:56.02  武器は持ってきます。
H1716  01:30:55.66–01:30:56.38  できます。
C1644  01:30:56.10–01:30:57.22  一番、一番下。
H1717  01:30:57.34–01:30:57.66  えっと、
C1645  01:30:57.70–01:30:58.34  最低限。
C1646  01:30:58.34–01:30:58.82  一番下。
C1647  01:30:59.22–01:31:00.26  何言おうとしたんだっけ?
H1718  01:30:59.34–01:31:01.58  何言おうとしたっけ、あ、無線だ、先に無線。
```

#### T01:31

```text
C1648  01:31:00.26–01:31:00.65  あ、無線だ。
C1649  01:31:00.65–01:31:01.46  先に無線。
C1650  01:31:01.46–01:31:03.14  えっと、無線が、えっと、
H1719  01:31:01.66–01:31:03.90  えっと、無線が、えっと、
C1651  01:31:04.50–01:31:06.18  スノーラビットって名前で、
H1720  01:31:04.70–01:31:06.62  スノーラビットって名前で、
C1652  01:31:07.38–01:31:08.98  えっと、パスワードが12.
H1721  01:31:07.42–01:31:09.34  えっと、パスワードが12.
C1653  01:31:08.98–01:31:09.94  27かな?
H1722  01:31:09.42–01:31:10.38  27かな。
C1654  01:31:09.94–01:31:10.42  こっち
C1655  01:31:11.86–01:31:12.58  こっちこっち。
C1656  01:31:13.22–01:31:16.34  72、72、32の7の左側みたいな。
H1723  01:31:13.50–01:31:14.70  727です。
C1657  01:31:16.34–01:31:17.94  この階段の先。
H1724  01:31:17.42–01:31:18.46  階段の先。
C1658  01:31:21.14–01:31:22.27  見つからないかも。
H1725  01:31:21.34–01:31:22.46  見つからないかも
C1659  01:31:22.58–01:31:23.22  チャンネル。
C1660  01:31:23.78–01:31:25.46  無線番号を一応聞いてもいいですか?
H1726  01:31:23.98–01:31:25.74  無線番号を一応聞いてもいいですか?
C1661  01:31:25.94–01:31:26.74  無線番号?
H1727  01:31:26.14–01:31:26.94  無線番号?
C1662  01:31:27.46–01:31:29.06  お話はちゃんと聞こうね。
H1728  01:31:27.82–01:31:29.58  お話はちゃんと聞こうね。
H1729  01:31:29.74–01:31:31.34  かえさんとの約束だよ。
C1663  01:31:29.94–01:31:36.90  さんとのお約束だよあったあったありましたはいはいはいすいませんえっと12.
H1730  01:31:36.22–01:31:37.34  えっと12.
C1664  01:31:36.98–01:31:40.50  27かなその下に書いてあるあの周波数みたいなのと同じです
H1731  01:31:37.42–01:31:40.94  27かなその下に書いてある、あの、周波数みたいなのと同じです。
C1665  01:31:41.70–01:31:42.02  はいじゃ
H1732  01:31:41.90–01:31:45.26  はい、ちょっと武器だけ持ってきます。
C1666  01:31:43.38–01:31:48.50  あちょっと武器だけ持ってきます了解ですじゃあ前行く前前行きます
H1733  01:31:45.58–01:31:48.78  両替した前行く前前行きます。
C1667  01:31:49.06–01:31:56.98  はいはいありがとうございます傭兵パールお願いしますお願いしますお
H1734  01:31:49.26–01:31:51.26  はい、はい、ありがとうございます。
H1735  01:31:53.98–01:31:55.50  傭兵パールお願いします。
H1736  01:31:56.68–01:31:57.32  お願いします。
C1668  01:31:58.10–01:31:58.34  願いします
C1669  01:31:59.78–01:32:01.14  今日も元気に頑張ってるな
H1737  01:31:59.88–01:32:01.80  今日も元気に頑張ってるな。
```

#### T01:32

```text
C1670  01:32:02.56–01:32:09.36  あ、誰かギャングの人、もしあのパルさんにヘリの修理をお願いしちゃったから、
H1738  01:32:02.76–01:32:05.64  あ、誰かギャングの人、もし、あの
H1739  01:32:06.28–01:32:07.16  パルさんに
H1740  01:32:07.96–01:32:11.08  ヘリの修理をお願いしちゃったからメイズ前のあの
C1671  01:32:09.36–01:32:14.48  メイズ前のあのゆらぎゆらさんから請求書もらっといてください。
H1741  01:32:11.56–01:32:14.76  ゆるぎユラさんから請求書もらっといてください。
C1672  01:32:15.92–01:32:16.72  ヘリの修理代。
H1742  01:32:16.04–01:32:17.00  ヘリの修理代。
C1673  01:32:17.36–01:32:18.72  僕ちょうどからもらっとくわ。
H1743  01:32:17.48–01:32:19.16  僕ちょうどつくからもらっとくわ。
C1674  01:32:19.12–01:32:19.84  はい、お願いします。
H1744  01:32:19.24–01:32:19.88  はい、お願いします。
C1675  01:32:19.84–01:32:23.20  私も今直してほしいから、ちょっとゆらちに待ってって言ってください。
H1745  01:32:19.96–01:32:23.56  私も今直してほしいから、ちょっとゆらちに待ってて言ってください。
C1676  01:32:44.54–01:32:45.10  えっと
H1746  01:32:44.67–01:32:48.35  えっと、
C1677  01:32:47.82–01:32:48.46  忙しい
C1678  01:32:50.86–01:32:51.66  忙しいですね。
H1747  01:32:51.07–01:32:52.19  忙しいですね。
C1679  01:32:52.14–01:32:54.06  うん、アサルトライフルと
H1748  01:32:52.35–01:32:54.11  うん、アサルトライフルと
C1680  01:32:55.10–01:32:58.62  たまに8発ぐらい渡しとくかたまに8発と
H1749  01:32:55.47–01:32:58.75  たまに8発ぐらい渡しとくか、たまに8発と
C1681  01:32:59.74–01:32:59.82  え
```

#### T01:33

```text
H1750  01:33:00.03–01:33:00.19  え
C1682  01:33:02.06–01:33:07.74  クリアホワイトなんて使うかクリアホワイト渡しとくかヘリですよねヘリヘリえっ?
H1751  01:33:02.27–01:33:04.99  クリアホワイトなんて使うか、クリアホワイト渡しとくか
H1752  01:33:05.87–01:33:06.19  ヘリ
H1753  01:33:06.91–01:33:07.95  ヘリえアサ
H1754  01:33:08.83–01:33:10.35  いました、アサルトライフル。
C1683  01:33:08.88–01:33:12.00  いましたアサルトライフルあっアサルトライフル出た
H1755  01:33:10.43–01:33:12.19  あ、アサルトライフル出た
C1684  01:33:13.04–01:33:18.40  あれヘリだったらSMGでいいんじゃないですかSMGの方がいいかな何かワンチャン
H1756  01:33:13.15–01:33:13.47  あれ
H1757  01:33:14.11–01:33:16.35  ヘリだったらsmgでいいんじゃないですか?
H1758  01:33:16.43–01:33:22.35  smgの方がいいかななんかワンチャン煙吹いたりしたら降りるよなっていうなんか屋上に。
C1685  01:33:18.64–01:33:24.40  煙吹いたりしたら降りるよなっていう屋上に車とかを正面に詰めようか
C1686  01:33:25.76–01:33:27.28  正面のドアの前じゃない?
H1759  01:33:26.13–01:33:27.73  正面のドアの前じゃない
C1687  01:33:27.28–01:33:27.60  い
C1688  01:33:30.80–01:33:37.76  や1とりあえずアサルトライフル渡しとくわはいレッドリバイブ3畳渡してラッパーと12畳
H1760  01:33:31.65–01:33:33.33  とりあえずアサルトライフル渡しとくわ。
H1761  01:33:34.85–01:33:37.89  リバイブ3条渡して、ラファイト12落として
C1689  01:33:38.48–01:33:39.60  渡して
C1690  01:33:40.68–01:33:44.84  屋上入っての人はもうそこからヘリアホワイトいるか分かんないけど渡しとくか
H1762  01:33:41.33–01:33:45.41  の人はもうそっからクリアホワイトいるかわかんないけど渡しとくか。
C1691  01:33:46.44–01:33:52.28  了解です7126さ守るときにさ7171棟から車線だけ通るのよ
H1763  01:33:48.13–01:33:52.61  7126さ守る時にさ、7171から車線だけ通るのよ。
C1692  01:33:55.56–01:33:56.20  これでいいな
H1764  01:33:55.83–01:33:56.47  これでいいな。
```

#### T01:34

```text
C1693  01:34:00.36–01:34:01.08  カルさん今いる?
H1765  01:34:00.87–01:34:01.67  今いる?
C1694  01:34:02.04–01:34:02.52  まだいない?
H1766  01:34:02.15–01:34:03.59  まだいない、屋上。
C1695  01:34:02.60–01:34:03.00  屋上
C1696  01:34:05.24–01:34:05.80  これか?
H1767  01:34:05.35–01:34:06.31  これか?
C1697  01:34:06.36–01:34:06.52  うん
C1698  01:34:07.72–01:34:13.00  俺はまだいないですね今休養終わって今現地向かうとこですOKOKついて上がったらいいわ
H1768  01:34:07.91–01:34:09.99  これはまだいないですね、今給油終わって、
H1769  01:34:09.99–01:34:11.27  今現地向かうとこ
H1770  01:34:11.99–01:34:17.91  け、ついて上がったらいいわ、これ私、バイクの方がいい、
C1699  01:34:15.62–01:34:18.50  かなえさんこれ私バイクの方がいい、車の方がいい?
H1771  01:34:17.91–01:34:19.19  車の方がいい?
C1700  01:34:18.50–01:34:18.66  じゃ
C1701  01:34:20.82–01:34:26.42  ああとはメイズバンクがどこにあるか分かんないぐらいえっあの好きな方で
H1772  01:34:21.03–01:34:23.27  だったら、メイズバンクがどこにあるかわかんないぐらい。
H1773  01:34:23.99–01:34:24.79  えっと、
H1774  01:34:25.67–01:34:26.63  好きな方で。
C1702  01:34:27.86–01:34:29.06  しまえる場所ある?
H1775  01:34:28.22–01:34:29.82  しまえる場所あるこっち行ってる
C1703  01:34:30.42–01:34:31.14  画像見た?
H1776  01:34:30.54–01:34:31.58  画像見た?
C1704  01:34:32.18–01:34:34.98  見た画像のパラゴンの位置にしまえるよ
H1777  01:34:33.50–01:34:35.34  画像のパラゴンの位置にしまえるよ
C1705  01:34:40.18–01:34:41.46  パルさんパルさんパルさん
H1778  01:34:40.30–01:34:41.58  パルさんパルサンパルさん
C1706  01:34:42.66–01:34:43.38  あっメイズ
C1707  01:34:44.42–01:34:44.98  パルじゃないの?
H1779  01:34:44.78–01:34:44.86  じゃない
C1708  01:34:46.42–01:34:46.82  いきます。
C1709  01:34:47.46–01:34:49.14  なんか、着せるみたいな感じで。
H1780  01:34:47.58–01:34:49.82  なんか着せるみたいに決まっててもいいかな
C1710  01:34:49.22–01:34:50.82  いや、パルじゃない人。
C1711  01:34:50.82–01:34:53.06  ちょっと待って、メイちゃんに渡しちゃったかも。
H1781  01:34:51.98–01:34:53.66  メイちゃんに渡しちゃったかも。
C1712  01:34:54.10–01:34:55.46  パルさんもの渡します。
C1713  01:34:55.94–01:34:56.34  はい。
C1714  01:34:56.42–01:34:57.45  あ、ちょっと名前出しとく。
C1715  01:34:57.62–01:34:58.02  着せる?
C1716  01:34:58.26–01:34:58.66  あ、来た。
H1782  01:34:58.34–01:34:59.22  あ、来た。
C1717  01:34:59.06–01:35:02.26  えっと、パルさん、あそこのパルさんに渡してもらっていいですか?
H1783  01:34:59.30–01:35:02.82  えっと、あそこのパルサに渡してもらっていいですか?
```

#### T01:35

```text
C1718  01:35:02.26–01:35:03.46  あ、オッケーオッケー。
H1784  01:35:02.90–01:35:06.18  あ、ok ok 待って、今1個多分エリーに書いてますまず武器
C1719  01:35:03.46–01:35:05.14  あ、待って、今1個多分エリーに返して。
C1720  01:35:05.14–01:35:07.46  まず武器、弾、
H1785  01:35:07.14–01:35:07.38  弾
C1721  01:35:08.58–01:35:11.62  レッドリバイブ、ブラックアウト、
H1786  01:35:08.90–01:35:11.14  ベッドリバイブブラックアウト
C1722  01:35:13.46–01:35:16.02  ファストグリーン、クリアホワイト、
H1787  01:35:13.70–01:35:17.22  キャストリーンクリアホワイトエミタイさんって車何で行ってます?
H1788  01:35:17.30–01:35:18.34  今あとアーマー
C1723  01:35:17.54–01:35:18.33  あとアーマー。
C1724  01:35:20.34–01:35:21.54  全部用途分かります?
H1789  01:35:20.42–01:35:22.18  全部用途わかります?
C1725  01:35:28.50–01:35:29.54  車取れるかな?
H1790  01:35:28.74–01:35:31.62  車取れるかな。
C1726  01:35:30.42–01:35:31.14  あれいなくなった。
C1727  01:35:31.54–01:35:33.70  教会前で出るか。
H1791  01:35:31.70–01:35:33.54  教会前で出るか。
C1728  01:35:33.70–01:35:35.46  金井君、僕の配置、言ってことないですか?
H1792  01:35:34.26–01:35:35.62  僕の配置ってことないですか?
C1729  01:35:35.46–01:35:36.90  一応、これ、暗いってたと思うけど。
H1793  01:35:35.70–01:35:37.14  一応これ砕いてたと思うけど。
C1730  01:35:37.14–01:35:37.54  えっと、
H1794  01:35:37.30–01:35:38.74  えっと、7216
C1731  01:35:38.82–01:35:41.06  あっ、ないっぽくて、
H1795  01:35:39.54–01:35:41.30  あないっぽくて、
C1732  01:35:42.26–01:35:42.90  えっと、ブラ
H1796  01:35:42.34–01:35:43.14  えっと、ブラック
C1733  01:35:43.94–01:35:50.18  ックホワイトをまず飲んでもらって、で、ブラックアウト削り切れて。
H1797  01:35:44.18–01:35:45.14  ホワイトを
H1798  01:35:46.10–01:35:47.46  まず飲んでもらって
H1799  01:35:48.66–01:35:52.10  で、ブラックアウト削り切れ切られちゃったら余裕なかったら
C1734  01:35:50.36–01:35:53.96  切られちゃったら余裕なかったらその替えでアーマー着てもらうみたいな。
H1800  01:35:52.26–01:35:54.42  その替えでアーマー来てもらうみたいな。
C1735  01:35:55.64–01:35:59.56  であとはファストグリーンが出血20分出血なし
H1801  01:35:55.83–01:35:59.67  で、あとはホストグリーンが出血20分出血なし
```

#### T01:36

```text
C1736  01:36:01.16–01:36:04.04  あとクリアホワイトがあれですえっと10秒サーマル
H1802  01:36:01.27–01:36:02.55  あとクリアホワイトがあれです
H1803  01:36:03.35–01:36:04.23  10秒サーマル
C1737  01:36:06.60–01:36:09.56  でレッドリバイブが即時回復かな?
H1804  01:36:06.63–01:36:09.75  でデッドリバイブが即時回復かな
C1738  01:36:11.16–01:36:11.56  です
H1805  01:36:11.27–01:36:11.43  です
C1739  01:36:12.60–01:36:14.12  はいお願いします
H1806  01:36:12.71–01:36:14.31  はい、お願いします。
C1740  01:36:19.40–01:36:19.56  あっ
C1741  01:36:21.64–01:36:25.00  プリッツリモセンラムネえっ黒と白ダメなの?
H1807  01:36:23.27–01:36:26.15  ラムネ黒と白ダメなの待って待って。
C1742  01:36:25.48–01:36:28.04  待って待って、黒と白ダメらしいっすわえっと
H1808  01:36:26.70–01:36:28.14  黒と白ダメらしいっすわ
C1743  01:36:29.56–01:36:31.08  待って黒と白う
H1809  01:36:29.58–01:36:30.62  待って黒と白
H1810  01:36:31.90–01:36:32.30  じゃないもん
C1744  01:36:33.40–01:36:36.52  ちじゃないよジャーニーになってるはずプ
H1811  01:36:33.50–01:36:34.54  うちじゃないよ。
H1812  01:36:34.86–01:36:35.74  ジャーニーになってるはず。
C1745  01:36:38.52–01:36:39.72  リッツちゃんリモセン
C1746  01:36:41.32–01:36:46.68  怖いなねえ黒とさ白ってさ薬食べ合わせダメなの?
H1813  01:36:42.54–01:36:47.26  ね黒黒とさ白ってさ薬食べ合わせダメなの?
C1747  01:36:47.32–01:36:53.02  リモセンラムネ黒飲んで効果切れてから白リモセンラーク
H1814  01:36:47.50–01:36:51.50  リモセンラバがあの黒飲んで効果切れてから白。
H1815  01:36:51.82–01:36:53.42  リモ線ラーク。
C1748  01:36:54.78–01:36:56.22  効果切れてからって何だ?
H1816  01:36:55.12–01:36:56.48  効果切れてからってなんだ
C1749  01:36:57.42–01:36:58.22  ガレージ中
H1817  01:36:57.76–01:36:58.64  ガレージ中
```

#### T01:37

```text
C1750  01:37:00.14–01:37:03.26  プリちゃんが70でも説明してるからあれだな了解です
H1818  01:37:01.28–01:37:03.76  でも説明してるからあれだな了解です
C1751  01:37:09.74–01:37:11.18  しばらく効果切れてからって何?
H1819  01:37:10.24–01:37:11.36  効果切れてからって何?
C1752  01:37:11.26–01:37:11.98  これセリーいる?
C1753  01:37:13.66–01:37:18.62  いますよセリーをガレージにしてラークを14にするわ了
C1754  01:37:19.82–01:37:23.90  解画面真っ暗じゃなかったら大丈夫らしいですブラックアウトの
H1820  01:37:20.24–01:37:24.24  画面真っ暗じゃなかったら大丈夫らしいですブラックアウトの。
C1755  01:37:24.78–01:37:27.42  もうメカニック修理してほしい人いないよね。
H1821  01:37:25.07–01:37:27.63  もうメカニック修理して欲しい人いないよね。
C1756  01:37:27.42–01:37:27.74  はい。
H1822  01:37:27.71–01:37:28.51  はい、効果って
C1757  01:37:28.06–01:37:28.62  お願いします。
C1758  01:37:29.58–01:37:31.50  あの画面の暗転が終わったら。
H1823  01:37:29.71–01:37:34.19  あの画面の暗転が終わったら、暗転が終わったらだったら大丈夫だって。
C1759  01:37:31.58–01:37:33.66  暗転が終わったらだったら大丈夫だって。
C1760  01:37:34.22–01:37:35.74  あ、同時の実がダメってこと。
H1824  01:37:34.27–01:37:35.71  あ、同時の身がダメってこと?
C1761  01:37:35.74–01:37:36.70  同時の実がダメ。
H1825  01:37:35.79–01:37:37.23  うん、同時の実がダメ。
C1762  01:37:39.42–01:37:42.86  この正面の車詰め方なんかわかる人いたりしますか。
H1826  01:37:39.79–01:37:43.23  正面の車詰め方なんか分かる人いたりしますか?
C1763  01:37:43.26–01:37:44.54  適当に置くだけでいいのか。
H1827  01:37:43.39–01:37:44.91  適当に置くだけでいいのか。
C1764  01:37:44.78–01:37:45.50  マジでわかんない。
H1828  01:37:44.99–01:37:48.03  マジでわかんない、正面の車詰めといてって言われた今。
C1765  01:37:45.50–01:37:47.50  正面の車詰めといてって言われた今。
C1766  01:37:48.22–01:37:50.38  うん、屋上組の車は詰める。
H1829  01:37:48.35–01:37:50.59  うん、屋上組の車は詰めるって。
C1767  01:37:51.10–01:37:52.54  ああ、わかんない。
H1830  01:37:51.39–01:37:55.55  ああ、わかんないかえさんかなえさん呼んだ方がいいかも。
C1768  01:37:52.54–01:37:52.94  かなえさん。
C1769  01:37:53.42–01:37:55.02  かなえさん呼んだ方がいいかも。
C1770  01:37:55.42–01:37:56.78  ちょっと待って、今なんか喋って。
C1771  01:37:56.94–01:37:57.34  うん。
H1831  01:37:57.33–01:37:57.73  うん
C1772  01:37:58.30–01:37:59.10  じゃあまあこの辺に
H1832  01:37:58.85–01:37:59.49  この辺に
```

#### T01:38

```text
C1773  01:38:03.18–01:38:03.42  で
C1774  01:38:05.66–01:38:07.34  こっちのパラゴン持ってって
H1833  01:38:05.97–01:38:07.73  そのパラゴン持ってって。
C1775  01:38:09.82–01:38:16.86  7171とクロスめっちゃ離れた位置に西東のさ7171側の角があるじゃんあるそうですね。
H1834  01:38:13.65–01:38:16.53  2層のさ、7171側の角があるじゃん。
C1776  01:38:17.50–01:38:20.70  そこに下ろそうとした時に西東の塔の
H1835  01:38:17.65–01:38:21.89  そこに下ろそうとした時に、西塔の方の、あの、
C1777  01:38:21.66–01:38:26.70  三角形の左と左下と右奥右側にいると
H1836  01:38:21.89–01:38:24.93  三角形の左と左下と右を
H1837  01:38:25.66–01:38:27.02  右側にいると
C1778  01:38:27.74–01:38:29.25  クロス組めるの分か
H1838  01:38:27.90–01:38:28.78  クロスクメの分かる
C1779  01:38:30.30–01:38:34.84  るあまあ多分何となく分かるそうまあ言った形で分かるんだけど
H1839  01:38:30.46–01:38:35.10  のにあーま多分なんとなくわかるそう言って確認したら分かるんだけど
C1780  01:38:35.40–01:38:40.44  でそれ以外の時は自分らは遮蔽があるから内々の視線を切れるんだよねこれさパラゴンさ
H1840  01:38:35.42–01:38:38.14  ねそれ以外の時は自分らは射程があるからない
H1841  01:38:38.86–01:38:39.34  切れるんだよね。
H1842  01:38:39.42–01:38:43.26  これさ、パラゴンさ配置し得てさ、これ入って左側だよね。
C1781  01:38:40.68–01:38:43.80  配置取得位置ってさこれ入って左側だよね入って左
H1843  01:38:43.34–01:38:43.98  入って左
C1782  01:38:45.56–01:38:49.96  で僕は配置は入って右側だよね入って右側青木を切って貼り付いてるよね
H1844  01:38:45.98–01:38:47.66  は配置は入って右側だよね。
H1845  01:38:47.74–01:38:48.46  入って右側
H1846  01:38:50.38–01:38:52.62  でも一応金井さんにも確認した方がいいかも。
C1783  01:38:50.52–01:38:52.36  一応亀井さんにも確認した方がいいかも
C1784  01:38:52.92–01:38:58.12  打つタイミングはマジ打てそうだなって時と脱出のタイミングはこっちを打てる
H1847  01:38:53.66–01:38:55.74  打つタイミングはマジ打てそうだなって時と
H1848  01:38:56.29–01:38:57.17  そのタイミングはこっちを
C1785  01:38:58.44–01:39:02.78  ここら辺の鉄道があると犯罪中心に入るからそれまでは、
```

#### T01:39

```text
H1849  01:39:00.21–01:39:00.93  犯罪中に
C1786  01:39:02.78–01:39:03.66  それで終わりだろう。
H1850  01:39:03.33–01:39:03.73  終わりだよ
C1787  01:39:04.94–01:39:05.58  そうそうそう。
C1788  01:39:06.86–01:39:10.86  現地組のチームで行ったら、下、超イージーだったら、
H1851  01:39:08.53–01:39:12.61  ヘイ打ったりした超イージだったら下打ち込んでみたりとかok
C1789  01:39:10.86–01:39:12.06  下打ち込んでみたりとか。
C1790  01:39:13.10–01:39:15.90  下の走ってる車とかは、そうそうそう。
H1852  01:39:13.25–01:39:14.69  下の走ってる車とかは
C1791  01:39:15.90–01:39:17.42  じゃあ、2班は大丈夫です。
H1853  01:39:17.01–01:39:17.49  大丈夫です
C1792  01:39:17.42–01:39:18.22  OKです、OKです。
C1793  01:39:18.22–01:39:18.70  了解です。
C1794  01:39:19.66–01:39:21.02  水と屋上着きました。
C1795  01:39:22.06–01:39:22.62  はいはいはい。
C1796  01:39:22.94–01:39:26.94  あの、正面入り口の車の詰め方、ちょっと分かんなくて、
H1854  01:39:24.71–01:39:27.19  の車の詰め方ちょっとわかんなくて、
C1797  01:39:26.94–01:39:28.14  知ってる人来てほしいです。
H1855  01:39:27.19–01:39:32.31  知ってる人来てほしいであそうそれを屋上と中で潰すこれやり返すしかない、
C1798  01:39:28.14–01:39:28.38  あ、そう。
C1799  01:39:28.54–01:39:30.78  だから、それを屋上と中で潰す。
C1800  01:39:31.10–01:39:31.98  これやり返すしかない。
C1801  01:39:32.14–01:39:32.62  単純に。
H1856  01:39:32.31–01:39:32.87  単純に
C1802  01:39:36.88–01:39:41.20  入って右の壁張り付きだとグレーのピンのところ外から聞こえないから
H1857  01:39:37.11–01:39:41.67  入って右の壁張り付きだと、グレのピンのところ外から聞こえないから、
C1803  01:39:41.68–01:39:44.80  ちょっと下がってやったり前近づいたりをこう
H1858  01:39:41.83–01:39:45.27  ちょっと下がってやったり、前近づいたりを。
C1804  01:39:45.44–01:39:51.68  謎でいうとジャーニーの青いジャーニーの左側とそこの角を金庫に入れないから
H1859  01:39:45.51–01:39:49.03  謎で言うと、ジャーニーの青いジャーニーの左側とそこの角
H1860  01:39:49.11–01:39:49.19  を
H1861  01:39:50.23–01:39:50.71  行き来する
H1862  01:39:51.51–01:39:51.67  から
C1805  01:39:51.84–01:39:56.32  ガレージそこ結構フィジカルポジでグレー来たら後ろにスライディングでよけて
H1863  01:39:52.55–01:39:54.47  そこ結構フィジカルポーズでグレー。
H1864  01:39:54.94–01:39:56.46  来たら後ろにスライディングで避けて
C1806  01:39:56.96–01:40:01.84  そうじゃないと山上の車は表面に行ってグレー投げたりするんです
H1865  01:39:58.22–01:40:01.58  車は正面に詰めようってなってた。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 01:40–01:50

[01:40](#t0140) · [01:41](#t0141) · [01:42](#t0142) · [01:43](#t0143) · [01:44](#t0144) · [01:45](#t0145) · [01:46](#t0146) · [01:47](#t0147) · [01:48](#t0148) · [01:49](#t0149)

#### T01:40

```text
C1807  01:40:03.60–01:40:03.68  よ
C1808  01:40:05.48–01:40:09.56  かなえさん、かなえさん、正面の車の詰め方を教えてほしいって、
H1866  01:40:05.66–01:40:09.74  金井さん、金井さん、正面の車の進め方を教えて欲しいって、
C1809  01:40:09.56–01:40:11.88  あの屋上組が車置いといてねって言ったやつ。
H1867  01:40:09.74–01:40:12.14  あの屋上組が車を置いといてねって言ったやつ。
C1810  01:40:12.12–01:40:12.20  あ、
H1868  01:40:12.54–01:40:15.58  適当でいいなんか正面の扉を塞いでる風にしとけばいい
C1811  01:40:13.32–01:40:15.48  正面の扉を塞いでる風にしとけばいい。
C1812  01:40:16.44–01:40:20.20  正面の扉塞いでる風だったら、とりあえず適当でいいっぽい。
H1869  01:40:16.62–01:40:20.62  正面の扉塞いでる風だったら、とりあえず適当でいいっぽい。
H1870  01:40:21.42–01:40:22.86  ok正面の車は。
C1813  01:40:21.80–01:40:22.68  正面の車は。
C1814  01:40:22.84–01:40:24.68  車、ごめん、これ交代させていい。
H1871  01:40:23.10–01:40:24.70  車ごめん、これ交代させていい?
C1815  01:40:25.48–01:40:27.40  屋上行く人いれば送ります。
H1872  01:40:25.90–01:40:27.58  屋上行く人いれば送ります。
H1873  01:40:27.66–01:40:28.14  ヘリで。
C1816  01:40:28.20–01:40:30.36  え、このさ、前に止めてるイグナスとかは、
H1874  01:40:28.22–01:40:30.70  え、このさ、前に止めてるイグナスとかは、
C1817  01:40:30.44–01:40:31.56  これ何用のやつ。
H1875  01:40:30.70–01:40:31.74  これ何用のやつ?
H1876  01:40:34.22–01:40:35.18  グナスになっただけで。
H1877  01:40:35.26–01:40:37.74  あ、え、じゃあうちらのパラゴンは入れなくていいってこと?
C1818  01:40:35.32–01:40:35.72  あ、え、じゃ。
C1819  01:40:35.98–01:40:37.58  うちらのパラゴンは入れなくていいってこと?
C1820  01:40:37.58–01:40:41.82  そうそうそうは入れなくていいあっじゃあ正面玄関詰めてくるわこれさあ
H1878  01:40:38.38–01:40:39.66  あ、そうそうそう、入れなくていい。
H1879  01:40:39.74–01:40:41.50  あ、じゃあ正面玄関詰めてくるわ。
H1880  01:40:41.66–01:40:47.74  これさ、花がまあ、ごめん。
C1821  01:40:42.86–01:40:44.70  うんラーカーあのあ
C1822  01:40:46.78–01:40:47.34  っごめん
C1823  01:40:53.18–01:40:56.78  これじゃあイグナス先っすね入るのそうだね
H1881  01:40:53.34–01:40:55.90  これじゃあイグナス先っすね、入るの。
H1882  01:40:56.06–01:40:57.02  そうだね。
```

#### T01:41

```text
C1824  01:41:01.58–01:41:05.02  これ別に二重に止めとけばええかうん
H1883  01:41:01.80–01:41:04.52  これ別に二重に止めとけばええか
C1825  01:41:07.26–01:41:09.18  適当にだー!
H1884  01:41:07.40–01:41:08.28  適当に。
H1885  01:41:08.36–01:41:09.00  だー
C1826  01:41:10.66–01:41:12.82  この角キモすぎ、お腹が。
H1886  01:41:10.84–01:41:13.40  この角キモすぎお腹が。
C1827  01:41:15.70–01:41:19.06  私のパラゴンのお腹がやばい、かなえさんの電気自動車を。
H1887  01:41:15.96–01:41:17.48  私のパラゴンのお腹がやばい。
H1888  01:41:17.56–01:41:19.40  金井さんの電気自動車を
C1828  01:41:21.14–01:41:21.94  踏みつけてる。
H1889  01:41:21.32–01:41:22.44  踏みつけてる。
C1829  01:41:28.82–01:41:29.06  あかん。
H1890  01:41:29.10–01:41:29.58  あかん
C1830  01:41:30.18–01:41:31.54  その子お腹がつっかえて。
H1891  01:41:30.38–01:41:32.06  その子お腹がつっかえて。
C1831  01:41:32.18–01:41:33.38  あっさん今手空いてる。
H1892  01:41:32.78–01:41:33.82  今手開いてる?
C1832  01:41:35.14–01:41:35.54  ナイス。
H1893  01:41:35.18–01:41:37.74  ナイスを屋上まで連れてってほしい。
C1833  01:41:35.94–01:41:37.30  屋上まで連れて行ってほしい。
C1834  01:41:37.62–01:41:40.66  俺も一緒の配置だから、俺としばる一緒に行くわ。
H1894  01:41:37.82–01:41:41.18  俺も一緒の配置だから、俺とセバル一緒に行くわ。
C1835  01:41:43.18–01:41:43.82  どこに戻れる?
H1895  01:41:45.10–01:41:49.02  いや、わかる、なんかこっちはえうちのパラゴン行けたんだけどな。
C1836  01:41:45.34–01:41:45.90  えっ
C1837  01:41:47.10–01:41:48.46  うちのパラゴンいけたんだけどな。
C1838  01:41:51.90–01:41:54.22  さっき上がれそうだったんだけどな、一回。
H1896  01:41:52.22–01:41:54.30  さっき上がれそうだったんだけどな、1回。
C1839  01:41:54.22–01:41:56.46  バックで上がったときは、ちなみに上がれそうだった。
H1897  01:41:54.38–01:41:57.18  え、バックで上がった時は、ちなみに上がれそうだった。
C1840  01:41:57.02–01:41:57.82  あ、バックで。
H1898  01:41:57.42–01:41:58.06  バックで。
```

#### T01:42

```text
C1841  01:42:01.10–01:42:02.46  あ、ナイスナイスナイスナイス。
H1899  01:42:01.11–01:42:02.95  おナイスナイスナイスナイス。
C1842  01:42:04.30–01:42:05.02  ありがとうありがとう。
H1900  01:42:04.39–01:42:05.51  ありがとう、ありがとう。
C1843  01:42:05.34–01:42:05.50  はい。
H1901  01:42:05.59–01:42:05.91  はい
C1844  01:42:14.26–01:42:20.58  これイグナス詰める人たちさあ遠いところガソスタは何台だ?
H1902  01:42:14.39–01:42:16.55  これイグナス詰める人たちさ。
H1903  01:42:16.95–01:42:18.07  結構ちょっと、あの、遠いところ
H1904  01:42:19.35–01:42:19.51  は
H1905  01:42:20.15–01:42:21.03  何台だ?
C1845  01:42:21.14–01:42:21.70  2台か?
H1906  01:42:21.35–01:42:22.23  2台か?
C1846  01:42:23.38–01:42:25.38  はいイグナスの人2台で
H1907  01:42:23.51–01:42:23.67  はい
C1847  01:42:26.82–01:42:31.06  セリさんも車詰めて3台にしてもいいやセリさんはバイクか車かどっちでもいい
H1908  01:42:27.03–01:42:27.51  セリさん
H1909  01:42:27.98–01:42:31.34  もう車3台にしてもいいやセリさんはバイクか車かどっちでもいい
C1848  01:42:33.06–01:42:33.70  セリさん?
H1910  01:42:33.26–01:42:36.70  セリさん街じゃないとこセリーのこと言ってる?
C1849  01:42:35.55–01:42:36.58  セリのこと言ってる?
C1850  01:42:36.66–01:42:37.38  セリさんそうそうそう
H1911  01:42:36.78–01:42:37.34  セリそうそう
C1851  01:42:38.90–01:42:42.66  で耳たれもし可能ならバイクにしてほしいけどもうないならバイクじゃなくてもいいや
H1912  01:42:39.02–01:42:41.50  で耳たねもし可能ならバイクにしてほしいけど、
H1913  01:42:41.50–01:42:43.58  もうないならバイクじゃなくてもいいやって感じ。
C1852  01:42:43.58–01:42:48.70  バイク乗れる人が中にいなくなっちゃったからラブチ外にしてバイク2台にしたいね
H1914  01:42:43.74–01:42:46.06  バイク乗れる人が中にいなくなっちゃったから、
H1915  01:42:46.06–01:42:46.94  ラブチ外にして
H1916  01:42:47.90–01:42:51.74  バイク2台にしたいテニス場とかにいるバイク2台を
C1853  01:42:50.30–01:42:55.50  えっとバイク2台をあっバイク2台を通路のところに置くみたいなやつだっけ?
H1917  01:42:52.46–01:42:55.66  あバイク2台をスローのところに置くみたいなやつだっけ
C1854  01:42:55.50–01:43:00.46  えっと金庫の中まで持ってくバイク2台それさバイク持ってく人知ってる?
H1918  01:42:56.38–01:42:57.26  金庫の中まで持ってくバイバイ。
H1919  01:42:57.61–01:43:00.65  まあ、なんかチャレンジしないそれさ、バイク持ってくる人知ってる
```

#### T01:43

```text
C1855  01:43:01.34–01:43:05.58  えっと知らないと思うから僕僕がいるから教えればするからミミちゃんにバイクで来てって
H1920  01:43:01.85–01:43:04.73  知らないと思うから、僕僕がいるから教えはするから、
H1921  01:43:04.73–01:43:06.81  ミミたにバイクで来てって言ってみみちゃん、
C1856  01:43:05.58–01:43:07.58  言ってミミちゃんバイクで来れる?
H1922  01:43:06.81–01:43:07.77  バイクで来れる?
H1923  01:43:07.85–01:43:10.25  メイズ党側の下だけ重かったかもしれん
H1924  01:43:12.49–01:43:12.81  はい
C1857  01:43:13.20–01:43:17.76  確かに行きましょうミミちゃんバイクで、あのガレージの方来れる?
H1925  01:43:14.73–01:43:18.01  みちゃん、バイクで、あの、ガレージの方来れる?
C1858  01:43:23.84–01:43:27.60  これさ、ガレージの中にイグナス止める人は誰だ?
H1926  01:43:24.01–01:43:28.17  これさあ、ガレージの中にイグナス止める人は誰だ?
H1927  01:43:29.49–01:43:30.45  影さんかな?
C1859  01:43:30.32–01:43:31.36  僕パラゴン持ってきてるよ
H1928  01:43:30.53–01:43:34.37  僕、パラゴン持ってきてるやろあれなんかイブナス2台にするみたいにしてたよね。
C1860  01:43:32.40–01:43:34.24  あれなんかイグナス2台にするみたいにしてるの?
C1861  01:43:34.24–01:43:35.68  入れるのはイグナス2台かな?
H1929  01:43:34.45–01:43:35.81  入れるのはリブナス2台かな。
C1862  01:43:35.68–01:43:42.48  でパラゴンは正面玄関ああオッケーあれ何トラック飛ばすよってないの?
H1930  01:43:35.89–01:43:38.77  で、パラゴンはパラゴンでぶっ飛ばすだけ正面玄関
H1931  01:43:41.33–01:43:45.41  トラック飛ばすやつがいいのこのパターン普通に入り口には入れるように、
C1863  01:43:42.56–01:43:47.04  このパラゴン普通に入り口には入れるように遮蔽にするって感じ?
H1932  01:43:45.41–01:43:47.33  あのなんか遮蔽にするって感じ
H1933  01:43:47.97–01:43:50.77  だと思う、この画像、え、この画像の通りにえ、
C1864  01:43:50.56–01:43:54.96  この画像のパラゴンはあの多分出るようだね
H1934  01:43:50.77–01:43:53.25  この画像の、あの、パラゴンは、あの
H1935  01:43:53.89–01:43:55.57  多分出る用だね。
H1936  01:43:56.05–01:43:59.25  え、でもさっき金えさんはあれやで、ここにパラゴン置いて。
C1865  01:43:56.08–01:44:01.76  でもさっきかなえさんはあれやでここにパラゴン置いてトラックぶっ飛ばすようでパラゴン
H1937  01:43:59.80–01:44:03.24  とら、トラックぶっ飛ばす用でパラゴンって言ってたで、
```

#### T01:44

```text
C1866  01:44:02.56–01:44:06.08  って言ってたで多分あああの最後逃走するときだよねじゃあパラゴン
H1938  01:44:03.24–01:44:03.56  多分。
H1939  01:44:03.64–01:44:05.48  あ、あの、最後逃走する時だよね。
H1940  01:44:05.56–01:44:09.16  じゃ、パラゴン1でもなんかイグナス2台入れるとも言ってたんだよな、
C1867  01:44:06.32–01:44:09.35  1でもなんかイグナス2台入れるとも言ってたんだよなさっき
H1941  01:44:09.16–01:44:09.88  さっき。
C1868  01:44:10.00–01:44:13.92  いやパラゴン1イグナス1イグナスあっパラゴン1イグナス1か
H1942  01:44:10.04–01:44:11.72  いや、パラゴン1イグナス1。
H1943  01:44:11.80–01:44:14.20  イグナス、あ、パラゴン1イグナス1か?
C1869  01:44:14.24–01:44:16.32  これのイグナスの人は誰なんだ
H1944  01:44:14.44–01:44:16.84  これのイグナスの人は誰なんだ?
C1870  01:44:19.59–01:44:19.76  えっ
H1945  01:44:19.72–01:44:21.24  え、
C1871  01:44:21.04–01:44:21.36  誰だ?
C1872  01:44:21.74–01:44:22.70  ウルハさん。
H1946  01:44:21.88–01:44:24.84  ウルハさんさっき耳たやさんっていう話あったけど、
C1873  01:44:22.70–01:44:23.58  さっき耳たやさん。
C1874  01:44:23.58–01:44:24.30  はいはいはい。
H1947  01:44:24.84–01:44:25.88  ちょっと私呼びました
C1875  01:44:24.94–01:44:25.74  私呼びました。
C1876  01:44:27.26–01:44:28.94  えっとね、バイクできてほしいって。
H1948  01:44:27.32–01:44:29.40  えっとね、バイクで来てほしいって。
C1877  01:44:30.62–01:44:30.70  あ
H1949  01:44:31.02–01:44:33.26  あー、なるほど。
C1878  01:44:32.14–01:44:32.78  あ、なるほど。
C1879  01:44:33.34–01:44:34.78  もう車できちゃった。
H1950  01:44:33.58–01:44:35.10  もう車で来ちゃった。
C1880  01:44:37.02–01:44:39.34  かなえさんがね、今ちょっと、あ、待ってね。
H1951  01:44:37.18–01:44:39.66  金井さんがね、今ちょっとおとい、あ、待ってね、
C1881  01:44:39.58–01:44:41.82  かなえさん、バイク、バイクじゃねえや、車できちゃったって言ってる、
H1952  01:44:39.66–01:44:42.62  金井さん、バイ、バイクじゃねえや、車で来ちゃったって言ってるりんちゃんが。
C1882  01:44:41.82–01:44:42.38  耳ちゃんが。
C1883  01:44:43.26–01:44:46.06  まあ、別にその近いから、バイクから、バイクに変えるぐらい、
H1953  01:44:43.58–01:44:47.34  別にその近いから、バイクからバイクに変えるぐらい操作もなくないか?
C1884  01:44:46.14–01:44:47.02  造作もなくないか。
C1885  01:44:47.26–01:44:48.54  バイクに変えてほしいって。
H1954  01:44:47.42–01:44:49.10  バイクに変えて欲しいって。
C1886  01:44:49.42–01:44:50.22  オッケーです。
H1955  01:44:49.74–01:44:50.54  オッケーです
H1956  01:44:53.42–01:44:54.46  え、これさ、だ
C1887  01:44:53.50–01:44:54.06  え、これさ。
H1957  01:44:55.10–01:44:55.18  誰
C1888  01:44:56.16–01:44:58.32  誰のイグナスを入れればいいの?
H1958  01:44:56.54–01:44:58.54  のイグナスを入れればいいの?
C1889  01:44:59.28–01:45:00.64  えっと、カレーとセリさん。
H1959  01:44:59.51–01:45:01.19  えっと、カレツとセリさん。
```

#### T01:45

```text
C1890  01:45:01.12–01:45:02.32  ああ、オッケーオッケーオッ
H1960  01:45:01.27–01:45:04.15  ああ、オッケー、オッケーこれセリさんの。
C1891  01:45:03.52–01:45:04.40  ケー。
H1961  01:45:04.31–01:45:06.47  うん、セリさんの配置はどこだ?
C1892  01:45:04.64–01:45:05.84  セリさんの配置はどこだ?
C1893  01:45:08.56–01:45:11.52  ああ、ガレージの4人があれなのか、セリなのか、
H1962  01:45:08.79–01:45:11.75  ああ、ガレージの4人があれなのか、セリなのか、
C1894  01:45:11.52–01:45:11.92  あと1が。
H1963  01:45:11.75–01:45:12.63  あと1が。
C1895  01:45:11.92–01:45:13.28  ああ、そうそうそう。
H1964  01:45:12.71–01:45:13.75  そうそうそうそうこれ
C1896  01:45:13.36–01:45:15.60  え、これ、セリはどこか分かってる?
H1965  01:45:14.39–01:45:18.79  シェリーはどこか分かってる、このジャーニージャーニー左手前しかうち知らないんだけど、
C1897  01:45:15.60–01:45:18.56  このジャーニージャーニー左手前しか知らないんだけど、
C1898  01:45:18.56–01:45:19.44  もう1人の配置を。
H1966  01:45:18.79–01:45:19.59  もう1人の配置を。
H1967  01:45:19.67–01:45:22.23  あ、1人の配置はない、ないから、フレックスに動ける人あ、
C1899  01:45:19.68–01:45:20.48  1人の配置はない。
C1900  01:45:20.73–01:45:21.76  ないからフレックスに動ける人。
C1901  01:45:21.84–01:45:22.80  ああ、オッケー。
H1968  01:45:22.31–01:45:24.63  オッケーをセリは把握してる?
C1902  01:45:22.80–01:45:24.16  セリは把握してる?
C1903  01:45:24.72–01:45:25.28  いや、言ってない。
H1969  01:45:25.03–01:45:25.35  言ってない
C1904  01:45:26.24–01:45:27.20  セリ、今どこいる?
H1970  01:45:26.47–01:45:27.51  セリー、今どこいる?
C1905  01:45:31.38–01:45:32.74  セリーガレージ前来れる?
H1971  01:45:31.62–01:45:33.06  シェリー、ガレージ前来れる?
C1906  01:45:33.06–01:45:33.62  配置の話。
H1972  01:45:33.22–01:45:36.10  配置の車持ってガレージ来てって言えば多分伝わる。
C1907  01:45:33.62–01:45:35.70  車持ってガレージ来てって言えば多分伝わる。
C1908  01:45:36.10–01:45:36.42  オッケー。
H1973  01:45:36.18–01:45:36.50  オッケー。
C1909  01:45:36.74–01:45:37.30  えっと。
H1974  01:45:36.98–01:45:40.58  えっと、シェリーって車何持ってんだ?
C1910  01:45:38.90–01:45:40.26  セリーって車何持ってんだ?
C1911  01:45:42.42–01:45:43.38  イグナス持ってんじゃない?
H1975  01:45:42.50–01:45:43.86  リグナス持ってんじゃない?
C1912  01:45:43.70–01:45:47.38  7214側からさ裏口の角度届かないんだけど、
H1976  01:45:44.02–01:45:47.70  7214側からさ、裏口の角度届かないんだけど、
C1913  01:45:47.38–01:45:48.10  こういうもん。
H1977  01:45:47.70–01:45:48.58  こういうもん。
C1914  01:45:53.30–01:45:54.34  セリーいますか?
H1978  01:45:53.46–01:45:54.66  セリーいますか?
H1979  01:45:55.30–01:45:57.22  あ、今ね、離席してるっぽい。
C1915  01:45:55.38–01:45:56.66  あ、今ね離席してるっぽい。
C1916  01:45:57.30–01:45:57.78  オッケー。
H1980  01:45:57.54–01:45:58.26  オッケー。
```

#### T01:46

```text
C1917  01:46:01.64–01:46:03.00  金持ちってかなかなんだっけ?
H1981  01:46:01.79–01:46:03.55  金持ちってかなんだっけ?
C1918  01:46:04.28–01:46:09.24  えっああれ確かに結局多分どっちになったのラムチとかないさんあっ
H1982  01:46:04.35–01:46:07.47  え、あ、あれ確かに結局多分どっちなんだ?
H1983  01:46:07.55–01:46:08.91  ラムチと金井さん。
H1984  01:46:10.03–01:46:11.23  あ、ok金井さんだっぺ
C1919  01:46:10.04–01:46:11.00  オッケーかなえさんだって
C1920  01:46:27.48–01:46:31.96  セリさんが聞き慣れなさすぎてセリーのこと言ってるんだよなって一回確認しちゃうんだよ
H1985  01:46:27.84–01:46:30.96  セリさんが聞き慣れなさすぎて、セリーのこと言ってるんだよなって、
H1986  01:46:30.96–01:46:32.08  1回確認したんだよな。
C1921  01:46:31.96–01:46:32.28  なあれ?
H1987  01:46:32.16–01:46:32.48  あれ、
C1922  01:46:34.28–01:46:36.76  え、そう、セリさんって言われても、セリか?
H1988  01:46:34.32–01:46:37.04  え、そう、セリさんって言われても、セリか?
C1923  01:46:36.92–01:46:37.56  みたいな。
H1989  01:46:37.12–01:46:38.00  みたいな。
C1924  01:46:38.12–01:46:39.32  確かに、みんなセリって言うからな。
H1990  01:46:38.80–01:46:39.92  セリーって言うからな。
H1991  01:46:45.12–01:46:45.36  オッケー
H1992  01:46:46.80–01:46:46.88  よ
H1993  01:46:48.24–01:46:49.36  せ、どうしたの?
C1925  01:46:50.76–01:46:53.32  うん、なんだっけ、なんか言おうとしたっけかな、
H1994  01:46:51.52–01:46:53.60  なんだっけななんか言おうとしたっけかな、
C1926  01:46:53.32–01:46:53.96  エサニウチ。
H1995  01:46:53.60–01:46:54.48  サネ打ち。
C1927  01:46:55.64–01:46:55.96  いや、
H1996  01:46:55.99–01:46:59.35  いや、この特に聞くのやめてほしいんだよな。
C1928  01:46:57.08–01:46:57.56  特に。
```

#### T01:47

```text
C1929  01:47:00.28–01:47:02.52  いや、もうないかも。
H1997  01:47:00.47–01:47:01.11  いや、
H1998  01:47:01.75–01:47:02.63  もうないかも。
C1930  01:47:02.52–01:47:05.56  いや、あの、車をさ、パラゴン2台の予定だった。
H1999  01:47:02.71–01:47:06.15  いや、あの、車をさ、パラゴン2台の予定だったから、
C1931  01:47:05.84–01:47:08.96  だから、うちとりさのパラゴン詰めるのかなと思ってたのよ。
H2000  01:47:06.15–01:47:09.11  最初、だから、うちとリサのパラゴン詰めんのかなと思ってたのよ。
C1932  01:47:09.12–01:47:10.80  あ、いや、違う違う、これは何でもいい、車は。
H2001  01:47:09.19–01:47:12.31  あ、違う、違う、これは何でもいい車はとりあえずのやつ?
C1933  01:47:10.80–01:47:11.92  とりあえずのやつ。
C1934  01:47:12.32–01:47:12.72  うん。
H2002  01:47:12.47–01:47:13.11  うん。
C1935  01:47:13.20–01:47:14.16  車車の指定はない。
H2003  01:47:13.27–01:47:13.75  これは車
H2004  01:47:13.75–01:47:17.03  種の指定は、あの、カ月とセリーさんの、あの、
C1936  01:47:14.16–01:47:18.00  あの、かげつとセリーさんの、あの、逃走用の車って感じ。
H2005  01:47:17.03–01:47:18.31  逃走用の車って感じ。
C1937  01:47:18.08–01:47:19.12  うんうんうんうん。
H2006  01:47:18.39–01:47:23.35  うん、あれだよね、うちとリサはさ、歩兵でいいみたいな話の役割んとこ、
C1938  01:47:19.12–01:47:19.52  あれだよね。
C1939  01:47:19.52–01:47:23.04  うちとりさはさ、歩兵でいいみたいな話の役割のとこ?
C1940  01:47:23.04–01:47:24.32  最後、ベルなら。
H2007  01:47:23.35–01:47:24.39  最後、ベルなら。
C1941  01:47:24.40–01:47:25.20  あ、そうそうそうそう。
H2008  01:47:24.47–01:47:25.19  あ、そうそうそうそう。
H2009  01:47:25.27–01:47:25.67  あ、そうだ
C1942  01:47:25.28–01:47:25.92  あ、そうだよね。
H2010  01:47:25.67–01:47:25.91  よね。
C1943  01:47:26.31–01:47:27.76  で、車を出しての話か。
H2011  01:47:26.70–01:47:27.98  車を出しての話か
C1944  01:47:27.84–01:47:28.48  歩兵の人。
C1945  01:47:28.48–01:47:28.96  そうそうそう。
C1946  01:47:32.48–01:47:35.12  みんな開始時間になってから、わたわた聞き出すんだよね。
H2012  01:47:32.78–01:47:35.66  みんな開始時間になってから、こう、わたわた聞き出すんだよね。
C1947  01:47:36.82–01:47:39.70  まあ聞ける人がね、かなえさんしかいないから、
H2013  01:47:36.94–01:47:40.06  まあ、聞ける人がね、かえさんしかいないから、
C1948  01:47:39.94–01:47:41.38  あの
H2014  01:47:40.06–01:47:40.22  あの
H2015  01:47:40.86–01:47:42.14  全員を思うよ
C1949  01:47:43.06–01:47:45.30  全員を回せたら多分あれだと思う。
H2016  01:47:43.26–01:47:45.50  全員を思わせた多分ね、あれだと思う。
C1950  01:47:45.47–01:47:47.86  あの傭兵探すのがまずめっちゃ
H2017  01:47:45.66–01:47:48.06  あの傭兵探すのがまずめっちゃ
C1951  01:47:49.14–01:47:53.62  そうごたったごたったっていうかいなかったマジで傭兵がみんな多分一生懸命探してたけど
H2018  01:47:49.18–01:47:54.14  そうごたったごったってか、いなかった、マジで傭兵がみんな多分一生懸命探してたけど。
C1952  01:47:55.30–01:47:57.86  準備の方はどうですかもうそろ
H2019  01:47:55.54–01:47:57.30  準備の方はどうですか?
H2020  01:47:57.46–01:47:58.18  もうそろそろ
C1953  01:47:59.14–01:48:04.82  始めれそうですかちょっと待ってねセリー待つあっいるいるいる
H2021  01:47:59.30–01:48:00.50  始めれそうですか?
```

#### T01:48

```text
H2022  01:48:00.58–01:48:01.14  ちょっと待ってね
H2023  01:48:01.86–01:48:02.66  セリー待つ
H2024  01:48:04.58–01:48:05.38  いるいる。
C1954  01:48:06.26–01:48:06.66  了解?
H2025  01:48:06.42–01:48:06.90  了解
C1955  01:48:07.38–01:48:12.58  先輩先にジャーニー入れましょうこれあっオッケーオッケーじゃあうち先に入れるね。
H2026  01:48:07.62–01:48:09.94  先輩、先にジャニー入れましょう、これ。
H2027  01:48:10.26–01:48:10.90  あ、okok
H2028  01:48:11.78–01:48:14.02  先に入れるね、一番最初。
C1956  01:48:12.75–01:48:13.46  一番最初
C1957  01:48:20.98–01:48:22.82  えっとかげつさんと
H2029  01:48:21.06–01:48:23.30  えっと、か月さんとああ
C1958  01:48:23.86–01:48:28.10  セリーがえっとまあ割と自由に中で戦って、
H2030  01:48:24.23–01:48:26.71  シェリーが、えっと、まあ、割と自由に
H2031  01:48:27.35–01:48:31.51  中で戦って、私と裏先輩はジャーニーの裏で戦う。
C1959  01:48:28.18–01:48:30.98  私と浦先輩はジャーニーの裏で戦う。
C1960  01:48:31.46–01:48:31.86  うん。
H2032  01:48:31.67–01:48:33.43  うん、ジャーニーの後ろは
C1961  01:48:31.94–01:48:38.10  ジャーニーの後ろは扱わないかもなうんセリーは一番自由に動いていいって言ってた
H2033  01:48:34.07–01:48:35.03  扱わないかもな。
H2034  01:48:35.11–01:48:38.63  うん、あ、セリーは一番自由に動いていいって言ってた。
C1962  01:48:39.74–01:48:39.98  はい。
H2035  01:48:39.91–01:48:40.39  はい。
C1963  01:48:40.62–01:48:43.90  いや、普通にあのグレで誘惑して死にそうで怖いっす。
H2036  01:48:40.71–01:48:43.99  いや、普通にあのグレで浮爆して死にそうで怖いっす。
C1964  01:48:43.98–01:48:46.86  うん、じゃあ誘惑して死ぬのはうちらということで。
H2037  01:48:44.15–01:48:47.19  うん、じゃあ予爆して死ぬのはうちらということで。
C1965  01:48:47.50–01:48:48.22  うん、大丈夫。
H2038  01:48:47.59–01:48:48.47  うん、大丈夫。
C1966  01:48:48.54–01:48:53.10  あとはもうセリーが全部ローラーしてくれれば、
H2039  01:48:48.63–01:48:49.75  あとはやったっていいけどね。
H2040  01:48:49.83–01:48:49.99  それ。
H2041  01:48:50.07–01:48:51.83  うん、あとはもうセリーが全
H2042  01:48:51.83–01:48:54.15  部ローラーしてくれればガレージで。
C1967  01:48:53.42–01:48:54.06  ガレージで。
C1968  01:48:54.70–01:48:56.70  東東から西東まで。
H2043  01:48:55.05–01:48:58.01  東塔から西塔までエアローラー破壊してもらえば
C1969  01:48:56.70–01:48:58.78  ローラー破壊してもらえば、ガガガガガって。
H2044  01:48:58.73–01:48:59.53  知ってる人いる?
```

#### T01:49

```text
C1970  01:49:01.98–01:49:02.30  ありがとう。
H2045  01:49:02.17–01:49:03.29  了解したありがとう
C1971  01:49:02.86–01:49:03.34  ありがとう。
C1972  01:49:04.62–01:49:08.38  もしイチゴ取られても、あのイチゴが西と東取れたら、
H2046  01:49:05.53–01:49:07.37  取られても、あの、一応いないんだ。
C1973  01:49:08.46–01:49:08.94  あんま。
C1974  01:49:08.94–01:49:10.46  いないいない。
H2047  01:49:09.13–01:49:10.17  いないっぽいなあんまいない
C1975  01:49:10.78–01:49:11.34  うん。
C1976  01:49:13.42–01:49:15.02  だってパル救急じゃん
H2048  01:49:13.93–01:49:15.29  パル救急じゃん
C1977  01:49:16.30–01:49:21.82  そうなのよいけるようにはなったけどね救急も救急いけなかったらやばかったね
H2049  01:49:16.49–01:49:17.37  そうなのよ。
H2050  01:49:20.09–01:49:22.41  救急行けなかったらやばかったね。
C1978  01:49:23.90–01:49:29.82  しかも傭兵の傭兵1人だけヘリやってるのに普通にそうなんだよね
H2051  01:49:24.24–01:49:27.20  しかも傭兵の傭兵1人だけヘリや
H2052  01:49:29.36–01:49:32.56  そうなんだよね。
C1979  01:49:31.10–01:49:35.42  そんなに入ってないんだ2層はガレージに入ってくるけど後ろから撃ってあげるも余
H2053  01:49:32.88–01:49:35.44  西塔はガレージに入ってるからちょっと後ろから打ってあげるも
C1980  01:49:35.82–01:49:40.38  裕ある時してほしいその時の最初余裕ある時多めに撃ち込みます
H2054  01:49:36.24–01:49:37.84  余裕ある時してほしいその時の。
C1981  01:49:42.28–01:49:48.44  1号の絵には1音と16にヘリがいかないかもあれしてねあの調べて
H2055  01:49:42.56–01:49:47.04  一望の絵には1音と16にヘリがいかないかもあれでしたね、
H2056  01:49:47.04–01:49:47.20  あの
H2057  01:49:48.08–01:49:48.64  調べて
C1982  01:49:49.24–01:49:52.60  報告して口すいませんラムチが東東から落ちてしまいました
H2058  01:49:49.44–01:49:52.80  報告して口ですいません、ラムチが東塔から落ちてしまいました
H2059  01:49:53.44–01:49:53.60  ね
C1983  01:49:54.68–01:49:55.24  死んだか?
H2060  01:49:54.72–01:49:55.20  死んだか?
C1984  01:49:56.52–01:49:58.92  いや生きてんじゃないしゃべってたよさっき落ちちゃったって
H2061  01:49:56.69–01:49:59.25  いや、生きてんじゃない、喋ってたよ、さっき落ちちゃったって
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 01:50–02:00

[01:50](#t0150) · [01:51](#t0151) · [01:52](#t0152) · [01:53](#t0153) · [01:54](#t0154) · [01:55](#t0155) · [01:56](#t0156) · [01:57](#t0157) · [01:58](#t0158) · [01:59](#t0159)

#### T01:50

```text
C1985  01:50:01.40–01:50:07.08  途中でしゃべってたんじゃないですかああかもねあっ死んだじゃんだって屋上だよ
H2062  01:50:01.49–01:50:03.17  途中で生きてはいる
H2063  01:50:04.13–01:50:04.93  ああかもね。
H2064  01:50:06.61–01:50:07.17  屋上だよ
C1986  01:50:08.44–01:50:12.12  オッケー高いところから落ちて死なない?
H2065  01:50:09.09–01:50:09.49  ちゃんと
H2066  01:50:10.29–01:50:12.21  高いところから落ちて死なない?
C1987  01:50:12.12–01:50:17.24  でもこれ確かにラムチが蘇生入るタイミングであれかな?
H2067  01:50:12.29–01:50:12.85  でもこれ確かに
H2068  01:50:13.57–01:50:15.97  ダムチが蘇生入るタイミングで
H2069  01:50:16.93–01:50:17.49  あれかな
C1988  01:50:18.28–01:50:21.24  お日様担当だから、もしかしたら朝になるかもしれないね。
H2070  01:50:18.29–01:50:21.81  お日様担当だから、もしかしたら朝になるかもしれないね。
C1989  01:50:23.16–01:50:23.80  ガチで暑い。
H2071  01:50:23.41–01:50:27.01  ガチでこれもうそろそろ始めなくちゃ15分経っちゃうから。
C1990  01:50:23.80–01:50:27.00  これもうそろそろ始めなくちゃ15分経っちゃうから。
C1991  01:50:27.40–01:50:29.00  うん、始めちゃっていいんじゃないか。
H2072  01:50:27.81–01:50:29.65  うん、始めちゃっていいんじゃないか。
C1992  01:50:29.72–01:50:31.32  あの爆破の手前までやっていいよ。
H2073  01:50:29.97–01:50:31.57  あの、爆破の手前までやっていいよ。
H2074  01:50:31.65–01:50:32.13  はい。
C1993  01:50:32.60–01:50:35.56  はい、じゃああのタブレットも開始押しますね。
H2075  01:50:32.77–01:50:35.81  はい、じゃあ、あの、タブレットも開始押しますね。
C1994  01:50:35.96–01:50:36.60  お願いします。
H2076  01:50:36.13–01:50:36.85  お願いします。
C1995  01:50:36.68–01:50:37.24  お願いします。
H2077  01:50:36.93–01:50:37.81  お願いします。
C1996  01:50:37.24–01:50:37.88  お願いします。
C1997  01:50:39.64–01:50:40.52  気合入れてくれます。
H2078  01:50:39.89–01:50:40.85  気合い入れてくれ。
C1998  01:50:41.88–01:50:44.36  ちでうちこれじゃね、動かすからね、爆発したら。
H2079  01:50:41.97–01:50:44.93  ちりうち、これじゃね動かすからね、爆発したら。
C1999  01:50:45.16–01:50:45.40  はい。
H2080  01:50:45.25–01:50:47.97  はい。
C2000  01:50:47.04–01:50:49.28  ワンチャン巻き込まれて殺された。
H2081  01:50:48.05–01:50:49.33  ワンチャン巻き込まれる可能性
C2001  01:50:50.24–01:50:51.28  うん、ちょっと離れるわよ
H2082  01:50:50.69–01:50:51.89  ちょっと離れるわ。
C2002  01:50:57.76–01:50:58.08  いしょ
H2083  01:50:57.92–01:50:58.32  よいし
H2084  01:50:58.32–01:51:24.80  ょ。
```

#### T01:51

```text
C2003  01:51:37.70–01:51:40.26  これガレージ前塞ぐトラックって誰が鍵持ってる?
H2085  01:51:37.81–01:51:40.85  これ、ガレージ前塞ぐトラックって、誰が鍵持ってる?
C2004  01:51:42.50–01:51:44.50  鍵持ってるかわかんないけど、私動かせる。
H2086  01:51:42.77–01:51:44.77  鍵持ってるかわかんないけど、私動かせる、
C2005  01:51:44.50–01:51:44.90  一応。
H2087  01:51:44.77–01:51:45.09  一応。
C2006  01:51:45.06–01:51:45.70  あ、オッケー。
H2088  01:51:45.17–01:51:46.13  あ、オッケー。
H2089  01:51:46.29–01:51:47.41  うん、あ、ごめん、トラック?
C2007  01:51:46.34–01:51:46.58  うん。
C2008  01:51:46.58–01:51:46.90  あ、ごめん。
C2009  01:51:46.90–01:51:47.30  トラック?
C2010  01:51:47.30–01:51:50.74  トラック僕が鍵持ってるけど、あの僕も屋上乗ってるわ。
H2090  01:51:47.49–01:51:51.41  トラック、僕が鍵持ってるけど、あの、僕も屋上乗ってるわ。
C2011  01:51:51.50–01:51:53.42  ラメちゃんが動かせるっぽいから。
H2091  01:51:51.57–01:51:53.49  フラミちゃんが動かせるっぽいから。
C2012  01:51:53.58–01:51:54.46  誰でも動かせると思う。
H2092  01:51:53.73–01:51:54.45  誰でも動かせると思う。
C2013  01:51:54.46–01:51:55.10  あ、これ誰でもいける。
H2093  01:51:54.53–01:51:54.77  あ、これ
H2094  01:51:54.93–01:51:55.65  誰でもいける?
C2014  01:51:55.10–01:51:55.98  うん。
H2095  01:51:55.73–01:51:55.97  うん。
C2015  01:51:56.86–01:51:57.26  オッケー。
H2096  01:51:57.08–01:51:57.40  o k
```

#### T01:52

```text
C2016  01:52:04.06–01:52:06.30  みんなが入ったら、私が蓋塞ぎます。
H2097  01:52:04.36–01:52:06.60  みんなが入ったら、私が2塞ぎます。
C2017  01:52:06.54–01:52:07.90  あ、ありがとうございます。
H2098  01:52:06.68–01:52:07.96  あ、ありがとうございます。
C2018  01:52:39.04–01:52:39.28  フッ
C2019  01:52:44.72–01:52:48.88  これ先にカードキー取るよねミータヤ先にカードす
H2099  01:52:44.84–01:52:47.64  これ先にカードキー取るよね、ニータや。
H2100  01:52:47.96–01:52:48.76  先にカード。
H2101  01:52:48.84–01:52:49.08  ok
H2102  01:52:50.12–01:52:51.24  なんかすいません、起きました
C2020  01:52:50.40–01:52:55.12  いません起きました出たタイミングで閉めるわおはようピンコやるから、
H2103  01:52:52.04–01:52:53.00  タイミングで閉めるわ。
H2104  01:52:53.08–01:52:53.88  おはよう。
H2105  01:52:54.52–01:52:55.32  金庫やるから、ちょっと。
C2021  01:52:55.12–01:52:56.72  ちょっと一回静かにしてパーティー
H2106  01:52:55.60–01:52:57.44  ちょっと、一回静かにしてもらっていい。
```

#### T01:53

```text
C2022  01:53:37.34–01:53:40.62  爆破前にファストグリーン飲むから、爆破の前にご一歩ください。
H2107  01:53:37.61–01:53:40.81  爆破前にファストグリーン飲むから、爆破の前にもう一歩下
C2023  01:53:41.18–01:53:41.58  はい。
H2108  01:53:41.69–01:53:42.17  ろい。
C2024  01:53:47.18–01:53:49.02  まあ、うちはジャンに詰めてからでいっか、
H2109  01:53:47.29–01:53:50.01  まあ、うちはジャンに詰めてからいっか、ファストグリーン。
C2025  01:53:49.02–01:53:49.66  ファストグリーン。
C2026  01:53:49.66–01:53:55.50  塞いでもらうから飲む余裕あるし。
H2110  01:53:54.37–01:53:57.57  塞いでもらうから飲む余裕あるお薬持てる方いますか?
C2027  01:53:55.50–01:53:57.02  お薬持ってる方いますか。
C2028  01:53:57.82–01:53:58.54  もう時間ないんです。
H2111  01:53:57.89–01:53:58.69  もう時間ないんで。
C2029  01:53:58.70–01:53:58.94  あるよ。
H2112  01:53:58.77–01:53:59.57  あるよ。
```

#### T01:54

```text
C2030  01:54:01.54–01:54:01.62  何
C2031  01:54:02.66–01:54:02.90  個何個?
H2113  01:54:02.85–01:54:04.29  もう1回金庫やるから
C2032  01:54:02.90–01:54:06.18  もう一回金庫やるから静かにお願いします。
H2114  01:54:05.09–01:54:06.53  静かでお願いします。
C2033  01:54:06.42–01:54:07.94  えっとね2個ある
H2115  01:54:06.61–01:54:08.61  えっとね、2個ある。
C2034  01:54:09.46–01:54:12.26  1個だけ誰かくださいあっセリに渡すわ1個うち。
H2116  01:54:09.57–01:54:10.77  1個だけ誰かください。
H2117  01:54:10.85–01:54:12.37  あ、セリに渡すわ1個うち。
C2035  01:54:12.34–01:54:12.90  オッケー。
H2118  01:54:12.53–01:54:15.25  オッケーてか無線しちゃダメだったんだ、やっぱ。
C2036  01:54:13.38–01:54:14.58  てか無線しちゃダメだったんだやっぱ
C2037  01:54:16.10–01:54:18.26  全然大丈夫すぐ怒られるわ
H2119  01:54:16.21–01:54:17.33  全然大丈夫。
H2120  01:54:17.65–01:54:18.93  すぐ怒られるわ。
C2038  01:54:23.06–01:54:23.30  ありがとう。
H2121  01:54:23.09–01:54:23.17  あと
C2039  01:54:23.94–01:54:24.18  はい。
H2122  01:54:24.10–01:54:24.98  はい、
C2040  01:54:26.18–01:54:30.34  もう大丈夫ですタイヤ裏でよかったですって言われてる力出るよねそれうん
H2123  01:54:26.26–01:54:27.62  もう大丈夫です。
H2124  01:54:28.26–01:54:28.74  裏方です
H2125  01:54:29.78–01:54:30.66  よねそれ。
C2041  01:54:33.84–01:54:35.44  さすがに頭お尻やんないんだ。
H2126  01:54:34.18–01:54:36.02  さすがに頭お尻やんないんだ。
C2042  01:54:37.92–01:54:40.16  今頭お尻やったら殺される
H2127  01:54:38.10–01:54:40.58  今、頭お尻やったら殺される。
H2128  01:54:41.86–01:54:43.30  こ、怖え。
C2043  01:54:42.00–01:54:42.72  怖ええ
```

#### T01:55

```text
C2044  01:55:09.12–01:55:10.56  頭お尻
H2129  01:55:09.49–01:55:10.61  頭教えて
C2045  01:55:11.92–01:55:14.64  ごめん一応確認なんだけど金井君出る場所ってガレージだったよね。
H2130  01:55:12.05–01:55:14.93  ま一応確認なんだけど、金井君出る場所ってガレージだったよね。
C2046  01:55:14.80–01:55:20.16  数じゃない頭の文字箱ガレージなんだけどこれまず余談なんだけど
H2131  01:55:15.01–01:55:16.77  数だな頭の文字は
H2132  01:55:17.89–01:55:20.61  ガレージなんだけど、これマジ余談なんだけど、
H2133  01:55:20.61–01:55:20.85  おい
C2047  01:55:21.36–01:55:25.68  今思えばラウドとサイレント同時にやってさ今回ガレージしか来なかったらさ
H2134  01:55:21.49–01:55:23.97  今思えばダウンドとサイレント同時にやってさ、
H2135  01:55:23.97–01:55:25.01  今回ガレージしか来なかった。
H2136  01:55:25.31–01:55:25.95  だったらさ
C2048  01:55:26.48–01:55:31.52  あのサイレントで正面開けといてガレージ爆破で入ってディスナーのためにやったことも
H2137  01:55:26.67–01:55:26.83  あの
H2138  01:55:27.47–01:55:31.31  サイレントで正面開けといて、ガレージ爆破で入ってリスナーのためにやった
H2139  01:55:31.55–01:55:32.75  のは入ってこない読みありかもしれない
C2049  01:55:33.36–01:55:34.88  ありかもこちら。
C2050  01:55:34.88–01:55:35.20  みんな
H2140  01:55:37.31–01:55:37.63  よ
H2141  01:55:38.27–01:55:38.83  みんな行ける?
C2051  01:55:38.32–01:55:38.72  行ける。
C2052  01:55:38.88–01:55:39.12  飲んで。
C2053  01:55:46.96–01:55:47.44  飲むか。
H2142  01:55:47.15–01:55:48.83  飲むか、みんな飲んでんな。
C2054  01:55:47.76–01:55:48.40  みんな飲んでんだ。
C2055  01:55:58.16–01:55:58.72  もっとこう。
H2143  01:55:58.28–01:56:00.36  こもっとこうやめて、うちの
C2056  01:55:59.28–01:56:00.00  やめて、うちの。
```

#### T01:56

```text
C2057  01:56:00.72–01:56:02.00  発音が普通に悪いみたいな。
H2144  01:56:01.00–01:56:02.68  発音が普通に悪いみたいな。
C2058  01:56:03.12–01:56:03.84  いつでも行けます。
H2145  01:56:03.16–01:56:04.28  いつでもいけます。
C2059  01:56:07.28–01:56:07.92  いいよ。
H2146  01:56:07.48–01:56:08.28  いいよ。
C2060  01:56:17.36–01:56:20.72  僕のバイクが入ったら閉めて、二台目の、僕二台入れるから。
H2147  01:56:17.56–01:56:21.08  僕のバイクが入ったら閉めて、2台目の、僕2台入れるから。
C2061  01:56:21.04–01:56:21.36  了解です。
H2148  01:56:21.16–01:56:21.64  了解です。
C2062  01:56:21.36–01:56:22.56  あ、いや、嘘、タイヤ、これ。
H2149  01:56:21.72–01:56:22.76  ありがとう。
C2063  01:56:22.64–01:56:23.44  マミンムメンも。
H2150  01:56:22.84–01:56:24.28  豆むめも乗ってこうかな。
C2064  01:56:23.44–01:56:24.15  自分で乗ってこうかな。
C2065  01:56:24.15–01:56:25.76  マミンムメンもで、かきくげこう。
H2151  01:56:24.36–01:56:25.96  豆ムメンもでかきくけこ。
C2066  01:56:27.36–01:56:28.72  ガレージ入る順番。
H2152  01:56:27.63–01:56:29.23  ガレージ入る順番、
C2067  01:56:29.52–01:56:32.08  ジャーニー、車、バイクでお願いします。
H2153  01:56:29.87–01:56:32.43  ジャーニー車、バイクでお願いします。
C2068  01:56:35.36–01:56:36.00  バイク。
H2154  01:56:35.63–01:56:38.35  バイクからかも僕の、僕らの、あの、金持ち組だから、
C2069  01:56:36.08–01:56:38.40  僕の、僕らの、あの金持ち組だから、バイク。
H2155  01:56:38.35–01:56:41.87  バイク最初からバイクジャーニー車okok
C2070  01:56:38.72–01:56:41.92  バイクじゃあ最後に車あっオッケーはいオッケー
C2071  01:56:43.04–01:56:49.28  車が全部入ったら閉めます出荷しますよはー
H2156  01:56:43.23–01:56:45.07  車が全部入ったら閉めます。
H2157  01:56:48.43–01:56:49.55  貸しますよ。
H2158  01:56:50.51–01:56:50.99  はい。
C2072  01:56:50.96–01:56:52.72  いレッツゴーゴーゴーゴー
H2159  01:56:51.39–01:56:53.23  はい、レッツゴーゴーゴーゴー。
C2073  01:56:58.32–01:56:59.12  ちょっとバックしな
H2160  01:56:58.59–01:56:59.79  ちょっとバックしな。
```

#### T01:57

```text
C2074  01:57:01.44–01:57:02.24  斜め自信が
H2161  01:57:01.71–01:57:02.51  ダメ自身が
C2075  01:57:04.64–01:57:05.04  うん
C2076  01:57:16.14–01:57:16.94  花火しけてね。
H2162  01:57:16.27–01:57:17.15  花火しけってね
C2077  01:57:18.22–01:57:19.02  蹴ってるかも。
H2163  01:57:18.43–01:57:19.63  蹴ってるかも。
C2078  01:57:20.30–01:57:20.86  しけてる?
H2164  01:57:20.43–01:57:21.31  しけってる?
C2079  01:57:21.50–01:57:22.62  花火しけてるかなんか。
H2165  01:57:21.63–01:57:23.55  花火しけってるかなんか大丈夫そう?
C2080  01:57:22.78–01:57:23.34  大丈夫そう?
C2081  01:57:23.50–01:57:23.82  開かない?
H2166  01:57:23.63–01:57:24.43  開かない?
C2082  01:57:23.82–01:57:24.62  いや。
H2167  01:57:24.59–01:57:24.91  いや
C2083  01:57:26.86–01:57:28.70  で、ミータよ、それ、ちょっと調べて書いてるけど、
H2168  01:57:26.99–01:57:27.47  で、見たよ。
H2169  01:57:27.55–01:57:29.87  それ、起動したって書いてあるけど、自分で。
C2084  01:57:28.70–01:57:29.18  自分で。
C2085  01:57:30.54–01:57:30.70  あっ。
H2170  01:57:30.67–01:57:30.99  あ
C2086  01:57:31.34–01:57:31.58  あっ。
C2087  01:57:32.30–01:57:32.38  ん?
C2088  01:57:33.42–01:57:33.98  ピピー。
H2171  01:57:33.71–01:57:34.03  ピピ
C2089  01:57:34.38–01:57:35.50  ピッチしてなかったんかい。
H2172  01:57:34.67–01:57:36.03  ッチしてなかったんかい。
C2090  01:57:36.06–01:57:36.70  点火したっぽい。
H2173  01:57:36.19–01:57:37.23  点火したっぽい。
C2091  01:57:38.38–01:57:39.18  わー、バカピカ。
H2174  01:57:38.51–01:57:39.79  わあ、バカった、ナイフ
C2092  01:57:39.34–01:57:39.74  ナイス。
C2093  01:57:40.22–01:57:41.18  グリーン飲みます。
H2175  01:57:40.43–01:57:41.47  グリー飲みます。
C2094  01:57:42.70–01:57:42.94  どうぞ。
H2176  01:57:42.91–01:57:43.63  どうぞ。
C2095  01:57:49.35–01:57:51.35  あっセリそこじゃないちょっと手前に置ける?
H2177  01:57:49.39–01:57:50.51  あ、セリそこじゃない。
H2178  01:57:50.59–01:57:51.87  ちょっと手前に置ける?
C2096  01:57:53.03–01:57:53.59  イグナス?
H2179  01:57:53.15–01:57:53.71  色なんつう?
H2180  01:57:56.59–01:57:57.23  に入ってて。
```

#### T01:58

```text
C2097  01:58:02.18–01:58:03.06  引きそう引きそう。
H2181  01:58:02.44–01:58:03.72  引きそう、引きそう。
H2182  01:58:07.24–01:58:08.04  ジャニーを車戻す。
C2098  01:58:07.47–01:58:09.47  車それで最後閉めるよ。
H2183  01:58:08.12–01:58:09.56  車それで最後、閉めるよ。
C2099  01:58:09.55–01:58:11.87  閉めていいよ閉めていいよ閉めて閉めて閉めて閉めて。
H2184  01:58:09.80–01:58:10.12  閉めていいよ。
H2185  01:58:10.20–01:58:10.60  閉めていいよ。
H2186  01:58:10.68–01:58:12.04  閉めて、閉めて、閉めて、閉めて。
H2187  01:58:12.52–01:58:13.72  オッケー、オッケー、オッケー。
C2100  01:58:14.68–01:58:15.40  最後じゃないんかい?
H2188  01:58:14.76–01:58:16.04  最後じゃないんかい。
C2101  01:58:25.56–01:58:26.04  閉めました。
H2189  01:58:25.64–01:58:26.44  閉めました。
C2102  01:58:26.20–01:58:26.36  サ
H2190  01:58:27.16–01:58:27.32  この
H2191  01:58:31.56–01:58:32.12  ここ行くね。
C2103  01:58:32.04–01:58:33.32  イレン、もう来た?
H2192  01:58:32.20–01:58:33.72  サイレンもう来た?
C2104  01:58:34.04–01:58:36.20  ごめん、南側からパトリック。
H2193  01:58:34.84–01:58:36.52  南側から引かれるの気をつけて。
C2105  01:58:36.44–01:58:36.92  1台だけ。
H2194  01:58:36.60–01:58:37.56  1台だけ。
C2106  01:58:38.52–01:58:39.48  ユニオン地下入ります。
H2195  01:58:38.76–01:58:39.72  ユニオン地下入り。
C2107  01:58:39.48–01:58:40.84  いや、北上してった。
H2196  01:58:39.80–01:58:41.00  いや、北上してった。
C2108  01:58:40.84–01:58:42.28  ケツにほぼくっつけてんな。
H2197  01:58:41.08–01:58:42.60  ケツにほぼくっつけてんな。
C2109  01:58:42.44–01:58:43.08  取ってきた?
H2198  01:58:42.84–01:58:43.24  できた?
C2110  01:58:43.08–01:58:45.88  北から、北から下に下ってくるよ。
H2199  01:58:43.32–01:58:44.20  北から。
H2200  01:58:44.44–01:58:46.44  北から下に下ってくるよ。
C2111  01:58:46.84–01:58:47.32  真ん中。
H2201  01:58:47.08–01:58:48.36  真ん中、メイン通り。
C2112  01:58:47.64–01:58:48.20  メイン通り。
H2202  01:58:48.92–01:58:49.48  大丈夫?
C2113  01:58:49.48–01:58:49.96  ここだな。
H2203  01:58:49.56–01:58:50.60  ここだな。
C2114  01:58:53.40–01:58:54.60  キャッター前一台通った。
H2204  01:58:53.56–01:58:54.76  キャッター前1台通った。
C2115  01:58:54.60–01:58:57.00  ああ、トラックどかされた、トラックどかされた。
H2205  01:58:54.84–01:58:57.16  ああ、トラックどかされた、トラック流された。
H2206  01:58:57.24–01:58:59.00  あ、多分トラックすぐどかしてくると思うよ。
C2116  01:58:57.32–01:58:58.84  多分トラックすぐどかしてくると思うよ。
C2117  01:58:59.24–01:59:01.48  トラックどかされてるからね、完全に。
```

#### T01:59

```text
H2207  01:59:01.16–01:59:01.56  完全に。
C2118  01:59:01.88–01:59:02.52  オッケー。
H2208  01:59:02.19–01:59:05.95  オッケー、これガレージ入ってくるよ
C2119  01:59:04.52–01:59:05.56  最後これガレージ入ってくるよ。
C2120  01:59:06.92–01:59:07.08  はい。
C2121  01:59:08.92–01:59:09.32  おい。
H2209  01:59:09.15–01:59:09.39  おい
C2122  01:59:15.00–01:59:15.96  正面一台ついた。
H2210  01:59:15.15–01:59:16.19  正面1台追加
C2123  01:59:17.24–01:59:18.84  ヘリいる、西とヘリいる。
H2211  01:59:17.55–01:59:19.07  ヘリいる西塔ヘリいる
C2124  01:59:20.86–01:59:21.82  あっ境目
H2212  01:59:21.47–01:59:22.11  境目
C2125  01:59:24.30–01:59:25.26  それピンクじゃない?
H2213  01:59:24.51–01:59:25.79  これピンクじゃない?
C2126  01:59:26.06–01:59:28.30  メイズのとこもヘリ1台2台いる
H2214  01:59:26.27–01:59:28.51  レイズんとこもヘリ1台2台いる
H2215  01:59:29.15–01:59:29.87  真上ね。
C2127  01:59:29.98–01:59:31.02  あっメイズの真上か
H2216  01:59:30.03–01:59:31.55  あ、メイクが真上か。
C2128  01:59:34.38–01:59:35.42  ちょっとよけてみる
H2217  01:59:34.72–01:59:36.08  ちょっと避けてみる。
C2129  01:59:40.46–01:59:42.46  ガレージ前まだ警察見えてはない
H2218  01:59:40.72–01:59:43.04  ガレージ前まだ警察見えてはない。
C2130  01:59:43.98–01:59:45.74  ヘリ3台見える
H2219  01:59:44.16–01:59:46.16  ヘリ3台見える。
C2131  01:59:47.02–01:59:49.98  ヘリ3台でおかえり真上にヘリいるヘリブレーキ
H2220  01:59:47.44–01:59:48.08  ヘリ3台
H2221  01:59:48.88–01:59:49.36  にヘリいる
C2132  01:59:50.46–01:59:54.62  を取られないようにちょっとサメクリスお互いの上見よう一瞬聞いて?
H2222  01:59:50.56–01:59:51.76  上取られないようにちょっと。
H2223  01:59:51.84–01:59:53.60  フリッツお互いの上見よう。
H2224  01:59:54.00–01:59:54.80  一緒に聞いて。
C2133  01:59:54.86–02:00:00.38  あのパトが固まって止まってるから、この後ライン合わせて一気に来るっぽい。
H2225  01:59:54.96–01:59:55.84  あのパトが
H2226  01:59:56.48–02:00:00.64  固まって止まってるから、この後ライン合わせて一気に来るっぽい。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 02:00–02:10

[02:00](#t0200) · [02:01](#t0201) · [02:02](#t0202) · [02:03](#t0203) · [02:04](#t0204) · [02:05](#t0205) · [02:06](#t0206) · [02:07](#t0207) · [02:08](#t0208) · [02:09](#t0209)

#### T02:00

```text
C2134  02:00:01.02–02:00:03.02  もう4545台ぐらい固まってる。
H2227  02:00:01.12–02:00:01.44  もうよ
H2228  02:00:02.08–02:00:03.84  4、5台ぐらい固まってる今。
C2135  02:00:03.02–02:00:03.26  今。
C2136  02:00:03.99–02:00:05.82  もう2人できたらかけつグレとか投げるよ。
H2229  02:00:04.16–02:00:07.60  そのぐらいできたらか月グレとか投げるよう準備しててもいいかも先に。
C2137  02:00:05.82–02:00:06.62  準備しててもいいかも。
C2138  02:00:06.62–02:00:07.02  先に。
C2139  02:00:07.66–02:00:10.37  水辺ヘリ最初のアクションにグレ合わせたい。
H2230  02:00:07.92–02:00:09.04  水上ヘリ。
H2231  02:00:09.20–02:00:11.60  最初のアクションにグレ合わせたいか月側の。
C2140  02:00:10.46–02:00:11.02  かけつ側の。
C2141  02:00:13.18–02:00:14.86  パトが同じ場所に今9台集まってる。
H2232  02:00:13.20–02:00:14.88  パトカー同じ場所に今9台集まってる。
C2142  02:00:14.86–02:00:15.58  誰グレ投げる?
H2233  02:00:14.96–02:00:18.00  ラでグレ投げるかガレージ側1ヶ月か月ヶ月。
C2143  02:00:15.58–02:00:20.46  ガレージ側かけつかけつかけつオッケーオッケーオッケーカバーするね。
H2234  02:00:18.08–02:00:19.28  オッケー、オッケー、オッケー。
H2235  02:00:19.84–02:00:21.04  カバーするね。
C2144  02:00:24.96–02:00:27.84  パトー10台くらい一気に来るね、これ多分。
H2236  02:00:25.20–02:00:25.36  あと
H2237  02:00:26.32–02:00:28.32  10台くらい一気に来るね、これ多分。
H2238  02:00:28.40–02:00:30.48  あいつここの車線が一番強いな。
C2145  02:00:28.56–02:00:30.24  ここの車線が一番強いな。
C2146  02:00:30.40–02:00:31.76  あんま左までのぞくと。
H2239  02:00:30.56–02:00:31.84  あんま左まで覗くと。
C2147  02:00:32.16–02:00:34.40  パトカー下ろされたら教えて。
H2240  02:00:33.37–02:00:34.81  下ろされたら教えて。
C2148  02:00:34.88–02:00:35.12  はい。
H2241  02:00:35.13–02:00:38.25  はい、これ扉開けても大丈夫にしといてよバイク。
C2149  02:00:36.24–02:00:37.93  それにこれ扉開けても大丈夫にしちゃったよ、
C2150  02:00:37.93–02:00:38.16  バイク。
C2151  02:00:38.16–02:00:39.36  あと僕らにヘリブレ来るのに。
H2242  02:00:38.33–02:00:40.25  あと僕らにヘリブレ来るから教えて。
C2152  02:00:40.48–02:00:40.80  OK。
H2243  02:00:40.57–02:00:40.81  ok
C2153  02:00:43.60–02:00:47.36  で、北側のパトカーやばい、10台くらい。
H2244  02:00:43.85–02:00:47.93  狙いに来てるこれ北側のパトカーやばい、10台ぐらい。
C2154  02:00:51.52–02:00:52.64  そこにグレって投げれない。
H2245  02:00:51.77–02:00:52.73  そこにグレって投げればいい
C2155  02:00:52.64–02:00:53.68  10台もった、6台。
H2246  02:00:53.45–02:00:54.25  6台。
C2156  02:00:55.76–02:00:55.84  何?
H2247  02:00:55.85–02:00:56.33  何?
C2157  02:00:56.80–02:00:58.32  そこにさ、グレは届かない?
H2248  02:00:56.97–02:00:58.65  そこにさ、グレは届かない?
C2158  02:00:58.56–02:00:59.44  その大量の。
H2249  02:00:58.73–02:01:00.17  その大量のパソコン。
C2159  02:00:59.44–02:01:00.16  絶対届かないね。
```

#### T02:01

```text
C2160  02:01:00.72–02:01:00.96  まだ。
H2250  02:01:00.82–02:01:01.78  まだ絶対届かない。
C2161  02:01:00.96–02:01:01.68  絶対届かない。
C2162  02:01:01.68–02:01:02.40  全然届かない。
H2251  02:01:01.86–02:01:02.58  全然届かない。
C2163  02:01:02.40–02:01:02.88  やばい。
H2252  02:01:02.66–02:01:03.30  やばい。
C2164  02:01:03.52–02:01:04.48  ちょっと離れた位置で。
H2253  02:01:03.78–02:01:05.14  ちょっと離れた位置で。
C2165  02:01:05.20–02:01:05.44  今
H2254  02:01:05.70–02:01:07.14  人ヘリ2体ね。
C2166  02:01:07.60–02:01:08.96  どっちもファッサンから。
H2255  02:01:07.62–02:01:08.58  今どっちもハッサンから
C2167  02:01:08.96–02:01:09.76  あれ、スモーク来た。
H2256  02:01:09.38–02:01:12.26  スモ来た、あれ、スモ来た、あれハサやばかったなあれ。
C2168  02:01:09.76–02:01:10.56  相手スモーク来た。
C2169  02:01:10.56–02:01:11.60  ファッサンやばかったね。
C2170  02:01:12.56–02:01:13.04  ファイトになる。
C2171  02:01:13.04–02:01:14.40  打ち込みするからね。
H2257  02:01:13.86–02:01:14.90  打ち込みするからね。
C2172  02:01:14.72–02:01:16.64  やべ、セリの誤射声、これ。
H2258  02:01:14.98–02:01:17.06  やべえ、シェリーの誤射怖えこれ。
C2173  02:01:16.96–02:01:17.76  手ぶり出ちゃったわ。
C2174  02:01:17.76–02:01:19.44  ヘリから一人くらい落ちた。
H2259  02:01:18.02–02:01:19.62  ヘリから1人くらい落ちた。
C2175  02:01:19.60–02:01:20.64  ヘリから一人落ちてるわ。
H2260  02:01:19.70–02:01:21.30  ヘリから1人落ちてるわ。
C2176  02:01:21.36–02:01:22.00  ナイスナイス。
H2261  02:01:21.46–02:01:22.50  ナイスナイス。
C2177  02:01:22.56–02:01:23.20  ファッサンやばかった。
C2178  02:01:23.20–02:01:23.76  打ち込みするから。
C2179  02:01:26.24–02:01:27.12  セリス。
H2262  02:01:27.06–02:01:28.02  1個投げちゃった。
H2263  02:01:29.05–02:01:29.93  オッケー、オッケー。
C2180  02:01:30.38–02:01:32.14  ヘリ煙出してる。
H2264  02:01:30.57–02:01:32.65  ヘリ煙出して行ってる。
C2181  02:01:33.18–02:01:34.77  来るよ、ガレージ来るよ、ガレージ来るよ。
H2265  02:01:33.29–02:01:34.97  来るよ、ガレージ作るよ、ガレージ作るよ。
C2182  02:01:34.77–02:01:35.74  オッケー、グレー用意する。
H2266  02:01:35.05–02:01:36.33  オッケー、グレイ用意する、グレイ。
C2183  02:01:36.38–02:01:37.42  いや、待って、待って、待って、待って、待って、
H2267  02:01:36.41–02:01:37.21  いや、待ってくれて、
C2184  02:01:37.42–02:01:38.62  待って、待って、待って、待って、待って、
H2268  02:01:37.93–02:01:39.05  行く、ガレージ行く、ガレージ行く。
C2185  02:01:38.62–02:01:40.46  待って、待って、待って、待って、待って、
H2269  02:01:39.05–02:01:39.53  行ってる、行ってる
C2186  02:01:40.46–02:01:42.05  待って、待って、待って。
H2270  02:01:40.57–02:01:41.45  投げてる。
H2271  02:01:41.93–02:01:43.45  メイズ上ヘリね。
C2187  02:01:42.05–02:01:43.10  メイズ上ヘリね。
C2188  02:01:44.22–02:01:45.82  いや、左までのみ、出たよ、
H2272  02:01:44.25–02:01:45.53  いや、左まで伸びて
C2189  02:01:47.42–02:01:49.50  これ、ラーカーもうガレ前、アクション確認とか、
H2273  02:01:47.45–02:01:49.69  これ、ラーカーもうガレ前アクション確認まん、
C2190  02:01:49.50–02:01:50.62  これ一個、あの、インピョーいとくよ。
H2274  02:01:49.69–02:01:50.73  これ1個、あのインビ置いとくよ。
C2191  02:01:50.62–02:01:51.10  まだまだまだ。
H2275  02:01:50.81–02:01:51.29  まだまだまだ。
C2192  02:01:51.10–02:01:52.54  いや、ラック、待って、大丈夫。
H2276  02:01:51.37–02:01:52.49  いや、待って大丈夫。
C2193  02:01:52.54–02:01:52.94  待って、危ない。
H2277  02:01:52.57–02:01:52.97  待って、危ない。
H2278  02:01:53.05–02:01:53.29  オッケー。
C2194  02:01:53.18–02:01:53.90  リロードをせずさ。
H2279  02:01:53.61–02:01:54.09  どうせ。
C2195  02:01:53.98–02:01:54.78  一枚、一枚、一枚、
H2280  02:01:54.17–02:01:55.53  待って、1枚待って、1枚。
C2196  02:01:57.18–02:01:57.50  一枚。
C2197  02:01:57.50–02:01:58.86  グレー来てる、気をつけて、グレー来てる、
H2281  02:01:57.77–02:01:59.45  グレイテレビをつけて、グレイ来てる、気をつけて。
C2198  02:01:58.86–02:01:59.26  気をつけて。
```

#### T02:02

```text
C2199  02:02:00.68–02:02:05.16  神田さんこれね、上押さえられてるわあの見られてる下から顔出すと撃たれる
H2282  02:02:00.80–02:02:02.32  上田さん、これね、上押さえられてるわ。
H2283  02:02:02.40–02:02:05.76  あの、の、見られてる、下から顔出すと打たれる。
C2200  02:02:08.44–02:02:11.80  暇だったらこっち来てただグレあったらグレ投げてもいいよ
H2284  02:02:08.64–02:02:10.00  暇だったら、こっち来て。
H2285  02:02:13.12–02:02:14.64  前まだ前いるよ。
C2201  02:02:13.48–02:02:14.04  まだ前いるよ
C2202  02:02:15.24–02:02:16.51  あれスモークで見えない奥くる
C2203  02:02:18.60–02:02:19.63  くるくるくるくる
C2204  02:02:21.16–02:02:22.84  くるよグレくるよジャーニーグレく
H2286  02:02:21.60–02:02:24.96  上来るよ、ジャーニー、くるよ、ジャニーズ下側めっちゃ溜まってるよ。
C2205  02:02:23.96–02:02:24.36  るよ
C2206  02:02:27.48–02:02:29.24  ジャーニーグ
C2207  02:02:31.16–02:02:31.88  レ強っ!
C2208  02:02:46.66–02:02:53.06  警察めっちゃいる123456799人ぐらいいる10人ぐらいいる
H2287  02:02:48.53–02:02:49.97  123456の
H2288  02:02:51.33–02:02:53.73  9人ぐらいいる、10人ぐらいいる。
C2209  02:02:54.18–02:02:56.34  10人ぐらい入ってるよカレージ。
H2289  02:02:54.37–02:02:56.61  10人ぐらい入ってるよ、ガレージ。
```

#### T02:03

```text
C2210  02:03:07.74–02:03:10.70  5億人いる5億人いるマジで10人ぐらいいる
H2290  02:03:07.94–02:03:10.74  5億人いる5億人いるマジで10人ぐらいいる
C2211  02:03:12.54–02:03:14.54  ドカラッシュ来るドカラッシュ
H2291  02:03:12.82–02:03:14.90  ドカラッシュしてるドカラッシュ!
C2212  02:03:18.78–02:03:19.58  もう一台いってる
C2213  02:03:22.22–02:03:27.58  やめそうだめやちゃんめやちゃんいつもどんどん潰れそうなんだけど
H2292  02:03:26.02–02:03:27.78  いつもど潰れそうなんだけど。
C2214  02:03:30.30–02:03:31.58  めちゃくちゃいってる
H2293  02:03:30.65–02:03:32.17  めちゃくちゃ行ってる!
C2215  02:03:34.14–02:03:36.86  これ無理じゃないこれこれ
H2294  02:03:34.41–02:03:36.09  これ無理じゃないこれまこれ
C2216  02:03:38.14–02:03:41.30  無理やねこれここ金庫全部やった?
H2295  02:03:38.41–02:03:40.01  無理やねこれ、ここ。
H2296  02:03:40.65–02:03:41.53  金庫全部やった?
C2217  02:03:41.46–02:03:46.74  グレー絶対あれよけるんだよ確かに、あのグレーの量は無理かも
H2297  02:03:41.61–02:03:43.05  あのグレ絶対あれよけれど
H2298  02:03:44.49–02:03:47.21  確かにあのグレの量は無理かも。
C2218  02:03:52.02–02:03:54.02  セリーのとこグレー2個ぐらい飛んできてたよ
H2299  02:03:52.25–02:03:54.41  セリーのとこ、グレ2個ぐらい飛んできてよ。
C2219  02:03:55.86–02:03:58.18  2個でたまるもんかもねもっと来てた?
H2300  02:03:56.01–02:03:57.61  2個で溜まるもんか俺。
H2301  02:03:57.69–02:03:58.73  もっと来てた?
H2302  02:03:58.89–02:04:00.81  わかんない、もっと来てたかも。
C2220  02:03:59.14–02:04:00.34  もっと来てたかも
```

#### T02:04

```text
C2221  02:04:06.98–02:04:08.26  パルさん生きてますか?
H2303  02:04:07.22–02:04:08.74  カルさん生きてますか?
C2222  02:04:08.66–02:04:12.90  パルさん生きてますよ外で戦うしかないんじゃねこれ?
H2304  02:04:08.90–02:04:09.70  カルさん生きてますよ
H2305  02:04:10.74–02:04:13.30  外で戦うしかないんじゃね、これ。
C2223  02:04:14.50–02:04:18.10  これガレージ無理やねんやばいサイレンの音えぐい
H2306  02:04:14.58–02:04:16.34  これガレージ無理やねん。
H2307  02:04:16.66–02:04:18.74  やばい、サイレンの音えぐい。
C2224  02:04:18.58–02:04:23.86  分かる警察が全員2個ずつグレー持ってたら普通にもう無理だ絶対しかも
H2308  02:04:19.38–02:04:22.98  高卒が全員2個ずつグレ持ってたら、普通にもう無理だ、
H2309  02:04:22.98–02:04:23.54  絶対。
H2310  02:04:23.62–02:04:25.78  しかもれ、レインブレインっていうのがやばいわ。
C2225  02:04:24.10–02:04:27.30  レインブレインっていうのがやばいわマジでガレージはもう捨ててこれ
H2311  02:04:26.02–02:04:27.70  ガレージはもう押しててこれ。
C2226  02:04:28.02–02:04:34.98  マジウケんなマジウケんな北側でね誤送されてる北側北の道路71747
H2312  02:04:28.18–02:04:30.10  マジ受けんのマジ受けんの?
H2313  02:04:30.84–02:04:34.36  北側でね、護送されてる北側、北の道路717
H2314  02:04:34.36–02:04:58.68  4。
C2227  02:04:37.30–02:04:37.94  今回これ
C2228  02:04:39.06–02:04:43.06  いけすよレインここめっちゃいるレインブレ
C2229  02:04:43.70–02:04:46.34  インやばいやめっちゃいるめっちゃいるめっちゃいるめっちゃいるめっちゃいる
C2230  02:04:46.50–02:04:47.78  あの誤送します
C2231  02:04:50.86–02:04:52.06  下200なんだけどマジで
C2232  02:04:57.98–02:05:03.98  グレーありすぎ引退だわ引退もハハハグレーの音してたらめっちゃ来てたグレー
```

#### T02:05

```text
H2315  02:05:00.10–02:05:01.54  引退だよ引退も。
H2316  02:05:02.02–02:05:04.34  レグレの音してたなめっちゃ来てたそれ。
C2233  02:05:04.38–02:05:06.46  えっもう何か10個ぐらい飛んできてるかもしれない
H2317  02:05:04.42–02:05:07.06  え、もうなんか10個ぐらい飛んできてるかもしれない。
C2234  02:05:07.66–02:05:09.66  グレー10個飛んできてるかも
H2318  02:05:07.78–02:05:09.94  無理10個飛んでるんだこの人数差は
C2235  02:05:10.70–02:05:16.06  まあ外で倒すしかないこれ外じゃないと無理かもねねえ
H2319  02:05:10.82–02:05:12.18  ま外で倒すしかない。
H2320  02:05:12.66–02:05:15.54  いや、これ外じゃないと無理かもね
C2236  02:05:17.42–02:05:20.86  プールの中知らないと外が先に潰されてからのああ
H2321  02:05:17.62–02:05:21.54  プールなんか知らないと外が先に潰されてからのちょっとむずいね
C2237  02:05:21.90–02:05:22.38  なるほど
C2238  02:05:24.30–02:05:29.74  何かまあでも多分ねガレージいやどうなんだろういやガレージ中は無理だ
H2322  02:05:24.42–02:05:27.62  なんかまあでも多分ねこガレどうなんだろう。
H2323  02:05:28.22–02:05:29.98  いや、ガレージ中は無理だ。
H2324  02:05:32.78–02:05:33.58  とんでもないの来たら
C2239  02:05:34.06–02:05:39.90  えっめっちゃ来てたと思うでジャニーどっちもね誘爆して死んだ多分うん
H2325  02:05:34.54–02:05:35.82  めっちゃ来てたと思う。
H2326  02:05:35.90–02:05:39.66  で、ジャーニー、どっちもね、あの、誘爆して死んだ、
H2327  02:05:39.66–02:05:40.38  多分。
C2240  02:05:41.42–02:05:42.70  誘爆する
H2328  02:05:42.06–02:05:43.26  うん、誘爆する。
C2241  02:05:43.82–02:05:49.10  ジャニーバイクで1回無敵判定で消えるから狙ってもよかったか
H2329  02:05:48.14–02:05:54.38  狙っても良かったか、8人ぐらい投げてきたもしかして16個ぐらい投げてきた
C2242  02:05:51.74–02:05:54.22  8人ぐらい投げてきたもしかして16個ぐらい投げてきた?
C2243  02:05:55.86–02:06:01.62  何個ぐらい来たんだろうなまあ55まあ44は来てそうだった
H2330  02:05:56.14–02:05:57.50  何個ぐらい来たんだろうな。
H2331  02:05:59.72–02:06:03.72  まあ4、4は来てそうでだったとかも55なってはいたね。
```

#### T02:06

```text
C2244  02:06:02.02–02:06:04.98  とかもう55なってはいたねうんやばいね
H2332  02:06:03.80–02:06:04.04  うん
H2333  02:06:04.68–02:06:05.32  やばいね
C2245  02:06:05.70–02:06:10.50  やばいねガレージの人たちかわいそうなぐらいの音してたね
H2334  02:06:06.28–02:06:09.56  なんかガレージの人たちかわいそうなぐらいの音してたね
H2335  02:06:11.16–02:06:13.00  車が簡単にどかせんの
C2246  02:06:15.46–02:06:17.70  お願いしますもっと積めばよかった
H2336  02:06:15.72–02:06:16.60  お願いします。
H2337  02:06:16.68–02:06:17.80  もっと積めばよかった
C2247  02:06:19.30–02:06:20.42  はい俺先がもうしょう
H2338  02:06:19.40–02:06:20.52  はい、俺先がもう正面
H2339  02:06:22.36–02:06:22.68  出し出す
C2248  02:06:22.74–02:06:22.82  が
C2249  02:06:23.94–02:06:26.90  ないですあっ大丈夫大丈夫
H2340  02:06:24.20–02:06:25.24  ナイストライミーだって
H2341  02:06:26.12–02:06:27.00  あ、大丈夫大丈夫
C2250  02:06:27.30–02:06:33.36  大きい出せるやつ了解了解ああ警察限定であれがある一気護送が
H2342  02:06:27.72–02:06:29.32  出せるやつです了解了解。
H2343  02:06:29.98–02:06:32.46  今は警察限定であれがある。
H2344  02:06:32.54–02:06:33.74  あの、一気護送が
C2251  02:06:34.64–02:06:42.16  パラシュート降りてたもうねいやうちガレージはギブだと思ってますこれ正直あかんかった
H2345  02:06:35.58–02:06:36.94  パラシュート降りてたもうね
H2346  02:06:37.74–02:06:40.54  いや、うちガレージは義務だと思ってます、
H2347  02:06:40.54–02:06:42.14  これ正直あかんかって
C2252  02:06:42.56–02:06:49.20  警察のなだれ込む量がやばかったそもそも生きてる警察が10人ぐらいはガレージに来てた
H2348  02:06:42.86–02:06:45.02  警察のなだれ込む量がやばかった。
H2349  02:06:45.10–02:06:49.42  そもそも生きてる警察が10人ぐらいはガレージに来てた
C2253  02:06:49.92–02:06:52.32  ドドドドドみたいな感じでだから
H2350  02:06:50.30–02:06:52.54  ドドドドドみたいな感じでだから
C2254  02:06:53.04–02:07:00.00  時間稼ぐとか無理かも確かに結構何かもっと他のことした方がいいのかもしれない
H2351  02:06:53.26–02:06:54.78  時間稼ぐとか無理かも。
H2352  02:06:55.10–02:06:55.98  確かに結構
H2353  02:06:56.62–02:07:00.14  なんかもっと他のことした方がいいのかもしれない。
```

#### T02:07

```text
C2255  02:07:03.64–02:07:04.68  どうすればいいんだろうな、それ。
H2354  02:07:03.75–02:07:05.03  どうすればいいんだろうなそれ。
C2256  02:07:06.04–02:07:09.72  この金持ち一直線特攻をどっかで止めないと。
H2355  02:07:06.15–02:07:10.23  この金持ち一直線特攻をどっかで止めないと。
C2257  02:07:10.28–02:07:10.68  うん。
C2258  02:07:11.16–02:07:11.96  セリーもらい。
C2259  02:07:13.32–02:07:13.88  ええ。
C2260  02:07:14.36–02:07:15.64  絶対に逃がさない。
H2356  02:07:14.63–02:07:20.15  絶対に逃がさないでもな、外で厳しいな外で勝てんのかと言われると
C2261  02:07:15.72–02:07:16.76  でもな、外で。
C2262  02:07:17.16–02:07:17.96  厳しいな。
C2263  02:07:17.96–02:07:19.88  外で勝てんのかと言われると。
C2264  02:07:20.44–02:07:21.08  これ、水バンク。
C2265  02:07:23.08–02:07:23.48  うん。
H2357  02:07:25.35–02:07:25.91  お邪魔します
C2266  02:07:26.84–02:07:27.72  屋上の。
C2267  02:07:27.88–02:07:29.24  屋上どうだったんだろう。
H2358  02:07:30.07–02:07:32.55  けど確かに現場と同じ声なのやばい、ここ。
C2268  02:07:30.12–02:07:32.28  確かに、現場と同じ声なの、やばい、ここ。
C2269  02:07:33.74–02:07:36.14  なんで柴チャンネルさんはなんかやばいの?
H2359  02:07:33.84–02:07:36.72  なんでしばチャンネルさんはなんかやばいの?
H2360  02:07:37.36–02:07:40.16  いや、屋上のバケまだ切られてない。
C2270  02:07:38.54–02:07:39.82  罰金まだ切られてない。
C2271  02:07:40.62–02:07:41.02  たぶん。
H2361  02:07:40.80–02:07:41.92  多分舞台はどうなって
C2272  02:07:42.94–02:07:44.78  屋上はどうなってたんだろう?
H2362  02:07:44.00–02:07:45.68  はどうなってたんだろうわかんないので。
C2273  02:07:44.78–02:07:45.26  わかんない。
C2274  02:07:45.58–02:07:47.66  罰金切られてない方いらっしゃいますか?
H2363  02:07:45.84–02:07:47.76  バキン切られてない方いらっしゃいますか?
C2275  02:07:47.66–02:07:49.42  たぶん、たぶん切られてないと思います。
H2364  02:07:47.92–02:07:50.00  多分多分切られてないと思います。
C2276  02:07:50.46–02:07:51.82  たぶん僕も切られてないと思います。
H2365  02:07:50.48–02:07:52.00  じゃあもう僕も切られてないと思います
C2277  02:07:52.78–02:07:53.50  チェックします。
C2278  02:07:55.42–02:07:57.10  えっと、リモネ先生、
C2279  02:07:59.57–02:08:01.10  ウルハちゃん。
```

#### T02:08

```text
H2366  02:08:00.56–02:08:01.36  ウルハちゃん。
C2280  02:08:01.34–02:08:01.98  はいはいはい。
H2367  02:08:01.44–02:08:02.08  はいはいはい。
H2368  02:08:02.66–02:08:03.78  りけさん、ウーアちゃん切った?
C2281  02:08:04.46–02:08:05.10  ちょっと待ってね。
H2369  02:08:04.58–02:08:05.70  ちょっと待ってね。
H2370  02:08:06.02–02:08:07.30  切ってないなら切るよ。
C2282  02:08:06.42–02:08:07.94  切っていいよ。
H2371  02:08:07.38–02:08:08.42  切っていいよ。
C2283  02:08:09.06–02:08:12.90  すんごいハキハキしてていいねやっぱメアタンは。
H2372  02:08:09.22–02:08:11.54  すんごいハキハキしてていいね、やっぱメアタムは。
C2284  02:08:13.38–02:08:14.02  ありがとう。
H2373  02:08:13.70–02:08:14.02  ありがとう
H2374  02:08:15.54–02:08:15.62  ございます
C2285  02:08:18.10–02:08:20.42  お前何やってんだ?
C2286  02:08:22.02–02:08:24.26  お前何やってんだよこんなところで。
H2375  02:08:22.34–02:08:24.50  お前何やってんだよこんなところで。
C2287  02:08:27.94–02:08:30.66  警察にお前と会いたかったからだよこの先頭で。
H2376  02:08:28.18–02:08:30.90  警察にお前と会いたかったからだよこの戦闘で
C2288  02:08:32.50–02:08:34.26  いやでも接敵できなかったなもっと。
H2377  02:08:33.22–02:08:34.34  敵できなかったなもっと。
C2289  02:08:34.42–02:08:35.94  いやちょっと会えなかったな。
H2378  02:08:34.68–02:08:36.04  いや、ちょっと会えなかったな。
C2290  02:08:36.02–02:08:37.54  会いたかったなちょっとガレージも。
H2379  02:08:36.20–02:08:37.56  会いたかったな、ちょっとガレージ
C2291  02:08:38.26–02:08:38.82  ガレージも。
H2380  02:08:38.36–02:08:40.60  ガレージ次こそ来てくれよな。
C2292  02:08:39.16–02:08:40.28  次こそ来てくれよな。
H2381  02:08:40.84–02:08:41.56  行きますね。
C2293  02:08:41.56–02:08:42.68  絶対待ってるぞ、お前。
H2382  02:08:41.80–02:08:42.76  絶対待ってるぞ、お前
C2294  02:08:44.28–02:08:45.64  絶対会いたいよ、お前に。
H2383  02:08:44.44–02:08:45.80  絶対会いたいよ、お前に。
C2295  02:08:46.28–02:08:47.48  会いに行きますわ、ちょっと。
H2384  02:08:47.32–02:08:50.20  ちょっと会いに来てよこれ絶対行きますから、
C2296  02:08:47.80–02:08:48.60  会いに来てよ。
C2297  02:08:48.92–02:08:50.44  俺絶対行きますから、ほんとに。
H2385  02:08:50.20–02:08:50.36  本当に
C2298  02:08:51.64–02:08:53.00  え、結構活躍はしてますか?
H2386  02:08:51.88–02:08:53.16  結構活躍してますか?
C2299  02:08:53.00–02:08:53.24  もう。
H2387  02:08:53.24–02:08:53.40  もう
C2300  02:08:53.80–02:08:56.04  いや、まあ、活躍してる風。
H2388  02:08:54.04–02:08:55.56  やっぱ活躍呼んだ?
H2389  02:08:55.64–02:08:56.68  してる風してる
H2390  02:08:57.56–02:08:58.60  んだよ。
H2391  02:08:58.68–02:08:59.40  ありがとう。
C2301  02:08:59.96–02:09:01.40  してる風って言いふらして、
```

#### T02:09

```text
H2392  02:09:00.12–02:09:01.56  してる風って言いふらして
C2302  02:09:02.44–02:09:04.28  昇格しようとしてるかも。
H2393  02:09:02.44–02:09:02.60  ね
H2394  02:09:03.24–02:09:04.20  昇格しようとしてるかもしれない。
C2303  02:09:04.52–02:09:07.24  皆さん、さっき死んでもらうのやめてくんないですか?
H2395  02:09:04.72–02:09:05.44  レアサンス、
H2396  02:09:06.08–02:09:07.84  さっきに死んでもらうのやめてくんないですか?
H2397  02:09:08.16–02:09:09.12  ベースバンクどこ守ってるの?
H2398  02:09:09.20–02:09:11.76  さっきで死んで、さっきの死んで叫ぶのやめなきゃ
C2304  02:09:13.30–02:09:14.18  やばすぎる、普通に。
H2399  02:09:13.44–02:09:14.80  やばすぎる、ついに。
C2305  02:09:14.18–02:09:19.30  喉からグレ飛んでくるみたいな。
C2306  02:09:19.30–02:09:19.46  だ
C2307  02:09:20.82–02:09:22.58  るすぎる。
C2308  02:09:23.30–02:09:24.58  だるすぎる。
C2309  02:09:24.66–02:09:25.46  だるすぎる。
H2400  02:09:25.60–02:09:28.48  お前それメイズですよね。
C2310  02:09:25.78–02:09:26.90  メイズですよね。
C2311  02:09:29.06–02:09:29.22  メ
H2401  02:09:33.36–02:09:34.32  やばいよね。
C2312  02:09:35.22–02:09:35.30  イ
C2313  02:09:38.02–02:09:39.06  ズなんです
C2314  02:09:41.78–02:09:41.94  よ。
C2315  02:09:43.40–02:09:50.20  まああの人数来るってことは多分屋上ほぼ無視で多分ガレージに来たんだろうなほぼ
H2402  02:09:43.52–02:09:46.80  まあ、あの人数来るってことは、多分屋上ほぼ無視で、
H2403  02:09:46.80–02:09:47.20  多分
H2404  02:09:47.84–02:09:48.32  ガレージ
H2405  02:09:48.96–02:09:50.64  に来たんだろうな、ほぼ。
C2316  02:09:51.00–02:09:57.56  うるさい中で志野さんを一生懸命呼んで胸元に呼んだ瞬間に暴れろ
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 02:10–02:20

[02:10](#t0210) · [02:11](#t0211) · [02:12](#t0212) · [02:13](#t0213) · [02:14](#t0214) · [02:15](#t0215) · [02:16](#t0216) · [02:17](#t0217) · [02:18](#t0218) · [02:19](#t0219)

#### T02:10

```text
H2406  02:10:02.08–02:10:03.12  一生懸命やってんの。
C2317  02:10:02.52–02:10:03.88  って言ったらあれ?
H2407  02:10:03.94–02:10:04.26  あれ?
C2318  02:10:04.28–02:10:05.48  あれ?
H2408  02:10:05.38–02:10:08.34  あれれ?
C2319  02:10:07.72–02:10:08.28  あれ?
C2320  02:10:08.36–02:10:08.92  あれ?
H2409  02:10:08.42–02:10:10.18  さあ、起こして大丈夫ですかね
C2321  02:10:12.52–02:10:15.88  あっ、馬券切られてますマゼタさんごはんに。
H2410  02:10:12.58–02:10:14.34  あ、浮気切られてます。
C2322  02:10:16.44–02:10:17.64  この子を助けてください。
H2411  02:10:16.66–02:10:17.62  この子を助けてください
C2323  02:10:18.04–02:10:18.28  はい。
C2324  02:10:19.00–02:10:19.96  ゴッドハンド。
H2412  02:10:19.38–02:10:20.58  ゴッドハンド。
C2325  02:10:20.83–02:10:21.72  ナイス。
C2326  02:10:23.48–02:10:23.96  大丈夫かな?
H2413  02:10:23.70–02:10:24.34  大丈夫かな?
C2327  02:10:23.96–02:10:25.16  あれ、動けねえ。
H2414  02:10:24.42–02:10:26.58  あれ、動けねえお願いします。
C2328  02:10:25.47–02:10:26.20  お願いします。
C2329  02:10:26.68–02:10:28.20  俺がプリーズに送ってやろうか、じゃあ。
H2415  02:10:26.90–02:10:28.10  俺がプリズンに送ってやろうか。
H2416  02:10:28.18–02:10:28.50  じゃあ。
C2330  02:10:29.08–02:10:29.96  もう送ります。
H2417  02:10:29.14–02:10:30.02  もう送ります。
C2331  02:10:29.96–02:10:31.32  あら、送られました。
H2418  02:10:30.10–02:10:30.42  あら、
H2419  02:10:31.06–02:10:31.78  送られました。
C2332  02:10:39.40–02:10:41.15  はい、大丈夫です。
C2333  02:10:49.32–02:10:51.00  送ってくださいお願いします。
C2334  02:10:51.00–02:10:51.16  はい。
```

#### T02:11

```text
C2335  02:11:00.68–02:11:02.20  これどうすんだろうな
H2420  02:11:00.91–02:11:02.03  これどうすんだろうな
C2336  02:11:03.32–02:11:06.12  何かかなえさんがかわいそうになってきた。
H2421  02:11:04.51–02:11:06.43  かなえさんがかわいそうになってきた。
C2337  02:11:06.28–02:11:07.08  昨日めっちゃ
H2422  02:11:06.51–02:11:07.31  昨日、めっちゃ
C2338  02:11:08.60–02:11:10.52  朝まで考えて
H2423  02:11:08.75–02:11:10.59  朝まで考えて
C2339  02:11:12.36–02:11:13.88  2分ぐらいなんじゃね、リアル。
H2424  02:11:12.59–02:11:14.51  2分ぐらいなんじゃねでやる。
C2340  02:11:18.12–02:11:19.72  これどうしたら勝てんのセリー?
H2425  02:11:18.19–02:11:19.79  これどうしたら勝てんのセリー
C2341  02:11:21.54–02:11:22.18  ああ
C2342  02:11:23.94–02:11:26.10  ガレージの中は無理だよね、多分
H2426  02:11:24.19–02:11:26.59  ガレージ中は無理だよね、多分。
C2343  02:11:27.38–02:11:34.10  いや、全然ガレージの中いけるよあれまだ傭兵から言うのって大丈夫?
H2427  02:11:27.55–02:11:28.75  いや、全然。
H2428  02:11:29.39–02:11:30.27  ガレージ中行けるよ。
H2429  02:11:30.35–02:11:31.31  あれ、まだ。
H2430  02:11:31.95–02:11:32.91  傭兵から。
H2431  02:11:33.28–02:11:34.48  言うのって大丈夫?
C2344  02:11:34.66–02:11:38.50  あっえっ大丈夫だと思う、全然警察に聞いたりしてるときあるし
H2432  02:11:34.80–02:11:36.08  あ、え、大丈夫だと思う。
H2433  02:11:36.16–02:11:39.12  全然警察に聞いたりしてる時あるし。
C2345  02:11:39.86–02:11:44.26  普通にうんああもっとすぐ
H2434  02:11:40.08–02:11:40.88  普通に?
H2435  02:11:40.96–02:11:41.68  うん。
H2436  02:11:42.72–02:11:44.64  もっといないと2人降りてます
C2346  02:11:46.18–02:11:51.06  にもう終わった、俺たちは全員捕まって終わってる僕は屋上でまだ戦ってます
H2437  02:11:47.04–02:11:49.36  えいもう終わった俺たちは全員捕まって終わってる
H2438  02:11:50.00–02:11:51.84  僕は屋上でまだ戦ってる大型
C2347  02:11:52.74–02:11:53.94  いや、一個だけかな。
H2439  02:11:52.80–02:11:54.32  いや、1個だけかな。
C2348  02:11:54.26–02:11:54.98  戦い続けて。
H2440  02:11:54.40–02:11:56.40  戦い続けて威嚇したの
C2349  02:11:55.38–02:11:56.10  理学したの。
H2441  02:11:58.16–02:11:59.52  え、そうなの?
C2350  02:11:58.18–02:11:59.06  え、そうなの。
```

#### T02:12

```text
C2351  02:12:02.18–02:12:03.62  ガレージ守れるけどね。
H2442  02:12:02.46–02:12:04.06  ガレージ守れるけどね。
C2352  02:12:04.18–02:12:05.54  え、ガレージ守れんだ。
H2443  02:12:04.22–02:12:05.74  え、ガレージ守れんだ
C2353  02:12:07.86–02:12:08.74  大変だ。
H2444  02:12:08.06–02:12:08.94  大変だ。
C2354  02:12:08.90–02:12:11.46  これグレどうすんの、ガレージ、あの、あの量来たら。
H2445  02:12:09.02–02:12:13.18  これグレどうすんの、ガレージャーのあの量来たらむずかったね。
C2355  02:12:11.94–02:12:13.06  むずかったね。
C2356  02:12:13.14–02:12:15.54  あの量来る前に殺さなきゃいけないのか。
H2446  02:12:13.26–02:12:17.34  あの量来る前に殺さなきゃいけないのか、グレ投げるとこ。
C2357  02:12:15.94–02:12:16.82  グレ投げるとこ。
C2358  02:12:18.26–02:12:19.06  よけないといけないんだ。
H2447  02:12:18.30–02:12:19.26  避けないといけないんだ。
C2359  02:12:19.54–02:12:20.18  あ、三つ。
H2448  02:12:19.66–02:12:20.62  あ、水下がらないといけない
C2360  02:12:20.18–02:12:20.26  え、
H2449  02:12:21.90–02:12:24.54  え、前回もあれで来てたよ。
C2361  02:12:22.18–02:12:23.94  前回も、あれで来てたよ。
H2450  02:12:25.50–02:12:26.14  あ、そうなんだ。
C2362  02:12:25.58–02:12:27.58  そうなんだだから誘
H2451  02:12:26.54–02:12:27.98  だからない部分よな。
H2452  02:12:28.14–02:12:28.46  そうま
C2363  02:12:29.02–02:12:35.18  惑されないように車両はバイク以外ない方がいいかなあはいはいはいはい守る前提で
H2453  02:12:29.26–02:12:32.62  くされないように、車両はバイク以外ない方がいいか。
H2454  02:12:33.32–02:12:37.40  あー、はいはいはい、詰めないでみたいなことね、
C2364  02:12:35.58–02:12:40.22  詰めないでみたいなことねあそこに車をもうかなり誘惑で行った?
H2455  02:12:37.40–02:12:38.76  あそこに車を。
H2456  02:12:39.08–02:12:40.68  もうかなり誘爆で行った?
C2365  02:12:40.78–02:12:41.26  えっとねあ
H2457  02:12:40.84–02:12:41.40  えっとね、
H2458  02:12:42.28–02:12:42.44  ここ
H2459  02:12:43.56–02:12:46.04  ああ、確かに、あ、全員誘爆で行ったのか。
C2366  02:12:43.58–02:12:48.86  あ確かに全員誘惑で行ったのかうちは普通にグレで死んだ多分うちは誘惑で死んだ
H2460  02:12:46.12–02:12:46.44  うちは
H2461  02:12:47.16–02:12:47.80  グレで死んだ。
H2462  02:12:47.96–02:12:49.32  うちは誘爆で死んだ。
C2367  02:12:49.42–02:12:52.94  奥まではグレ届かないんだけど入られたら届くんだよねふん
H2463  02:12:49.64–02:12:53.00  奥まではグレ届かないんだけど、入られたら届くんだよね。
C2368  02:12:55.18–02:12:55.50  あれ
H2464  02:12:55.40–02:12:56.36  あの、
C2369  02:12:56.86–02:12:57.66  イグナス
H2465  02:12:57.16–02:12:57.88  イーグナス
```

#### T02:13

```text
C2370  02:13:00.36–02:13:01.64  だったから打てんかったな。
H2466  02:13:00.44–02:13:01.64  だったから打てんかったな。
H2467  02:13:01.88–02:13:03.00  使いたいんだったら。
H2468  02:13:05.10–02:13:07.10  1台でも結構いけそう。
C2371  02:13:07.64–02:13:11.56  まあ確かにあれなんだったらあれなんだったら1台でいいなってなる。
H2469  02:13:07.74–02:13:11.66  ま、確かに、あれなんだったら、あれなんだったら1台でいいなってなる。
C2372  02:13:11.56–02:13:14.60  多分2台詰めても結局誘爆材料が多くなっちゃうな。
H2470  02:13:11.74–02:13:15.18  多分2台詰めても、結局誘爆材料が多くなっちゃうな。
C2373  02:13:17.32–02:13:18.12  まあもうグレート
H2471  02:13:17.42–02:13:19.58  まあ、もうグレートとかはるさんの上にあの辺に
C2374  02:13:20.12–02:13:23.24  ドックスはジャニー入れないとかあ
H2472  02:13:20.70–02:13:20.94  いたよ
H2473  02:13:22.30–02:13:22.54  とか。
C2375  02:13:25.08–02:13:28.68  あはいはいはいはいあっえっどうなんだろう爆発?
H2474  02:13:25.18–02:13:28.22  ああ、はいはいはいはいえどうなんだろう、
H2475  02:13:28.22–02:13:29.18  爆発。
C2376  02:13:30.36–02:13:35.00  どうなんだ先に割っといたらどうなんだろう先に先に割っといたら確かにどうなんだろう
H2476  02:13:30.46–02:13:32.38  どうなんだ、先に割っといたらどうなんだろう。
H2477  02:13:33.47–02:13:35.63  先に割っといたら、確かにどうなんだろう。
C2377  02:13:35.80–02:13:38.52  でもあれグレーだけだったかしんどかったんでも
H2478  02:13:35.87–02:13:39.15  でも、あれ、グレ、グレーだけだったか、しんどかったんでも。
C2378  02:13:39.64–02:13:39.96  いや
H2479  02:13:39.87–02:13:40.27  いやー
C2379  02:13:41.16–02:13:46.52  人だけだったらまあまああの人だけだったら場所が強かったねこっちの
H2480  02:13:41.31–02:13:41.95  人だけだったら。
H2481  02:13:42.03–02:13:44.75  あ、まあまあ、あの人だけだったら、まあ、
H2482  02:13:44.91–02:13:47.07  場所が強かったな、こっちの。
H2483  02:13:47.55–02:13:50.03  まあ、誘爆がきつかったみたいな感じだ。
C2380  02:13:47.56–02:13:49.48  まあ誘爆がきつかったみたいな感じだ
C2381  02:13:50.12–02:13:54.36  うん言うてスライディングできる場所がないっていうかこけちゃうんですよね
H2484  02:13:50.35–02:13:51.07  うん。
C2382  02:13:54.84–02:13:56.92  うんはいはいはいはい
H2485  02:13:55.95–02:13:57.31  はいはいはいはい。
C2383  02:13:59.16–02:14:02.04  広くしとけばスライディングできるからみたいなことか?
H2486  02:13:59.39–02:14:02.51  広くしとけばスライディングできるからみたいなことか。
```

#### T02:14

```text
C2384  02:14:04.96–02:14:07.36  なんなら相手のスモークがうまかった
H2487  02:14:05.06–02:14:09.14  なんなら相手のスモークがくるタイミングで、
C2385  02:14:08.00–02:14:14.23  タイミングでこっちも確かに相手あれだったね右前にスモーク出して
H2488  02:14:09.14–02:14:10.18  こっちも。
H2489  02:14:10.34–02:14:14.42  確かに相手、あれだったね、右前にスモーク出して、
C2386  02:14:14.64–02:14:20.00  かげつさんのとこから見えなくしてみたいなやってたねこっちも1台
H2490  02:14:14.90–02:14:17.06  かげつさんのとこから見えなくしてみたい
H2491  02:14:17.06–02:14:17.38  な
H2492  02:14:18.02–02:14:18.98  やってたね。
H2493  02:14:19.06–02:14:19.86  こっちに近い
H2494  02:14:20.50–02:14:22.18  その後ろ向きの車で
C2387  02:14:20.72–02:14:23.20  後ろ向きの車でうん
C2388  02:14:24.24–02:14:27.52  集まってる警察を回収しかねえよアタック
H2495  02:14:24.98–02:14:26.90  集まってる警察破壊するしかねえよ
C2389  02:14:28.56–02:14:31.52  すげえ多分すげえ量いるんだよねまあ
H2496  02:14:28.82–02:14:30.66  すげえ、多分すげえ量いるんだよね。
H2497  02:14:31.80–02:14:34.84  まあ、10何人来たかな、多分、えっとね、
C2390  02:14:32.32–02:14:38.12  十何人来たかな多分うちらが死んだ時点で生きてたの10人ぐらいはいたから、
H2498  02:14:35.00–02:14:38.36  うちらが死んだ時点で生きてたの10人ぐらいはいたから、
C2391  02:14:38.12–02:14:42.68  その前に死んでるのが12人14人14人だった
H2499  02:14:38.36–02:14:39.56  その前に死んでるのが
H2500  02:14:40.68–02:14:43.48  12人14人、14人だったもん
C2392  02:14:43.48–02:14:48.19  もう大量に歩いてきてしかも警察突っ込むとうるさすぎて、
H2501  02:14:44.12–02:14:44.20  ね
H2502  02:14:46.28–02:14:48.36  しかも、あの、警察突っ込むとうるさすぎて、
C2393  02:14:48.19–02:14:51.48  こっちで無線できないんだよな確かにな確かに
H2503  02:14:48.36–02:14:49.64  こっちで無線できないんだよな。
H2504  02:14:49.96–02:14:51.88  確かに。
C2394  02:14:53.32–02:14:58.52  ダウンした警察ちょっとうるさめちゃくちゃやばいもん普通にダウンした警
H2505  02:14:56.28–02:14:58.20  めちゃくちゃやばい、もう普通に。
```

#### T02:15

```text
C2395  02:15:00.03–02:15:00.44  察う
H2506  02:15:01.34–02:15:02.14  メアタムの声が
C2396  02:15:01.56–02:15:07.32  るさ目頭の声が心配なんだよな、喉が私?
H2507  02:15:03.34–02:15:06.30  目当たる声が心配なんだよな喉が
C2397  02:15:08.32–02:15:09.28  じゃあ、目頭、目頭。
C2398  02:15:09.84–02:15:13.20  目頭の喉が潰れちゃいそうで、マジで怖い。
H2508  02:15:10.14–02:15:13.42  メアタムの喉が潰れちゃいそうでマジで怖い。
C2399  02:15:13.36–02:15:14.80  まあ、警察からにも聞こえないし。
H2509  02:15:13.50–02:15:15.02  まあ、警察からにも聞こえないしね
C2400  02:15:14.80–02:15:15.44  そうそう。
C2401  02:15:16.40–02:15:18.00  それ、まあ、仕事だしな。
H2510  02:15:16.62–02:15:17.98  それ、まあ、仕事だしな。
C2402  02:15:18.00–02:15:18.88  仕事、仕事。
H2511  02:15:18.22–02:15:19.34  仕事仕事。
C2403  02:15:19.76–02:15:23.20  目頭、実際、あれ、めっちゃ報告、多分通ってたからな。
H2512  02:15:19.98–02:15:23.34  メアタム実際あれめっちゃ報告多分通ってたからな。
H2513  02:15:23.50–02:15:27.66  実際最初に最初に入り口で死んで聞きやすいだろうな聞く側
C2404  02:15:23.76–02:15:26.00  最初に、最初に入り口で死んで。
C2405  02:15:26.00–02:15:27.68  聞きやすいだろうな、聞く側は。
C2406  02:15:28.00–02:15:28.56  確かに。
C2407  02:15:28.88–02:15:31.92  トラックの裏に何人とみたいな感じだったから。
H2514  02:15:29.10–02:15:31.98  トラックの裏に何人とみたいな感じだったから。
C2408  02:15:32.88–02:15:33.76  めっちゃ偉かった。
H2515  02:15:33.11–02:15:33.91  めっちゃ偉かった。
H2516  02:15:33.99–02:15:36.47  ちょっと声が通りすぎて笑ってたもん。
C2409  02:15:34.16–02:15:35.84  声が通り過ぎて笑ってたもん。
C2410  02:15:36.80–02:15:37.76  こいつ、マジで。
H2517  02:15:37.11–02:15:39.75  こいつマジででけえな声って。
C2411  02:15:38.32–02:15:39.04  でけえな、こうやって。
C2412  02:15:41.52–02:15:42.80  思わずえぐい、マイク。
H2518  02:15:41.67–02:15:42.47  思わずえぐい
C2413  02:15:43.60–02:15:44.56  どうなってんの、こいつ。
H2519  02:15:43.67–02:15:44.71  どうなってんの、こいつ。
C2414  02:15:44.56–02:15:46.40  死んでからの仕事量もすごい。
H2520  02:15:44.87–02:15:46.95  死んでからの仕事量もすごい。
H2521  02:15:47.27–02:15:50.95  ねやばい、死後初めて発動する能力なのかもな。
C2415  02:15:47.44–02:15:50.48  やべ、死後初めて発動する能力なのかもな。
C2416  02:15:51.28–02:15:52.40  思考止まるよ、普通に。
H2522  02:15:51.43–02:15:53.03  思考止まるよ、普通に。
C2417  02:15:53.92–02:15:54.96  思考止まる、マジか。
H2523  02:15:54.07–02:15:55.35  思考止まるマジか。
C2418  02:15:55.60–02:15:56.24  確かに。
H2524  02:15:55.99–02:15:56.71  確かに。
C2419  02:15:59.44–02:15:59.76  やばい。
H2525  02:15:59.59–02:16:00.23  やばい。
```

#### T02:16

```text
C2420  02:16:03.36–02:16:04.24  僕らも叫ぼうぜ。
H2526  02:16:03.53–02:16:04.97  僕らも叫ぼうぜ。
C2421  02:16:12.64–02:16:14.08  おっセリーの車に乗るかじゃ
H2527  02:16:12.65–02:16:14.89  お、セリーの車に乗るかじゃあ。
C2422  02:16:17.04–02:16:17.20  うわ
H2528  02:16:17.29–02:16:20.01  うわ、それ4人乗れる?
C2423  02:16:18.64–02:16:20.88  えっそれ4人乗れるそれ4人乗れる
H2529  02:16:20.09–02:16:21.05  それ4人乗れる?
H2530  02:16:21.37–02:16:22.33  4人乗りなんだ。
C2424  02:16:22.00–02:16:22.56  やった
H2531  02:16:22.41–02:16:23.21  やったー
C2425  02:16:24.08–02:16:24.56  あざっす
H2532  02:16:24.17–02:16:24.73  あのっす
C2426  02:16:25.92–02:16:26.88  きたきた
C2427  02:16:28.64–02:16:29.76  熱いしかもピンク色やん
H2533  02:16:28.65–02:16:28.97  暑い。
H2534  02:16:29.05–02:16:30.09  しかもピンク色やん。
C2428  02:16:30.96–02:16:34.64  しかも電気自動車や静かでありがとうございます
H2535  02:16:31.22–02:16:33.06  しかも電気自動車や。
H2536  02:16:33.38–02:16:34.74  静かでありがとうございます
C2429  02:16:37.36–02:16:38.32  メカニック上でいい?
H2537  02:16:37.62–02:16:38.90  カニ肉嬢でいい?
C2430  02:16:39.20–02:16:40.40  うん、愛ですよ
H2538  02:16:39.22–02:16:40.26  うん、あいいですよ
C2431  02:16:42.34–02:16:44.98  あーマジくだらねえ死に方したマジで
H2539  02:16:42.50–02:16:45.54  ああマジくだらねえ死に方したマジで。
C2432  02:16:46.10–02:16:47.22  みんなそうだよ言うて
H2540  02:16:46.34–02:16:47.30  みんなそうだよ、言うて
C2433  02:16:48.90–02:16:51.94  そんなないけど別に今みんな一瞬で死んだんやから
H2541  02:16:49.06–02:16:52.50  そんなないけど別に今みんな一瞬で死んだんやから。
C2434  02:16:52.90–02:16:58.58  いやもうやっぱ集まってる警察を死ぬほど打ち込む大人数死ぬほど打ち込みに行くとか
H2542  02:16:52.98–02:16:56.50  いや、もうやっぱ集まってる警察を死ぬほど打ち込む
H2543  02:16:57.14–02:16:59.54  大人数死ぬほど打ち込みに行くだけでしたもんね、
H2544  02:16:59.54–02:17:01.94  りませんそうそうそうそうそうだからもう
```

#### T02:17

```text
C2435  02:17:00.02–02:17:01.94  そうそうそうそうそうそうだからもう
C2436  02:17:02.26–02:17:06.82  でも1人で行ったら絶対追いかけ回されるから複数人でガーッて行ってそいつらもう打ち
H2545  02:17:02.41–02:17:05.05  でも1人行ったら絶対追いかけ回されるから、
H2546  02:17:05.05–02:17:07.53  複数人でガーって言って、そいつらも打ち込みまくって、
C2437  02:17:06.82–02:17:10.98  込みまくってパンクさせまくるとかやんなきゃダメかないやもう近づいて
H2547  02:17:07.53–02:17:09.53  パンクさせまくるとかやんなきゃだめかな。
H2548  02:17:09.69–02:17:13.29  いや、もう近づいてうんちょっとの近づいて、
C2438  02:17:12.02–02:17:14.18  ちょっと近づいてくれ投げたらマジで
H2549  02:17:13.29–02:17:14.33  クレ投げたらマジで
C2439  02:17:14.80–02:17:17.44  それできたらもう英雄だよねマジで
H2550  02:17:15.37–02:17:17.85  それできたらもう英雄だよね、マジで。
C2440  02:17:17.84–02:17:21.76  マジ英雄っていうかもう理学できますねちょっとあれは出ますいや確かに
H2551  02:17:17.93–02:17:20.25  マジ英雄っていうか、もう威嚇できますね。
H2552  02:17:20.49–02:17:21.21  ありがとうございます。
H2553  02:17:21.29–02:17:22.17  いや、確かに。
H2554  02:17:22.25–02:17:24.17  え、なんかもう変装してもう行こうかな。
C2441  02:17:22.40–02:17:26.96  何かもう変装してもういこうかなもういやうちの次メイズやることあったらもうホントに
H2555  02:17:24.25–02:17:26.89  いや、うちの次メイズやることあったら、もう本当に
C2442  02:17:27.28–02:17:29.52  ガレージの中でグレーよける練習だけするわ
H2556  02:17:27.53–02:17:30.17  ガレージの中でグレイ受ける練習だけするわ。
C2443  02:17:30.40–02:17:36.88  いやでもさ現実的なのその数的によけられるスライディングで数的に分かんない
H2557  02:17:30.49–02:17:32.09  いや、でもさ、現実
H2558  02:17:32.52–02:17:36.20  的なの、その数的によ、その避けられるスライディングで数的にな
C2444  02:17:37.92–02:17:41.68  怪しいね何かどのタイミングでスライディング入れるのかよく分からなかったわ
H2559  02:17:38.92–02:17:41.16  んかどのタイミングでスライディング入れんのかわ、
H2560  02:17:41.16–02:17:41.96  よくわからなかったわ。
C2445  02:17:41.84–02:17:46.64  確かに分からないのはそうグレー投げてんの分かったけどさ何か複数着てる感じあったからさ
H2561  02:17:42.04–02:17:45.08  確かに分からないのは、そう、グレ、グレ投げてんのわかったけどさ、
H2562  02:17:45.08–02:17:46.84  なんか複数来てる感じあったからさ。
C2446  02:17:46.94–02:17:51.90  確かにな、そのボンバーマンみてえにな、全部同じ同時に爆発するわけじゃなくて、
H2563  02:17:47.16–02:17:50.68  確かになそのボンバーマンみてにな、全部
H2564  02:17:50.68–02:17:53.88  同じ同時に化かせるわけじゃなくて、置いた時間で爆発するからなあれ。
C2447  02:17:51.90–02:17:53.42  置いた時間で爆発するからなあれ。
C2448  02:17:53.82–02:17:55.34  それ練習しないとむずそうだな。
H2565  02:17:53.96–02:17:55.96  それ練習しないとむずそうだな。
C2449  02:17:55.82–02:17:56.22  うん。
C2450  02:17:56.94–02:17:59.98  まあ全部のグレーが届かない位置まで一気にスライディングできればいいけど。
H2566  02:17:57.08–02:18:00.52  まあ、全部のグレが届かない位置まで一気にスライディングできればいいけど。
```

#### T02:18

```text
C2451  02:18:01.42–02:18:02.94  そんなわけでもいかずだもんな。
H2567  02:18:01.64–02:18:03.00  そんなわけにもいかずだもんな。
C2452  02:18:05.50–02:18:08.14  いや、むずすぎる。
H2568  02:18:05.83–02:18:10.47  いやあ、むずい、マジでありがとう。
C2453  02:18:08.22–02:18:08.78  ありがとう。
C2454  02:18:09.10–02:18:09.90  マジありがとう。
C2455  02:18:13.65–02:18:14.14  あ、そっか。
H2569  02:18:13.67–02:18:14.79  あ、そっか。
C2456  02:18:14.78–02:18:16.86  うちのパラゴンもインパウンドされてんのかこれ。
H2570  02:18:14.95–02:18:16.87  うちのパラゴンもインバウンドされてんのか、
C2457  02:18:16.86–02:18:17.98  ありがとうございます。
H2571  02:18:16.87–02:18:17.19  これ。
C2458  02:18:19.24–02:18:20.04  ありがとうござ
C2459  02:18:21.72–02:18:21.80  いました。
H2572  02:18:21.75–02:18:22.39  ありがとうございました。
C2460  02:18:22.36–02:18:23.08  またお願いします。
H2573  02:18:22.47–02:18:23.19  またお願いします。
C2461  02:18:23.08–02:18:24.36  ありがとう
H2574  02:18:23.43–02:18:25.03  ありがとうございました。
H2575  02:18:25.35–02:18:26.55  ありがとうございました。
C2462  02:18:25.48–02:18:25.96  ございました。
C2463  02:18:26.76–02:18:28.60  あれ、インパウンドにない。
H2576  02:18:26.87–02:18:27.51  あれ?
H2577  02:18:27.67–02:18:28.95  インバウンドにない。
C2464  02:18:35.88–02:18:36.60  壊れてる。
H2578  02:18:36.25–02:18:37.29  壊れてる。
C2465  02:18:38.52–02:18:40.84  こいつの身に何があったんだ、正面に。
H2579  02:18:38.73–02:18:41.45  こいつの身に何があったんだ、正面に。
C2466  02:18:41.40–02:18:43.00  あ、え、乗れなくね。
H2580  02:18:41.53–02:18:43.61  あ、え、乗れなくね?
C2467  02:18:46.76–02:18:47.16  あ、乗れた。
H2581  02:18:46.81–02:18:47.77  あ、乗れた。
C2468  02:18:48.68–02:18:50.20  頑張れ、メカニックまで。
H2582  02:18:48.89–02:18:50.73  頑張れ、メカニックまで。
C2469  02:18:54.96–02:19:01.44  登ってあっ待ってダクトテープ使えんのか車にもそういえばダクトテープでええやん
H2583  02:18:55.13–02:18:56.17  登って、
H2584  02:18:56.81–02:18:57.77  あ、待って。
H2585  02:18:57.85–02:18:59.13  ダクトテープ使えんのか。
H2586  02:18:59.21–02:19:01.93  車にも、そういえば、ダクトテープでええやん。
```

#### T02:19

```text
C2470  02:19:25.48–02:19:27.56  すいません、終了お願いします。
H2587  02:19:25.70–02:19:27.62  すいません、終了お願いします。
C2471  02:19:29.08–02:19:31.48  音が良くて、四気筒なんですよね。
H2588  02:19:29.30–02:19:31.54  音が良くて、4気筒なんですよね。
C2472  02:19:31.48–02:19:34.28  そうそう、エネーネやっぱ六気筒が良かったなと思って。
H2589  02:19:31.62–02:19:34.26  そうそう、nやっぱ6気筒が良かったなと思って。
C2473  02:19:35.40–02:19:37.80  あとダクトテープ買ってもいいですか。
H2590  02:19:35.51–02:19:37.99  あと、ダクトテープ買ってもいいですか?
C2474  02:19:37.96–02:19:38.76  物足りなさ。
H2591  02:19:38.23–02:19:38.79  物足りなさそう。
H2592  02:19:38.87–02:19:40.15  あ、いいですよ、何個欲しいですか?
C2475  02:19:39.16–02:19:39.88  何個欲しいですか。
C2476  02:19:40.04–02:19:41.08  えっと、十個欲しいです。
H2593  02:19:40.23–02:19:41.19  えっと、10個欲しいです。
H2594  02:19:41.83–02:19:43.11  ちょっとどこ行くか悩んでる
C2477  02:19:44.92–02:19:46.04  まだ現地やってる、もしかして。
H2595  02:19:45.03–02:19:46.39  まだ現地やってるもしかして。
C2478  02:19:47.24–02:19:48.92  えっと、あれなんだっけな。
H2596  02:19:47.43–02:19:50.87  えっと、あれなんだっけなターボが91ターボの時。
C2479  02:19:49.24–02:19:50.68  ターボが九一一ターボの。
C2480  02:19:50.68–02:19:51.88  まだ現地やってんだ。
H2597  02:19:50.95–02:19:52.31  まだ現地やってんだ。
C2481  02:19:53.64–02:19:54.44  正直。
H2598  02:19:53.99–02:19:54.39  正直
C2482  02:19:55.12–02:19:57.52  あの単純に良くなったと思えなくて。
H2599  02:19:55.67–02:19:56.15  単純に
H2600  02:19:56.95–02:19:57.83  思えなくて。
C2483  02:19:59.52–02:20:01.20  いや、もうボクスターの方が。
H2601  02:19:59.67–02:20:01.27  いや、もう僕スターの方が。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 02:20–02:30

[02:20](#t0220) · [02:21](#t0221) · [02:22](#t0222) · [02:23](#t0223) · [02:24](#t0224) · [02:25](#t0225) · [02:26](#t0226) · [02:27](#t0227) · [02:28](#t0228) · [02:29](#t0229)

#### T02:20

```text
C2484  02:20:01.20–02:20:02.48  ああ、やっぱそんな感じなんすか。
H2602  02:20:01.35–02:20:02.71  ああ、やっぱそんな感じなんすか。
C2485  02:20:05.44–02:20:05.52  あ
C2486  02:20:06.64–02:20:08.00  あ、そうなんだ。
H2603  02:20:06.78–02:20:08.38  あ、そうなんだ。
C2487  02:20:11.04–02:20:12.56  ええ、もう全然違いますね。
H2604  02:20:11.90–02:20:12.94  全然違いますね。
C2488  02:20:12.64–02:20:14.32  へえ、そうなんすね。
H2605  02:20:13.02–02:20:14.70  へえ、そうなんすね。
C2489  02:20:14.72–02:20:16.24  俺はパチンコに行こうと思った。
H2606  02:20:14.86–02:20:18.54  俺はパチンコに行こうと思ったら、ちょっと感想ちょっと聞けてよかったっすね。
C2490  02:20:16.32–02:20:18.40  その感想ちょっと聞けてよかったっすね。
C2491  02:20:20.08–02:20:20.88  え、ちょっと、はい。
H2607  02:20:20.38–02:20:20.46  ちょっと
H2608  02:20:22.38–02:20:23.02  ターボが出てる。
C2492  02:20:23.04–02:20:24.88  あ、全然、あの、追加してください。
H2609  02:20:23.10–02:20:25.18  あ、全然、あの、大丈夫追加してください。
C2493  02:20:25.68–02:20:27.04  ゴツバはメカニック、あっち来て。
H2610  02:20:25.82–02:20:27.58  ゴツバはメガネかちょ来て。
H2611  02:20:28.70–02:20:31.10  いや、そう、サーキットちょっと走りたいなと思って、
C2494  02:20:28.80–02:20:31.60  そうサーキットちょっと走りたいなと思って今年買って
H2612  02:20:31.10–02:20:31.58  今年買って
C2495  02:20:33.04–02:20:33.68  金井さんかあれ
H2613  02:20:33.21–02:20:34.01  金井さんかね
C2496  02:20:34.88–02:20:38.16  いやちょっとね若いうちにやっとこうかなと思って
H2614  02:20:34.97–02:20:38.57  いや、ちょっとね、若いうちにやっとこうかなと思って。
H2615  02:20:42.89–02:20:44.49  あ、まあなんかね、その、なんだろう、
C2497  02:20:42.96–02:20:46.64  あっまあ何かねその何だろうそのサーキットごとのライセンスみたいのは
H2616  02:20:44.49–02:20:48.65  そのサーキットごとのライセンスみたいなのは取ってやろうかなと思って。
C2498  02:20:47.20–02:20:49.12  取ってやろうかなとってはい
H2617  02:20:48.97–02:20:49.61  はい。
H2618  02:20:52.97–02:20:54.81  ま、屋上とか、確かにまだ
C2499  02:20:53.04–02:20:54.80  屋上とか確かにまだ
C2500  02:20:55.84–02:21:01.04  やってるんだったら屋上は無視されてたかもね分かんないけど空の様子がどうなってたのか
H2619  02:20:56.09–02:20:58.65  やってるんだったら、屋上は無視されてたかもね。
H2620  02:20:59.13–02:21:01.69  わかんないけど、空の様子がどうなってたのか。
```

#### T02:21

```text
C2501  02:21:03.66–02:21:04.30  えーどうでした?
H2621  02:21:03.88–02:21:04.84  えー、どうでした?
H2622  02:21:04.92–02:21:05.08  はい
H2623  02:21:06.68–02:21:08.76  そう、で、ストレートのとこでしか出せないんで。
C2502  02:21:08.62–02:21:09.50  えっそうなんすか?
H2624  02:21:08.84–02:21:09.72  え、そうなんすか?
C2503  02:21:09.66–02:21:09.82  あ
H2625  02:21:09.80–02:21:10.84  あれなんですけど。
H2626  02:21:12.44–02:21:15.00  ああ、そうあ制限あるんだ。
C2504  02:21:12.62–02:21:14.62  あそうあっ制限あるんだ。
H2627  02:21:15.08–02:21:15.48  一応ない
H2628  02:21:16.28–02:21:16.92  じゃあ大丈夫
C2505  02:21:17.74–02:21:18.06  はい。
H2629  02:21:17.88–02:21:18.68  はいえ
C2506  02:21:19.98–02:21:21.18  あっそういうことか。
H2630  02:21:20.76–02:21:21.32  そういうことか。
C2507  02:21:21.18–02:21:22.86  じゃあライセンスは取っといた方がいいですね多分
H2631  02:21:21.40–02:21:22.76  じゃあ、ライセンスは取っといた方がいいですね、
H2632  02:21:22.84–02:21:23.16  多分。
H2633  02:21:24.20–02:21:24.60  オッケー。
C2508  02:21:24.54–02:21:28.78  ああそうなんだえっとじゃあ浦和さん修理入ってくださいはい
H2634  02:21:24.76–02:21:25.80  ああ、そうなんだ。
H2635  02:21:25.88–02:21:30.76  えっと、じゃあ、浦和さん、修理始めたまたま仕事で行ったドイツでニュルブルクリームした
C2509  02:21:31.02–02:21:34.32  ありがとうございます手元にラックの上
H2636  02:21:31.48–02:21:32.76  ありがとうございます。
H2637  02:21:33.57–02:21:35.01  手元にダクト銃入ってますか?
H2638  02:21:35.25–02:21:37.33  さすがに借りた車でやっぱちょっと待ってください
C2510  02:21:35.36–02:21:36.48  に入ってます。
C2511  02:21:36.80–02:21:37.36  ちょっと待ってください
C2512  02:21:38.56–02:21:38.64  ね。
C2513  02:21:39.28–02:21:40.24  あ、入ってます、入ってます。
H2639  02:21:39.89–02:21:40.21  入ってます
C2514  02:21:41.84–02:21:42.40  ありがとうございます。
H2640  02:21:41.97–02:21:45.57  ありがとうございます。
C2515  02:21:44.64–02:21:48.72  誰かメイブバンク、あ、そうだ、あの、警察がヘリもうなかったから回収できなかったんだ。
H2641  02:21:45.65–02:21:49.17  あ、そうだ、あの警察がヘリもうなかったから回収できなかったんだ。
C2516  02:21:49.12–02:21:50.40  行くか、え、どこ?
H2642  02:21:49.25–02:21:50.53  行くかえどこ?
C2517  02:21:50.56–02:21:54.00  メイブ、メイブ、メイブと、じゃあヘリの人、
H2643  02:21:52.05–02:21:52.37  メイクと
H2644  02:21:53.57–02:21:56.53  ヘリの人、誰かヘリで回収してあげて。
C2518  02:21:54.08–02:21:54.40  誰か。
C2519  02:21:54.96–02:21:56.08  ヘリで回収してあげて。
C2520  02:21:56.55–02:21:57.84  ヘリないのかっていうか、俺ら。
H2645  02:21:56.69–02:21:58.05  ヘリないのかっていうか、俺ら。
C2521  02:21:57.92–02:22:00.72  多分、うちのヘリ押収されてたらないかも。
H2646  02:21:58.13–02:22:00.85  多分うちのヘリ押収されてたらないかも。
```

#### T02:22

```text
C2522  02:22:00.72–02:22:01.84  救急隊呼んでいいんじゃない?
H2647  02:22:00.93–02:22:01.97  救急隊呼んでいいんじゃない?
C2523  02:22:01.84–02:22:02.64  収束してんなら。
H2648  02:22:02.05–02:22:02.77  収束してんなら。
C2524  02:22:02.64–02:22:04.40  あ、確かに、収束してるから救急隊呼びな。
H2649  02:22:02.85–02:22:04.53  あ、確かに出発してるから救急隊呼びな。
C2525  02:22:26.60–02:22:33.64  中がまぐれで中は吹き飛んじゃったねああぐれかいやでも今回はマジで疲れてなくていいわ。
H2650  02:22:27.44–02:22:29.76  まぐれで中は吹き飛んじゃったね。
H2651  02:22:29.84–02:22:30.56  ああ、グレか
H2652  02:22:31.20–02:22:34.24  いやでも今回はマジで疲れてなくていいわ。
C2526  02:22:34.84–02:22:35.40  疲れてない。
H2653  02:22:34.88–02:22:35.44  疲れてない。
C2527  02:22:35.72–02:22:40.32  疲れてないんだいややっぱ昨日の三時間ぐらいを体感してるから、
H2654  02:22:36.01–02:22:36.65  使えてないんだ。
H2655  02:22:36.73–02:22:38.01  いや、やっぱ昨日の
H2656  02:22:38.65–02:22:41.29  3時間ぐらいを体感してるから合計。
C2528  02:22:40.72–02:22:41.20  合計。
C2529  02:22:41.36–02:22:42.16  まあまあまあまあまあ。
H2657  02:22:41.45–02:22:43.21  まあまあまあまあまあ確かに、確かに。
C2530  02:22:42.32–02:22:42.96  確かに確かに。
C2531  02:22:43.68–02:22:45.28  あの時間なかったのやばいね。
H2658  02:22:43.85–02:22:45.45  あの時間なかったのやばいね。
C2532  02:22:45.36–02:22:46.80  昨日の疲れまだ溜まってるわ。
H2659  02:22:45.53–02:22:47.29  昨日の疲れまだ溜まってるわ。
C2533  02:22:47.28–02:22:48.88  うん、俺も全然溜まってるわ。
H2660  02:22:47.37–02:22:49.53  うん、俺も全然溜まってるわ。
C2534  02:22:50.88–02:22:52.96  いや、うちも正直溜まってはいるよ。
H2661  02:22:50.97–02:22:53.53  いや、うちも正直溜まってはいるよ。
C2535  02:22:53.52–02:22:57.04  溜まってはいるけど、今のメイズは別に疲れなかったからいい。
H2662  02:22:53.93–02:22:57.13  溜まってはいるけど、今のメイズは別に疲れなかったからいい。
C2536  02:22:57.04–02:22:58.48  まあまあ、メイズはまあまあまあ。
H2663  02:22:57.21–02:22:58.57  まあまあメイズはまあまあまあ
```

#### T02:23

```text
C2537  02:23:00.16–02:23:01.76  えっと、屋上は楽しかった。
H2664  02:23:00.17–02:23:02.17  えっと、屋上は楽しかった?
C2538  02:23:02.24–02:23:03.44  え、わかる、屋上は。
H2665  02:23:02.25–02:23:04.73  え、わかる、屋上は屋上どうなってた?
C2539  02:23:04.08–02:23:04.64  どうなってた。
C2540  02:23:04.64–02:23:08.00  東島の俺とラムチは本当に関われなかったね、
H2666  02:23:04.81–02:23:06.41  東塔の俺とラムチは
H2667  02:23:07.00–02:23:08.84  本当に関われなかったね、何も。
C2541  02:23:08.00–02:23:08.40  何も。
C2542  02:23:08.66–02:23:12.58  ヘリも来なかったし、あのメイズ島の上をさ、
H2668  02:23:08.92–02:23:14.52  ヘリも来なかったし、あのメイン塔をさ、カバーするのが役割だったじゃん、
C2543  02:23:12.59–02:23:14.66  カバーするのが役割だったじゃん、俺ら。
H2669  02:23:14.52–02:23:15.08  俺ら。
C2544  02:23:15.06–02:23:20.18  けど、もう、俺らが二人いるの知ってか、そのメイズ島にあんまアクションもなくて。
H2670  02:23:15.16–02:23:19.00  けど、もう俺らが2人いるのを知ってか、そのメイツ島に
H2671  02:23:19.00–02:23:21.88  あんまアクションもなくてうん起こしてもらいました
C2545  02:23:20.58–02:23:20.90  うん。
C2546  02:23:20.98–02:23:21.94  まあ、起こしてもらいます。
C2547  02:23:21.94–02:23:24.98  唯一、弾が届かない西島が襲われてたっていう。
H2672  02:23:22.92–02:23:25.40  が届かない西塔が襲われてたっていう。
C2548  02:23:25.38–02:23:27.46  そうそう、だから、で、下にも降りれないから、
H2673  02:23:25.56–02:23:27.88  そうそうだから、で、下に降りれないから、
C2549  02:23:28.02–02:23:29.14  もうみんながやられて。
H2674  02:23:28.04–02:23:30.68  もうみんながやられて東塔はどうだったの、
C2550  02:23:29.30–02:23:31.78  東島はどうだったの、むしろ、その一番。
H2675  02:23:30.68–02:23:33.56  むしろその一番ガレ前打てる。
C2551  02:23:32.02–02:23:33.06  ガレマエを打てる。
C2552  02:23:33.86–02:23:34.58  それ西島じゃない。
H2676  02:23:33.88–02:23:34.68  それ西塔じゃない。
C2553  02:23:34.58–02:23:35.38  それ西島やね。
H2677  02:23:34.76–02:23:34.84  それ
H2678  02:23:34.92–02:23:35.48  西塔やね。
C2554  02:23:35.46–02:23:36.10  あ、それ西島か。
H2679  02:23:35.56–02:23:38.60  あ、それ西塔かその西塔が一番襲われてたかな。
C2555  02:23:36.10–02:23:38.50  その西島が一番襲われてたかな。
C2556  02:23:39.32–02:23:42.04  パルさんだけまだ最後まで生き残ってたけど、
H2680  02:23:39.58–02:23:42.14  パルさんだけもまだ最後まで生き残ってたけど
C2557  02:23:43.16–02:23:43.72  でもあそこ
H2681  02:23:43.26–02:23:44.14  でもあそこ
C2558  02:23:44.92–02:23:48.36  何か西東は西東でずっとヘリにアタックされてて、
H2682  02:23:45.10–02:23:48.78  なんか西塔は西塔でずっとヘリにアタックされてて、
C2559  02:23:48.36–02:23:52.76  パルさんもそこをカバーいって多分それでヘリ壊れちゃった。
H2683  02:23:48.78–02:23:53.18  パルさんもそこカバー行って、多分それでヘリ壊れちゃった。
C2560  02:23:54.68–02:23:56.36  まあ向こうは2台だしな
H2684  02:23:54.78–02:23:56.54  まあ、向こうは2台だしなぁ
C2561  02:23:57.72–02:24:02.52  あんだけ西東組んだらナイナイといたら打てたようなっていうまず結果論というか
H2685  02:23:57.90–02:24:02.78  あんだけ西と組んだらないないといたら打てたようなっていうまず結果論というか、
```

#### T02:24

```text
H2686  02:24:02.94–02:24:04.38  後出しじゃんけんか。
C2562  02:24:05.88–02:24:06.92  全部後出しだわ。
H2687  02:24:05.98–02:24:07.18  全部後出しだわ。
C2563  02:24:07.16–02:24:08.84  グレ投げるの早かったな奥も
H2688  02:24:07.42–02:24:09.50  グレ投げるの早かったな、僕も。
C2564  02:24:10.38–02:24:12.46  スモークきたからグレ投げたけど。
H2689  02:24:10.75–02:24:12.99  スモーク来たからグレ投げたけど。
C2565  02:24:12.94–02:24:16.94  まあでもね、はなから投げちゃっていいよとは言ってたからさ。
H2690  02:24:13.15–02:24:18.51  まあでもね、はなから投げちゃ投げちゃっていいよとは言ってたからさ、
C2566  02:24:17.02–02:24:17.58  うん。
C2567  02:24:18.06–02:24:18.46  うん。
C2568  02:24:18.46–02:24:19.74  別にいいんじゃない?
H2691  02:24:18.67–02:24:21.31  別にいいんじゃない、それはしょうがないよ。
C2569  02:24:19.74–02:24:20.62  それはしょうがないよ。
C2570  02:24:21.66–02:24:23.58  もうちょい入ってきてから投げてもよかったか。
H2692  02:24:21.79–02:24:22.67  もうちょ入ってきて
H2693  02:24:22.67–02:24:24.27  から投げてもよかったか。
C2571  02:24:24.38–02:24:24.70  うん。
H2694  02:24:24.59–02:24:27.63  うん、それもでも結構だからさ。
C2572  02:24:25.74–02:24:27.10  あ、それもでも結構だからさ。
C2573  02:24:27.82–02:24:28.62  まあまあまあまあ。
H2695  02:24:27.95–02:24:28.75  まあまあまあまあ
C2574  02:24:28.62–02:24:29.26  うん。
H2696  02:24:30.19–02:24:31.07  いいと思うよ
C2575  02:24:30.22–02:24:30.70  いいと思うよ。
C2576  02:24:33.26–02:24:38.94  なんかね、パトカーが止まってた場所が北側の裏道だったんだけど。
H2697  02:24:33.31–02:24:39.07  なんかね、うんパトカーが止まってた場所が北側の裏道だったんだけど。
C2577  02:24:39.02–02:24:40.06  北側の裏道?
H2698  02:24:39.15–02:24:40.19  北側の裏道?
H2699  02:24:40.75–02:24:42.67  んと北側壁張り付きかな。
C2578  02:24:40.78–02:24:43.90  北側壁張り付きかなメイズ銀行の北側
H2700  02:24:42.75–02:24:44.19  メイズ銀行の北側
H2701  02:24:45.31–02:24:50.51  お疲れ様45台止まってたんだけど、疲れ全部射程外。
C2579  02:24:45.90–02:24:48.70  45台止まってたんだけど、疲れ
C2580  02:24:49.17–02:24:54.94  全部射程外はいはいはいはい何か警察も全部射程を分かってるから
H2702  02:24:51.95–02:24:55.23  もうなんか警察も全部射程もわかってるから、
C2581  02:24:55.42–02:24:59.98  こっちのことなんてマジ見向きもしないぐらい余裕で体さらされて、
H2703  02:24:55.55–02:24:58.43  もうこっちのことなんてマジ見向きもしないぐらい、
H2704  02:24:58.75–02:25:02.19  もう余裕で体晒されて、何もできないみたいな感じ。
```

#### T02:25

```text
C2582  02:25:00.38–02:25:01.82  何もできないみたいな感じ地
C2583  02:25:05.74–02:25:07.02  上いたら
H2705  02:25:06.03–02:25:06.67  地上行ったら
H2706  02:25:07.39–02:25:08.67  東ずっと左右まで
C2584  02:25:09.18–02:25:14.96  そうエニーずっと西と東逆マジでごめんなさいエリさんが
H2707  02:25:09.39–02:25:09.55  そう
H2708  02:25:14.76–02:25:15.40  えりさんが
C2585  02:25:16.24–02:25:19.60  東といてる東といてるっつって俺らもう無音だからね
H2709  02:25:16.36–02:25:19.88  東と行ってる東と行ってるつって、俺らなもう無音だからね
C2586  02:25:21.20–02:25:24.88  右と左違うっつって使ってみようかな全然大丈夫っすよ
H2710  02:25:21.64–02:25:25.24  と言って違うつって使ってみようかな全然大丈夫ですよ
C2587  02:25:31.60–02:25:36.00  みんなこれあれプリズン行ってんのかまあ多分まだ戻ってきてないと思うけどね
H2711  02:25:31.80–02:25:33.72  みんなこれあれプリズン行ってんのか?
H2712  02:25:34.04–02:25:36.60  まあ、多分まだ戻ってきてないと思うけどね。
C2588  02:25:39.68–02:25:43.04  もうやっぱ俺ら終わりの時間までテニス行くか返す
H2713  02:25:39.80–02:25:40.76  もうやっぱ俺ら
H2714  02:25:41.32–02:25:43.32  終わりの時間までテニス行くか、カエス
C2589  02:25:45.44–02:25:46.08  僕らです
H2715  02:25:45.88–02:25:50.52  ラでするいや、俺らもテニスかテニスサークルにさ、
C2590  02:25:47.14–02:25:47.62  俺らもテ
C2591  02:25:48.90–02:25:52.58  ニスサークルにさ変えない名前ピンクギャングじゃなくて
H2716  02:25:50.52–02:25:52.92  買えない名前、ピンクギャングじゃなくて。
C2592  02:25:52.98–02:25:59.86  いやだから俺らさっき話してたのは2人でダブルスでテニスのウェア着てであの何か
H2717  02:25:53.00–02:25:55.08  いや、だから俺、俺らさっき話してたのは、
H2718  02:25:55.08–02:25:57.72  2人でダブルスでテニスのウェア来
H2719  02:25:57.72–02:25:58.92  て、で、あの
H2720  02:25:59.72–02:26:03.80  なんか弱そうなやつに話しかけて、で、そいつダブルスか解放して、
```

#### T02:26

```text
C2593  02:26:00.42–02:26:04.82  弱そうなやつに話しかけてそいつダブルス解放して金を奪うっていうことを
H2721  02:26:03.80–02:26:06.76  で、金を奪うっていうことをやり続けようって言ってたんですよ。
C2594  02:26:05.30–02:26:07.14  やり続けようって言ってたんですよで何か
H2722  02:26:08.68–02:26:11.64  そう、結構人が多かったら団体戦にして、そう、
C2595  02:26:08.74–02:26:13.78  結構人が多かったら団体戦にして団体から全員お金引き取ろうかなって
H2723  02:26:11.64–02:26:12.68  団体から全員お金
H2724  02:26:13.29–02:26:14.33  引き取ろうかなって。
C2596  02:26:14.34–02:26:16.74  ギャングじゃないのもういやテニスギャングだから俺は
H2725  02:26:14.57–02:26:15.53  ギャングじゃないのよもう。
H2726  02:26:15.61–02:26:17.21  いや、テニスギャングだから俺らは
C2597  02:26:17.54–02:26:19.70  テニスギャングねテニスギャングだから
H2727  02:26:17.85–02:26:18.81  テニスギャングね。
H2728  02:26:19.05–02:26:20.33  テニスギャングだから。
C2598  02:26:21.26–02:26:21.74  マジで。
H2729  02:26:21.45–02:26:22.33  マジで。
C2599  02:26:23.26–02:26:23.42  ス
C2600  02:26:25.18–02:26:26.30  ノーラビットかテニ
H2730  02:26:25.21–02:26:26.97  スノーラビットかテニスクラブへ。
C2601  02:26:27.82–02:26:28.62  スクラブへ。
C2602  02:26:28.78–02:26:30.38  スノーラビットっていうテニスクラブ。
H2731  02:26:28.89–02:26:30.65  スノーラビットっていうテニスクラブ。
H2732  02:26:30.73–02:26:31.45  うん。
C2603  02:26:31.50–02:26:32.06  うん。
H2733  02:26:31.77–02:26:32.17  うん
C2604  02:26:32.94–02:26:34.30  やろうかな、本当にマジで。
H2734  02:26:33.05–02:26:34.97  やろっかな、本当にマジで。
C2605  02:26:35.58–02:26:35.90  どうした?
H2735  02:26:35.77–02:26:36.57  どうした?
H2736  02:26:38.01–02:26:39.13  え、ギャングやめちゃうの?
C2606  02:26:38.06–02:26:39.02  え、キャンクやめちゃうの?
H2737  02:26:39.21–02:26:39.77  すみません。
H2738  02:26:39.85–02:26:41.37  ああ、もうテニス行こうかな、もう。
C2607  02:26:40.06–02:26:41.18  テニス行こうかな、もう。
C2608  02:26:41.74–02:26:43.10  テニス、テニス、テニス。
C2609  02:26:43.10–02:26:45.42  裏上がなんかミニマリオみたいになってんだけど、
H2739  02:26:43.39–02:26:45.55  裏目がなんかミニマリオみたいになってんだけど、
C2610  02:26:45.42–02:26:45.74  何これ?
H2740  02:26:45.55–02:26:46.03  何これ
C2611  02:26:47.50–02:26:49.90  なんかミニライトみたいなやつ。
H2741  02:26:47.71–02:26:50.35  なんかミニミニライトみたいなやつ。
H2742  02:26:50.43–02:26:51.23  え、ちっちゃ
C2612  02:26:50.54–02:26:51.18  ちっちゃ!
C2613  02:26:51.82–02:26:52.54  ちっちゃくなった。
H2743  02:26:51.95–02:26:53.63  ちっちゃくなったあるあるよね
C2614  02:26:52.62–02:26:53.42  あるあるよね。
C2615  02:26:59.06–02:26:59.38  フフフ
```

#### T02:27

```text
C2616  02:27:01.86–02:27:05.06  何かガレージはセリーに聞いたけど、
H2744  02:27:01.95–02:27:02.99  なんかガレージは
H2745  02:27:03.63–02:27:05.87  セリーに聞いたけど、うん
C2617  02:27:06.26–02:27:10.10  車他のギャングは車を詰めないでガレージに
H2746  02:27:06.51–02:27:11.95  車他のギャングは車を詰めないでガレージに誘爆しないように。
C2618  02:27:10.34–02:27:14.98  誘爆しないように誘爆物は置かないで、
H2747  02:27:13.45–02:27:17.85  誘爆物は置かないで、もうスライディングで頑張って避けて
C2619  02:27:15.06–02:27:20.10  もうスライディングで頑張ってよけて打ち合うみたいな感じだったっぽいう
H2748  02:27:18.49–02:27:20.57  打ち合うみたいな感じだったっぽい。
H2749  02:27:20.65–02:27:21.93  うん、うーん、
H2750  02:27:22.57–02:27:23.53  なるほど。
C2620  02:27:22.58–02:27:24.10  んなるほどなるほど
H2751  02:27:23.85–02:27:24.65  なるほど。
C2621  02:27:28.76–02:27:29.80  そういう感じね。
H2752  02:27:29.05–02:27:30.33  そういう感じね。
C2622  02:27:32.20–02:27:35.48  でも時間差で2個投げられたりとかしたら絶対よけれないよな
H2753  02:27:32.25–02:27:34.73  でも時間差で2個投げられたりとかしたら、
H2754  02:27:34.73–02:27:36.09  絶対避けれないよな。
H2755  02:27:36.41–02:27:39.05  まあまあそうだなスライディングも
C2623  02:27:36.84–02:27:38.84  まあスライディングも
H2756  02:27:39.77–02:27:40.89  できるからだから
C2624  02:27:40.36–02:27:42.20  だから死闘じゃない?
H2757  02:27:41.53–02:27:42.65  死闘じゃない?
C2625  02:27:43.16–02:27:46.52  多分そもそもグレン投げて相手も体でも来るから。
H2758  02:27:43.43–02:27:46.95  多分、そもそもグレン投げた相手も体でも来るから。
C2626  02:27:48.52–02:27:50.04  確かに。
H2759  02:27:48.87–02:27:50.47  確かに10何人とかいる
C2627  02:27:51.80–02:27:52.12  まあ
C2628  02:27:55.08–02:27:58.36  10人以上相手セリーは14って言ってたガレージ
H2760  02:27:55.59–02:27:58.47  12以上相手とまセリオ14って言ってたガレージ
```

#### T02:28

```text
C2629  02:28:00.72–02:28:01.44  やばすぎだろ。
H2761  02:28:00.87–02:28:01.75  やばすぎだろ
C2630  02:28:02.64–02:28:05.76  あれ、警察ってさ、グレ投げて爆破してから一気に来てた。
H2762  02:28:02.71–02:28:06.63  あれ、警察ってさ、グレン投げて爆破してから一気に来てたあれって。
C2631  02:28:05.76–02:28:06.16  あれって。
C2632  02:28:06.48–02:28:06.80  うん。
H2763  02:28:06.71–02:28:07.43  うん、うん
C2633  02:28:06.88–02:28:07.20  うん。
C2634  02:28:08.64–02:28:11.20  投げるタイミングって結構前まで来てたんかなあれ。
H2764  02:28:08.87–02:28:11.27  投げるタイミングって、結構前まで来てたのかな、
H2765  02:28:11.27–02:28:11.83  あれ。
C2635  02:28:14.32–02:28:18.00  奥グレグレじゃねえやスモーク奥の方投げられて見えなかったんだよな。
H2766  02:28:14.56–02:28:18.24  僕、グレ、グレちゃんにはスモーク奥の方投げられてて見えなかったんだよな。
C2636  02:28:18.00–02:28:19.68  いやグレ来てあ違う。
H2767  02:28:18.32–02:28:22.00  いや、グレ来て、あ、違う、最初にイグナス来て、
C2637  02:28:19.68–02:28:21.76  最初にイグナス来て。
C2638  02:28:22.32–02:28:22.88  うん。
C2639  02:28:22.88–02:28:23.44  グレ来たわ。
H2768  02:28:22.96–02:28:24.00  グレ来たわ。
C2640  02:28:24.00–02:28:29.44  最初にイグナスで人見えてイグナスの後ろからも歩兵見えて歩兵見たら
H2769  02:28:24.24–02:28:28.80  最初にイグナスで人見えて、イグナスの後ろからも歩兵見えて、
H2770  02:28:28.80–02:28:31.44  歩兵見たら、み、歩兵打ってたらグレ来た。
C2641  02:28:29.68–02:28:30.88  歩兵撃ってたらグレ来た。
C2642  02:28:34.10–02:28:38.90  僕がちょっとグレー防弾だから背面にしたユーナスを最初に入れて打たせんのよ
H2771  02:28:34.32–02:28:39.20  僕がちょっとグレーボーダーだから、背面にしたグナスを最初に入れて打たせんのよ。
C2643  02:28:39.22–02:28:40.50  敵の位置把握するために
H2772  02:28:39.36–02:28:41.12  敵の位置把握するために。
C2644  02:28:41.70–02:28:43.94  いや僕がグレー投げるの早すぎたらじゃあちょっと
H2773  02:28:41.76–02:28:44.48  いや、僕がグレ投げるの早すぎたら、じゃあちょっと。
C2645  02:28:45.70–02:28:48.34  スモーク来た段階でちょっとグレー1個投げちゃったんだよない
H2774  02:28:45.95–02:28:48.91  スモーク来た段階でちょっとグレ1個投げちゃったんだよな。
C2646  02:28:50.26–02:28:55.21  やいいと思うワンチャン2個持ってたんでしょでもそう2個2個あの1回目のスモークのタ
H2775  02:28:50.35–02:28:53.07  いや、いいと思う、ワンチャン2個2個持ってたんでしょでも。
H2776  02:28:53.15–02:28:56.35  そう、2個、2個、あの、1回目のスモークのタイミングでわかんないから、
C2647  02:28:55.21–02:28:57.14  イミングで分かんないからもうとりあえず1個投げ
H2777  02:28:56.35–02:29:00.03  もうとりあえず1個投げ先投げといて、でもう1回またスモーク来たから、
C2648  02:28:57.30–02:29:00.74  先投げといてでもう1回またスモーク来たからそこに投げちゃったな
```

#### T02:29

```text
H2778  02:29:00.03–02:29:01.07  そこに投げちゃったな。
C2649  02:29:00.98–02:29:03.96  うんエアドロなんかタイマンみたいなやつですあ、
H2779  02:29:01.15–02:29:02.19  うんエアドロなん
H2780  02:29:02.19–02:29:04.67  かタイマンみたいなやつですかねあ、確かに。
C2650  02:29:03.96–02:29:04.67  確かに。
C2651  02:29:04.68–02:29:05.24  あ、確かに。
H2781  02:29:04.83–02:29:07.39  あ、確かにてかさ、これ揃ってないね、みんな。
C2652  02:29:05.24–02:29:05.88  てかさ、これ。
C2653  02:29:05.88–02:29:07.00  まあ、揃ってないね、みんな。
C2654  02:29:07.32–02:29:07.72  うん。
H2782  02:29:07.47–02:29:11.07  うん、あの、なんかエアドロ版の接合剤欲しいから、
C2655  02:29:07.96–02:29:10.84  あの、なんかエアドロー万能接合剤欲しいから、
C2656  02:29:10.84–02:29:12.68  できれば行ってほしいみたいな言ってなかったっけ。
H2783  02:29:11.07–02:29:12.75  できれば行ってほしいみたいな、言ってなかったっけ?
C2657  02:29:12.92–02:29:14.52  渋春がまず戻ってきてないの。
H2784  02:29:13.19–02:29:14.79  渋春がまず戻ってきてないな。
C2658  02:29:14.76–02:29:16.68  あ、そう、メイはね、あの、屋上組が残って、
H2785  02:29:14.87–02:29:16.95  あ、そう、メインのね、あの、屋上組が残って、
C2659  02:29:16.68–02:29:18.52  ちょっと、なあれなんで、後ろ引いちゃってんだよね。
H2786  02:29:16.95–02:29:18.63  ちょっとなあれなんで、後ろ引いちゃってんだよね
C2660  02:29:19.09–02:29:20.04  ああ。
C2661  02:29:20.04–02:29:23.80  でも、ガレージの四人が一人三人殺せば、いける。
H2787  02:29:20.47–02:29:24.39  ガレージの4人が1人3人殺せばいける。
C2662  02:29:26.28–02:29:27.48  やばいね、それ。
H2788  02:29:26.63–02:29:27.99  やばいね、それ行ける?
C2663  02:29:27.48–02:29:27.96  いける。
C2664  02:29:27.96–02:29:29.32  まあ、でも、グレ、グレなかった。
H2789  02:29:28.07–02:29:33.43  までもグレ、グレなかったまずグレで10人飛んだら1人1人1人1キルで
C2665  02:29:29.48–02:29:33.24  まず、グレで十人飛んだら、一人一人、一人一くれて。
H2790  02:29:36.15–02:29:36.47  飛ばす
C2666  02:29:36.90–02:29:42.26  グレで10人飛ばしたら、あとは1人1キルで聞きたいんだけどさ、
H2791  02:29:37.11–02:29:42.55  グレで10人飛ばしたら、あとはあとは1人1キルで聞きたいんだけどさ、
H2792  02:29:42.55–02:29:42.87  行ける。
C2667  02:29:42.82–02:29:46.26  これって準備が遅くなる理由って何か分かったりする?
H2793  02:29:42.95–02:29:44.39  これって準備が遅くなったり。
H2794  02:29:44.79–02:29:50.63  なる理由ってなんか分かったりするなんで準備が持って何なんだろう40分開始で
C2668  02:29:46.42–02:29:48.34  何で準備がもう何なんだろう?
C2669  02:29:48.74–02:29:50.42  40分開始で
C2670  02:29:52.50–02:29:52.90  えっとですね
H2795  02:29:52.95–02:29:53.19  ですね
C2671  02:29:54.26–02:29:57.46  まず傭兵が捕まえられなかった
H2796  02:29:54.71–02:29:57.83  まず傭兵が捕まえられなかった
C2672  02:29:58.74–02:30:02.66  ギリギリまで傭兵は誰が呼ぶ係だったんだ今回?
H2797  02:29:58.95–02:29:59.75  ギリギリまで。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 02:30–02:40

[02:30](#t0230) · [02:31](#t0231) · [02:32](#t0232) · [02:33](#t0233) · [02:34](#t0234) · [02:35](#t0235) · [02:36](#t0236) · [02:37](#t0237) · [02:38](#t0238) · [02:39](#t0239)

#### T02:30

```text
H2798  02:30:00.07–02:30:02.87  傭兵は誰が呼ぶ係だったんだ今回
H2799  02:30:03.35–02:30:08.63  傭兵呼ぶ係と決まってないねこの人がってまあ耳たが割と十分決まってない
C2673  02:30:04.38–02:30:05.74  決まってないね、この人がって。
C2674  02:30:05.90–02:30:08.46  まあ、耳体が割と自分的に決まってない。
C2675  02:30:09.58–02:30:12.22  まあ、確かにこれ九時四十分開始で、まあ、
H2800  02:30:10.23–02:30:14.71  確かにこれ9時40分開始でまあわかんない僕ちょっと手前他のことしててさ、
C2676  02:30:12.22–02:30:14.54  わかんない、僕ちょっと手前他のことしててさ、
C2677  02:30:14.54–02:30:15.58  わかんなかったんだけど。
H2801  02:30:14.71–02:30:15.43  わかんなかったんだけど
C2678  02:30:15.90–02:30:18.22  二十分ぐらいに来た時、まだ傭兵探してて。
H2802  02:30:16.24–02:30:18.48  20分ぐらいに来た時、まだ傭兵探してて
C2679  02:30:19.50–02:30:21.82  でも、傭兵が決まらないと、配置って決まらないじゃん。
H2803  02:30:19.60–02:30:22.24  でも傭兵が決まんないと配置って決まんないじゃん。
C2680  02:30:22.54–02:30:23.34  まあ、確かにね。
H2804  02:30:22.72–02:30:23.60  まあ確かにね。
C2681  02:30:23.50–02:30:26.38  その時点で配置が決まってないは出ちゃうのかな。
H2805  02:30:23.68–02:30:26.64  その時点で配置が決まってないは出ちゃうのかな
C2682  02:30:27.50–02:30:28.14  うん。
C2683  02:30:28.86–02:30:29.74  まあね、確かにな。
H2806  02:30:28.96–02:30:31.04  まあね、確かになそうだよね
C2684  02:30:30.46–02:30:30.78  そうだよね。
C2685  02:30:31.82–02:30:32.62  もっと早く。
H2807  02:30:32.08–02:30:36.96  もっと早く配置決まった後も教わるっていうターンが発生するからな。
C2686  02:30:33.02–02:30:36.62  配置決まった後も教わるっていうターンが発生するからな。
C2687  02:30:36.86–02:30:38.14  そうで、それが。
H2808  02:30:37.28–02:30:39.04  そうね、それが何したらいいの?
C2688  02:30:38.14–02:30:39.26  何したらいいのみたいな。
H2809  02:30:39.12–02:30:39.36  みたいな。
C2689  02:30:39.42–02:30:40.62  全部が遅れちゃうのか。
H2810  02:30:39.68–02:30:41.04  全部が遅れちゃうのか?
C2690  02:30:41.02–02:30:42.22  うん、なんかな。
H2811  02:30:41.20–02:30:43.04  うん、なんかなぁ。
C2691  02:30:45.26–02:30:46.86  平面によう。
C2692  02:30:46.86–02:30:49.42  このここは何したらいい、ここは何したらいいが。
H2812  02:30:47.36–02:30:50.80  ここは何したらいい、ここは何したらいいが出るじゃん。
C2693  02:30:49.74–02:30:50.38  出るじゃん。
C2694  02:30:50.78–02:30:51.58  うん。
H2813  02:30:50.96–02:30:51.36  うん
C2695  02:30:52.14–02:30:55.82  その話を教えるのは全然いいんだけど。
H2814  02:30:52.32–02:30:53.76  その話を教える
H2815  02:30:54.40–02:30:59.12  のは全然いいんだけど、聞かれたのがね、40分聞かれ出したんだよ、
C2696  02:30:56.46–02:30:58.86  聞かれたのがね、四十分に聞かれだしたんだよ、
C2697  02:30:58.86–02:30:59.50  わあって。
H2816  02:30:59.12–02:31:01.44  わーってね、多分その前待っててくれたんだよね、
C2698  02:30:59.58–02:31:01.50  で、多分その前待っててくれたんだよね、多分。
```

#### T02:31

```text
H2817  02:31:01.44–02:31:02.64  多分。
C2699  02:31:01.98–02:31:02.46  途中は。
H2818  02:31:02.72–02:31:06.40  うんあ、そうさなんか最初の時はかなえさん待ちって言ってた
C2700  02:31:03.02–02:31:06.38  あ、そう、さ、なんか最初の時はかなえさん待ちって言ってたの、
C2701  02:31:06.38–02:31:07.98  そういえば、メイズ前で待ってる時。
H2819  02:31:06.40–02:31:08.56  の、そういえばメイズマで待ってる時。
C2702  02:31:09.14–02:31:09.45  うん。
H2820  02:31:09.20–02:31:09.60  うん
C2703  02:31:10.10–02:31:12.82  でも傭兵がいないと、僕がいても配置が変わるから。
H2821  02:31:10.24–02:31:13.28  でも傭兵がいないと、僕がいても配置が変わるから決まんない。
C2704  02:31:13.14–02:31:17.86  あ、その時は傭兵も並行して探してたんだけど、
H2822  02:31:13.36–02:31:14.24  あ、その時は
H2823  02:31:14.93–02:31:16.37  傭兵も並行して
H2824  02:31:17.25–02:31:19.49  探してたんだけど、マジでいなくて。
C2705  02:31:17.86–02:31:19.22  マジでいなくて。
C2706  02:31:19.70–02:31:20.65  まあ、いなかったね。
H2825  02:31:19.81–02:31:20.61  まあいなかったね。
C2707  02:31:20.74–02:31:21.78  いや、本当にいなかった。
H2826  02:31:20.85–02:31:22.05  いや、本当にいなかった。
C2708  02:31:21.78–02:31:24.34  ちなみに、マジで傭兵はマジでいなかった。
H2827  02:31:22.13–02:31:25.01  ちなみにマジで傭兵はマジでいなかった。
C2709  02:31:24.34–02:31:24.58  た
C2710  02:31:26.98–02:31:27.22  だ
H2828  02:31:27.09–02:31:27.65  ただいま
C2711  02:31:28.34–02:31:28.74  いま。
C2712  02:31:29.38–02:31:31.06  傭兵問題か。
H2829  02:31:30.21–02:31:31.33  傭兵問題か
C2713  02:31:33.86–02:31:34.90  いや、まあね。
H2830  02:31:33.89–02:31:34.77  いや、まあね、
C2714  02:31:35.38–02:31:36.74  結構やっぱり、その。
H2831  02:31:35.41–02:31:36.61  結構やっぱり、その
C2715  02:31:37.54–02:31:38.02  なんだろう。
H2832  02:31:37.57–02:31:40.53  なんだろう、取りたい傭兵っていうか、結局ね、
C2716  02:31:38.18–02:31:39.54  取りたい傭兵っていうか。
C2717  02:31:39.76–02:31:41.84  結局ね、セリーとバキ君とかね、
H2833  02:31:40.53–02:31:42.45  セリ、セリーと脇君とかね、
C2718  02:31:43.04–02:31:44.32  いたら熱いからね。
H2834  02:31:43.25–02:31:44.77  いたら暑いからね。
C2719  02:31:45.52–02:31:46.00  お疲れさまです。
H2835  02:31:45.73–02:31:46.45  お疲れ様です
C2720  02:31:46.80–02:31:49.12  なかなかお疲れさまです。
C2721  02:31:49.60–02:31:51.44  ヘリがな、なんかいなかったね、今回ね。
H2836  02:31:49.81–02:31:52.13  ヘリがなぁなんかいなかったね、今回ね。
C2722  02:31:53.52–02:31:55.52  いや、ごめん、何もできんかった、俺は。
H2837  02:31:53.73–02:31:55.89  いやー、ごめん、何もできんかった俺は。
C2723  02:31:55.68–02:31:57.60  いや、謝らないでくれ。
H2838  02:31:56.69–02:31:58.45  謝らないでくれ屋上
C2724  02:31:58.32–02:31:58.56  屋
```

#### T02:32

```text
C2725  02:32:01.04–02:32:01.28  上
H2839  02:32:01.17–02:32:02.21  屋上取られてたの
H2840  02:32:03.09–02:32:05.33  だから屋上を守らざるを得ない部分もあって
C2726  02:32:03.12–02:32:07.12  を守らざるを得ない部分もあって、あいつは屋上配置だから、
H2841  02:32:06.29–02:32:07.57  屋上配置だから。
C2727  02:32:08.48–02:32:09.44  の部分はあるんだよね。
C2728  02:32:10.08–02:32:12.56  1個だけちょっと謝りたくて。
H2842  02:32:10.37–02:32:12.53  1個だけちょっと謝りたくて
C2729  02:32:13.26–02:32:13.90  いいですか。
H2843  02:32:13.33–02:32:16.45  いいですか屋上の方々西と東をずっと
C2730  02:32:14.14–02:32:17.42  あの屋上の方々、西と東をずっと間違えてました。
H2844  02:32:16.89–02:32:18.73  と間違えてました、本当にすいませんでした
C2731  02:32:17.50–02:32:18.78  本当にすいませんでした。
C2732  02:32:20.14–02:32:21.74  大丈夫、分かってたから大丈夫。
H2845  02:32:20.33–02:32:24.57  大丈夫、分かってたから大丈夫、大丈夫屋上の人たちが分かってたんだったら、
C2733  02:32:22.14–02:32:24.22  まあ、屋上の人たちが分かってたんだったら、
C2734  02:32:24.38–02:32:25.34  まあ、いいんじゃない。
H2846  02:32:24.57–02:32:26.57  まあいいんじゃないすいませんでした。
C2735  02:32:25.58–02:32:26.46  すいませんでした。
C2736  02:32:26.46–02:32:28.30  最後の最後にしてきた、してきた僕が。
H2847  02:32:26.65–02:32:28.57  最後の最後に指摘してきた僕が
H2848  02:32:29.21–02:32:29.61  逆じゃね
C2737  02:32:32.14–02:32:32.54  なるほど。
C2738  02:32:33.18–02:32:35.58  最後の最後に言われてんのもちょっと面白い。
H2849  02:32:33.37–02:32:35.85  最後の最後に言われてんのもちょっと面白い。
C2739  02:32:35.82–02:32:37.02  でも、しばる強かったわ。
H2850  02:32:35.93–02:32:38.01  でも縛る強かったわ、8人くらいやってた。
C2740  02:32:37.02–02:32:39.34  八人くらいやってた、多分七人か八人くらいやってたよ。
H2851  02:32:38.09–02:32:39.45  多分7人か8人くらいやってたよ
C2741  02:32:40.06–02:32:40.94  ええ、強。
H2852  02:32:40.41–02:32:40.81  ええ強
C2742  02:32:41.02–02:32:42.94  めっちゃ強かった。
H2853  02:32:42.25–02:32:42.97  め強かった
C2743  02:32:43.82–02:32:45.74  ごめんな、もうちょっとガレージが。
H2854  02:32:43.93–02:32:45.93  ごめんな、もうちょっとガレージが
C2744  02:32:46.56–02:32:48.48  いや、ガレージあれ、うん、屋上頑張ったよ。
H2855  02:32:46.80–02:32:48.64  いや、ガレージあり、うん、屋上頑張ったよ。
C2745  02:32:48.48–02:32:49.44  しばけたらよかった。
H2856  02:32:48.72–02:32:51.92  しばけたらね、見てたけど、やっぱマジきつそうだった。
C2746  02:32:49.84–02:32:51.44  見てたけど、やっぱマジきつそうだった。
C2747  02:32:51.84–02:32:53.28  やばかったね、ガレージ。
H2857  02:32:52.08–02:32:53.44  やばかったね、ガレージ。
C2748  02:32:53.28–02:32:54.56  うん、あれはきついぜ。
H2858  02:32:53.92–02:32:54.64  あれ、きついぜ。
H2859  02:32:54.80–02:32:55.36  すごかったね。
C2749  02:32:55.28–02:32:57.28  屋上の援護があっても無理って感じ。
H2860  02:32:55.60–02:32:57.68  屋上の援護があっても無理って感じ?
C2750  02:32:57.28–02:33:01.44  屋上はやっぱ、ガレージ入っちゃうともう車線切れちゃうから。
H2861  02:32:58.40–02:32:59.20  屋上はやっぱし
H2862  02:32:59.84–02:33:01.84  ガレージ入っちゃうともう車線切れちゃうから。
```

#### T02:33

```text
C2751  02:33:01.77–02:33:02.56  いや、そうなんだよね。
H2863  02:33:02.08–02:33:02.48  そうなんだよね
C2752  02:33:03.20–02:33:05.44  あと、警察はやっぱ偉くて、その、なんていうの、
H2864  02:33:03.44–02:33:05.84  あと警察もやっぱ偉くて、そのなんて言うの、
C2753  02:33:05.68–02:33:08.16  屋上にタレットする地上係がいるんよな。
H2865  02:33:05.84–02:33:08.72  屋上にタレットする地上係がいるんよな。
C2754  02:33:08.80–02:33:12.32  だから、僕らもこう、ああ、なるほどなるほど。
H2866  02:33:08.88–02:33:09.68  だから、僕らもこう
H2867  02:33:10.48–02:33:11.52  全然不利だよね。
C2755  02:33:12.80–02:33:18.40  二人ぐらいで、もうなんか、見てて、俺たち屋上組が体を出して、
H2868  02:33:13.04–02:33:14.72  2人くらいでもうなんか
H2869  02:33:15.42–02:33:20.70  見てて、俺たち屋上組が体を出して、そのガレージ援護しようとすると、
C2756  02:33:18.40–02:33:20.72  そのガレージ援護しようとすると、それ。
H2870  02:33:20.70–02:33:23.82  それ専用のなんかタレットが2人くらいもう配置されてて
C2757  02:33:21.08–02:33:23.64  専用のなんかタレットが2人くらいも配置されてて。
C2758  02:33:24.36–02:33:26.04  おはようございます。
H2871  02:33:25.18–02:33:25.82  厄介だったね
C2759  02:33:26.04–02:33:26.68  おはようございます。
C2760  02:33:26.68–02:33:28.52  グレをね、ガレージは。
H2872  02:33:27.98–02:33:28.54  ガレージは
C2761  02:33:28.84–02:33:30.04  それ、ドブ投げたんだけど、
H2873  02:33:29.18–02:33:31.02  ドブ投げたんだけど、多いな
C2762  02:33:31.56–02:33:35.16  グレがね、あんま届かなくて、空中で爆発しちゃうんだよな。
H2874  02:33:31.66–02:33:36.30  グレがね、あんま届かなくて、その空中で爆発しちゃうんだよな塀に乗って
C2763  02:33:36.12–02:33:37.16  塀
H2875  02:33:36.94–02:33:42.06  さすがに無理だよね塀に乗って、あの、結構下に向かって投げれば、
C2764  02:33:38.36–02:33:44.60  に乗って、結構下に向かって投げれば、たぶんグレは届きそうな感じはあったんだけど、
H2876  02:33:42.06–02:33:44.70  多分グレは届きそうな感じはあったんだけど、
H2877  02:33:44.94–02:33:45.66  あの、途中で
H2878  02:33:46.74–02:33:50.50  うん、途中で割れちゃってたかな、身乗り出さないとってみ、
C2765  02:33:46.76–02:33:49.24  途中で割れちゃってたかな、身に乗り出さないと。
C2766  02:33:49.96–02:33:51.24  って見えたな、俺は。
H2879  02:33:50.50–02:33:52.58  見えたな、俺はグレ投げてみて
C2767  02:33:51.56–02:33:52.36  グレ投げてみて。
H2880  02:33:53.38–02:33:56.10  ああそれ真下に投げたら届くのワンチャン?
C2768  02:33:53.80–02:33:55.16  え、それ真下に投げたら届くの?
C2769  02:33:55.16–02:33:55.55  ワンチャン?
C2770  02:33:56.36–02:33:57.80  真下投げで多分届くと思う。
H2881  02:33:56.58–02:34:01.22  真下投げで多分届くと思う、ま、下向いて左クリックで普通に投げたら、
C2771  02:33:57.80–02:34:01.96  真下向いて左クリックで普通に投げたら多分届くと思うな。
```

#### T02:34

```text
H2882  02:34:01.22–02:34:03.14  多分届くと思うなマジ?
C2772  02:34:02.52–02:34:02.92  マジ?
C2773  02:34:04.68–02:34:06.84  試さないとわかんないけど、ワンチャンあるかもぐらい。
H2883  02:34:04.90–02:34:07.86  試さないとわかんないけど、ワンチなるかもぐらい試さないとわかんない。
C2774  02:34:07.00–02:34:07.96  試さないとわかんないけど。
H2884  02:34:07.94–02:34:10.02  それできたらめちゃくちゃ暑いけどな。
C2775  02:34:07.96–02:34:09.88  それできたらめちゃくちゃ熱いけどな。
C2776  02:34:09.88–02:34:10.28  熱い。
H2885  02:34:10.18–02:34:10.82  暑い。
C2777  02:34:10.76–02:34:11.32  うーん。
H2886  02:34:10.98–02:34:11.38  うん
C2778  02:34:12.28–02:34:15.00  あとなんか集まる場所、警察ワンチャン決めてるから、
H2887  02:34:12.34–02:34:15.22  あとなんか集まる場所、検査ワンチャン決めてるから、
H2888  02:34:15.22–02:34:16.18  もう決めてる場所に
C2779  02:34:15.24–02:34:19.48  決めてる場所にあのトホラークでグレを投げに行くっていう悪徳。
H2889  02:34:16.87–02:34:19.35  あの徒歩ラークでグレを投げに行くっていう悪徳
C2780  02:34:19.88–02:34:23.16  いや、まあ、ぶっちゃけ、まあ、それだよな。
H2890  02:34:20.95–02:34:23.11  ぶっちゃけまそれだよね。
H2891  02:34:23.35–02:34:24.95  下がやばいみたいな話してなかった?
C2781  02:34:24.76–02:34:29.24  車やったんだけど、ヘリ見てる速度的にヘリで見てるから先に配置を。
H2892  02:34:26.39–02:34:29.83  ヘリ見てる速度的にヘリで見てるから先に配置を。
H2893  02:34:29.91–02:34:30.15  うんで
C2782  02:34:30.44–02:34:32.68  で、決めてで時間をセラッシュ。
H2894  02:34:30.95–02:34:34.39  決めて時間をすらしよう実際めっちゃ強いんだよね、
C2783  02:34:33.00–02:34:34.28  実際めっちゃ強いんだよね、これ。
H2895  02:34:34.39–02:34:34.87  これ。
C2784  02:34:34.92–02:34:40.28  ヘリ、ヘリから降りるときって、グレとか武器とかって打てたりするんですか、
H2896  02:34:35.19–02:34:40.47  ヘリヘリから降りる時ってグレとか武器とかって打てたりするんすか?
C2785  02:34:40.28–02:34:40.60  グレ。
H2897  02:34:40.47–02:34:42.87  グレート後部座席のさ、開いてるところある
C2786  02:34:40.68–02:34:42.92  後部座席のさ、空いてるところあるじゃん。
H2898  02:34:42.87–02:34:43.35  じゃん。
C2787  02:34:43.32–02:34:44.28  あれはできる。
H2899  02:34:43.43–02:34:44.79  うんあれはできる。
C2788  02:34:45.96–02:34:46.04  あ
C2789  02:34:47.08–02:34:47.16  あ。
C2790  02:34:47.16–02:34:48.12  ええ、あそこ。
C2791  02:34:48.12–02:34:49.08  落ちながら無理ですか。
H2900  02:34:48.28–02:34:49.64  落ちながらは無理すか?
C2792  02:34:49.80–02:34:51.08  落ちながら出す。
H2901  02:34:50.12–02:34:51.56  落ちながら出す?
C2793  02:34:51.80–02:34:53.80  落ちながらグレのピン抜くみたいな。
H2902  02:34:52.04–02:34:53.96  落ちながらグレのピン抜くみたいな。
C2794  02:34:54.04–02:34:54.68  うわ、どうなんだろう。
H2903  02:34:54.12–02:34:54.92  うわ、どうなんだろう。
C2795  02:34:54.92–02:34:56.04  え、自爆特攻ってこと。
H2904  02:34:55.00–02:34:56.28  え、自爆特攻ってこと?
C2796  02:34:56.36–02:34:57.32  理論上できそう。
H2905  02:34:56.52–02:34:59.88  理論上できそうなんかあそこもうなんか
C2797  02:34:57.80–02:34:58.84  なんかあそこ。
C2798  02:34:59.16–02:35:03.88  もうなんか集まるの決まって10台くらい集まってからみんなで用意ドン行ってるから
```

#### T02:35

```text
H2906  02:35:00.52–02:35:04.28  集まるの決まって10台くらい集まってからみんなで用意ドン行ってるから、
C2799  02:35:04.44–02:35:08.92  あそこの真上にヘリ飛ばしてもらってあの1人グレー持ちながら
H2907  02:35:04.60–02:35:06.92  あそこの真上にヘリ飛ばしてもらって、
H2908  02:35:07.56–02:35:09.08  あの1人グレ持ちながら
H2909  02:35:09.88–02:35:12.44  落ちてヘリでそこ突っ込むのが悪いかも。
C2800  02:35:10.28–02:35:11.88  ヘリでそこ突っ込むが丸いかも
C2801  02:35:13.56–02:35:14.36  結局ね
H2910  02:35:13.88–02:35:14.60  結局ね
C2802  02:35:15.64–02:35:21.08  よしやるかグレーヘリ落とすみたいなね確かにヘリ1台とパソコン10台のトレードや
H2911  02:35:15.72–02:35:16.84  よしやるか。
H2912  02:35:17.66–02:35:19.02  ヘリ落とすみたいなね。
H2913  02:35:19.10–02:35:21.66  確かにヘリ1台とパトカー10台のトレードや。
H2914  02:35:21.74–02:35:22.14  うん
C2803  02:35:23.16–02:35:28.28  それが一番丸いかもそのヘリがもう完全になくなっちゃうのは惜しくないの?
H2915  02:35:23.34–02:35:27.10  それが一番でもそのヘリがもう完全になくなっちゃうのは
H2916  02:35:27.90–02:35:28.94  惜しくないの?
C2804  02:35:30.06–02:35:33.66  まあでもそれでケースは10台持っててくれたら10台ぐらい破壊できるんだったら全
H2917  02:35:30.06–02:35:34.62  までもそれで計算10台持ってからもう10台ぐらい破壊できるんだったら全然いいけどね。
C2805  02:35:33.66–02:35:33.97  然いいけどね。
C2806  02:35:34.70–02:35:36.30  それより範囲広いな。
H2918  02:35:34.78–02:35:39.18  自分より範囲広いみんな買ってヘリ8台とか申請してもいいかもね。
C2807  02:35:36.46–02:35:38.70  みんな買ってヘリ8台とか申請してもいいかもね。
C2808  02:35:39.18–02:35:40.22  ケースはありなんだ。
H2919  02:35:39.26–02:35:40.38  え、それありなんだ
C2809  02:35:41.42–02:35:41.90  できるかな?
H2920  02:35:41.58–02:35:43.10  できるかな、理論上できるんじゃないかな
C2810  02:35:41.90–02:35:42.86  理論上できるんじゃないかな?
C2811  02:35:43.74–02:35:45.98  実際に最低限の移動ならできるよ、ヘリ。
H2921  02:35:44.06–02:35:45.98  普通に最低限の移動ならできるよ、ヘリ。
H2922  02:35:47.13–02:35:49.53  いや、もし俺も特攻ぐらいならいけそう
C2812  02:35:47.18–02:35:49.26  もしそれも結構ぐらいならいけそう。
C2813  02:35:49.66–02:35:50.94  なんか音入ってきてるかも。
H2923  02:35:50.33–02:35:51.29  帰ってきてるかも。
C2814  02:35:51.26–02:35:52.46  なんか俺は先輩の多分。
H2924  02:35:51.45–02:35:52.81  なんか俺先輩と多分。
C2815  02:35:52.86–02:35:52.94  え?
H2925  02:35:52.89–02:35:55.85  え、ごめんなさい、うちの声だけだから、多分うちの声がうるさいですよね。
C2816  02:35:52.94–02:35:55.66  ごめんなさい、うちの声だけだから、うちの声がうるさいですよね。
C2817  02:35:55.74–02:35:57.90  もうめっちゃ今下げました、音。
H2926  02:35:56.01–02:35:58.09  もうめっちゃ今下げました音
```

#### T02:36

```text
C2818  02:36:00.28–02:36:02.76  メイズ島から真下ぐらいとかはダメ?
H2927  02:36:00.57–02:36:05.69  メイズ島から真下ぐらいとかはだめ行けないらしい届かないのは届かない
C2819  02:36:03.08–02:36:03.48  いけない?
C2820  02:36:03.48–02:36:04.20  届かないらしい。
C2821  02:36:05.08–02:36:05.72  届かないな。
C2822  02:36:05.72–02:36:07.24  起爆時間間に合わないらしい。
H2928  02:36:06.25–02:36:07.77  時間間に合わないらしいヘリから
C2823  02:36:07.24–02:36:07.72  ヘリから。
C2824  02:36:08.44–02:36:09.24  あれ、屋上から。
H2929  02:36:09.85–02:36:15.69  ま東から見てる感じ、後入りで溜まってるところに行くぐらいしか思いつかないなぁ
C2825  02:36:09.96–02:36:15.32  東から見てる感じ、後入りでたまってるところに行くぐらいしか思いつかないな。
C2826  02:36:16.12–02:36:18.36  まあ、ちょっと、腹割りしていい?
H2930  02:36:16.81–02:36:17.05  ちょっと
H2931  02:36:17.93–02:36:18.97  腹割りしていい?
C2827  02:36:19.00–02:36:19.64  お願いします。
H2932  02:36:19.05–02:36:22.73  うん、はいこの作業が足したいんだったら座学なしは無理かも、
C2828  02:36:19.64–02:36:22.44  この坂を渡したいんだったら、座学なしは無理かも、
C2829  02:36:22.44–02:36:23.40  配信会での。
H2933  02:36:22.73–02:36:26.57  配信会でのこのあれだと、うん、うん、いや、
C2830  02:36:23.72–02:36:24.68  このあれだと。
C2831  02:36:25.72–02:36:27.24  いや、ちょっと分かる。
H2934  02:36:26.57–02:36:27.77  ちょっとわかる。
C2832  02:36:28.04–02:36:28.76  いや、そうだね。
H2935  02:36:28.09–02:36:29.37  いや、そうだねなんか
C2833  02:36:29.00–02:36:31.32  なんか、準備の時間もそうだし。
H2936  02:36:30.01–02:36:33.69  準備の時間もそうだし、こう来たらこうするとか、
C2834  02:36:32.14–02:36:34.78  こう来たらこうするとかこう打つみたいなのが
H2937  02:36:33.69–02:36:34.57  こう打つみたいなのが
C2835  02:36:36.38–02:36:40.06  配置決めてもそこでどういうことが起きるか分かんないよね
H2938  02:36:36.65–02:36:40.73  配置決めても、まあ、そこでどういうことが起きるかわかんないよね。
H2939  02:36:40.81–02:36:41.93  ああ、そうだね
C2836  02:36:41.10–02:36:44.94  まあそうだねサーバーニスももうあと2日今日のぞいたら
H2940  02:36:42.65–02:36:45.61  サーバーニスももうあと2日、今日除いたらうん
C2837  02:36:45.90–02:36:49.18  3日からちょっとどうして柴原もいなくなるんだよね多分ね
H2941  02:36:46.17–02:36:48.97  3からちょっとどうしで柴原もいなくなるんだよね、
H2942  02:36:48.97–02:36:49.29  多分ね。
C2838  02:36:49.50–02:36:53.18  明日あさってがいない最終日帰ってくるそうっていうのと、
H2943  02:36:49.77–02:36:53.45  明日明後日がいない、最終日帰ってくるそうっていうのと、
C2839  02:36:53.18–02:36:56.62  あの僕配置考えたりとかできる限りはしてるんだけど僕も
H2944  02:36:53.45–02:36:56.33  あの、僕配置考えたりとか、まあ、できる限りはしてんだけど、
H2945  02:36:56.41–02:36:59.77  僕も最初に言ったと思うんだけど、時間がそんなになくて、
C2840  02:36:56.94–02:36:59.26  最初に言ったと思うんだけど時間がそんなにないくて
C2841  02:36:59.66–02:37:02.14  睡眠時間削って無理やりやるみたいなしか無理で
H2946  02:36:59.77–02:37:01.69  睡眠時間削って無理やりやるみたいなのしか
```

#### T02:37

```text
H2947  02:37:01.93–02:37:05.45  無理で、そうだよね、最初入れないって言ってたもんね、
C2842  02:37:02.78–02:37:05.74  そうだよね最初入れないって言ってたもんねかなりね全然そう
H2948  02:37:05.45–02:37:07.13  全然そうだから、その
C2843  02:37:06.42–02:37:12.10  だからその何だろう何が悪いとかっていうのもみんなで座学してみんなでやるとかじゃないと
H2949  02:37:07.93–02:37:10.97  なんだろう、何が悪いとかってのもみんなで座学して、
H2950  02:37:10.97–02:37:12.65  みんなでやるとかじゃないと、
C2844  02:37:13.69–02:37:15.70  時間的にもうきついのかも
H2951  02:37:13.85–02:37:16.25  時間的にもうきついのかも。
H2952  02:37:16.89–02:37:19.13  まあ、そう忙しい時期だと思うからさ、クリスマス年末。
C2845  02:37:17.14–02:37:19.38  忙しい時期だと思うからさクリスマス年末って
C2846  02:37:19.62–02:37:24.02  しかたない部分あると思うのよ裏でできないのはいやまあそれはしょうがないよねほんとに
H2953  02:37:19.92–02:37:22.24  仕方ない部分はあると思うんですよ、裏でできないのは。
H2954  02:37:22.32–02:37:24.48  いや、ま、それはしょうがないよね、本当に。
C2847  02:37:24.98–02:37:29.94  ただ警察実際強いやり方してるからそれに合わせてこっちがどうするみたいなのを
H2955  02:37:25.12–02:37:30.24  ただ警察実際強いやり方してるから、それに合わせてこっちがどうするみたいなのを
C2848  02:37:31.54–02:37:32.50  いろいろやるのが
H2956  02:37:31.68–02:37:33.04  色々やるのが、
C2849  02:37:34.18–02:37:39.06  どうしても時間は配信外の時間になっちゃうからどうするかは決めたいかも
H2957  02:37:34.32–02:37:37.44  どうしても時間は配信外の時間になっちゃうから、
H2958  02:37:37.76–02:37:39.60  どうするかは決めたいかも。
C2850  02:37:40.08–02:37:43.28  すいません今来たものなんですけどいいですか喋ってもいいです
H2959  02:37:40.24–02:37:42.24  すいません、今来たものなんですけど、いいですか、
H2960  02:37:42.24–02:37:42.88  喋っても。
H2961  02:37:42.96–02:37:44.72  はい、いいですよ。
C2851  02:37:44.40–02:37:49.20  よ今のは何言ったって聞いてもいいですかメイズかメイズか
H2962  02:37:45.36–02:37:47.52  今のは何言ったって聞いてもいいですか?
H2963  02:37:47.76–02:37:48.16  いいですか?
H2964  02:37:49.04–02:37:52.40  みずかんなんか俺ら、ま、多分、その
C2852  02:37:49.92–02:37:57.20  何か俺らまあ多分その予約できるできないもあると思うんですけどみんなその座学
H2965  02:37:53.04–02:37:55.44  予約できるできないもあると思うんすけど、
H2966  02:37:56.08–02:37:57.28  みんなその座学
C2853  02:37:58.32–02:38:01.12  どうしても忙しい人とか来れない人とかもいると思うんで
H2967  02:37:58.40–02:38:01.36  どうしても忙しい人とか来れない人とかもいると思うんで
```

#### T02:38

```text
C2854  02:38:01.92–02:38:06.48  なんか大型5個ぐらいあるからその中の一つに絞ってあとの
H2968  02:38:02.00–02:38:05.52  なんか大型5個ぐらいあるから、そん中の一つに絞って、
H2969  02:38:06.16–02:38:06.80  後の
C2855  02:38:07.36–02:38:11.52  3日間ぐらいやっぱ成功したいじゃないですかどれか確かにね
H2970  02:38:07.44–02:38:10.24  3日間ぐらい、やっ、やっぱ成功したいじゃないですか、
H2971  02:38:10.24–02:38:10.96  どれか。
H2972  02:38:11.04–02:38:12.08  確かにね、うん
C2856  02:38:13.44–02:38:16.64  なんで俺ら結構やっぱパシの座学とかはやってたんで。
H2973  02:38:13.60–02:38:16.64  なんで、俺ら結構やっぱパシの座学とかはやってたんで。
C2857  02:38:17.20–02:38:18.16  うんうんうん。
C2858  02:38:18.56–02:38:20.00  パシ一点突破で。
H2974  02:38:18.70–02:38:23.98  パシ1点突破で1個なんか決めて、何回もやってみるのがいいかな。
C2859  02:38:20.32–02:38:23.68  一個なんか決めて、何回もやってみるのがいい。
C2860  02:38:23.68–02:38:25.44  素材もそんなないしな。
H2975  02:38:24.14–02:38:26.86  素材もそんなないしなと思ったんですけど
C2861  02:38:25.84–02:38:26.32  うん。
C2862  02:38:26.72–02:38:28.08  そうそう。
C2863  02:38:28.08–02:38:28.64  わかる。
C2864  02:38:29.60–02:38:31.12  なんか成功はさせたい。
H2976  02:38:29.74–02:38:31.58  なんか成功はさせたい。
C2865  02:38:31.92–02:38:33.20  うん、そうだね。
H2977  02:38:32.06–02:38:33.66  うん、そうだね。
C2866  02:38:34.15–02:38:39.12  え、次パシだから、パシやって、で、座学もちょっとパシ詰めて、
H2978  02:38:34.46–02:38:39.42  次パシだからパシやって、で、座学もうちょっとパシ詰めて、
C2867  02:38:39.20–02:38:40.48  残り二日でパシ。
H2979  02:38:39.42–02:38:40.54  残り2日でパシ
C2868  02:38:41.44–02:38:43.60  攻略目指すとかだとダメなの、なんか。
H2980  02:38:41.58–02:38:45.02  攻略目指すとかだとダメなのなんか1個だけでもいいからっていうのだっ。
C2869  02:38:45.16–02:38:51.88  現実的に警察の連動が一番高く感じたのってパスだったから
H2981  02:38:45.55–02:38:47.63  現実的に、その警察
H2982  02:38:48.27–02:38:52.03  の練度が一番高く感じたのって、多分パスだったから
C2870  02:38:53.48–02:38:54.76  ユニオンじゃない?
H2983  02:38:53.63–02:38:54.91  ユニオンじゃユニオンじゃない?
H2984  02:38:54.99–02:38:57.07  そうなのさユニオンかユニオンだ。
C2871  02:38:55.64–02:38:56.84  ユニオンかユニオンだ
C2872  02:38:58.76–02:39:02.76  だから一番慣れてなさそうな
H2985  02:38:58.83–02:38:58.99  だから
H2986  02:38:59.95–02:39:00.43  一番
```

#### T02:39

```text
H2987  02:39:01.07–02:39:02.99  なんか慣れ、慣れてなさそうな
C2873  02:39:06.04–02:39:11.24  ああどこ行く何だろうな慣れてなさそうなは
H2988  02:39:07.87–02:39:08.35  んだろうな
H2989  02:39:09.87–02:39:14.99  慣れてなさそうなはさすぎるな多分貨物線とかだろうけど、
C2874  02:39:12.36–02:39:16.12  多分貨物船とかだろうけど貨物船はそもそも何か
H2990  02:39:14.99–02:39:16.59  貨物船はそもそもなんか
H2991  02:39:17.62–02:39:18.74  うーん、ど
C2875  02:39:20.50–02:39:21.30  赤も一番
H2992  02:39:20.66–02:39:24.82  赤も一番赤もめっちゃ難しいって言ってた。
C2876  02:39:22.58–02:39:24.34  難しいって言ってた。
C2877  02:39:24.82–02:39:27.30  っていうか慣れてる慣れてないを考えるより、
H2993  02:39:24.98–02:39:27.70  ていうか、慣れてる慣れてないを考えるより、
C2878  02:39:27.70–02:39:28.50  俺らが
H2994  02:39:27.86–02:39:28.58  俺らが
C2879  02:39:30.50–02:39:32.82  多分ね警察慣れてる慣れてないってより、
H2995  02:39:30.66–02:39:32.98  多分ね、警察慣れてる慣れてないってより、
C2880  02:39:32.82–02:39:38.90  俺らがどう動くかをちゃんと把握しきってないことが失敗の原因になっちゃったりするから
H2996  02:39:32.98–02:39:36.90  俺らがどう動くかをちゃんと把握しきってないことが、
H2997  02:39:36.90–02:39:39.30  その失敗の原因になっちゃったりするから。
H2998  02:39:39.46–02:39:39.70  うん
C2881  02:39:40.26–02:39:46.98  同じ場所を何回もこするの方が成功率は高い気はする今のメイズ見れてないからあれな
H2999  02:39:40.50–02:39:43.38  同じ場所を何回もこするの方が
H3000  02:39:44.02–02:39:44.90  成功率は高い。
H3001  02:39:45.43–02:39:46.87  いや、ちょっと今のメイズ見れてないから、
H3002  02:39:46.87–02:39:47.11  あれな。
H3003  02:39:47.19–02:39:49.99  えっと、メイズはそもそもあのさ、
C2882  02:39:49.06–02:39:49.62  んだけど。
C2883  02:39:50.78–02:39:52.06  練習そばあるじゃん。
H3004  02:39:50.95–02:39:52.47  練習そばあるじゃん、
C2884  02:39:52.94–02:39:55.58  メイズって練習そばシャッター開いてないからさ。
H3005  02:39:53.19–02:39:55.59  メイズって練習そばシャッター開いてないからさ
C2885  02:39:56.69–02:39:58.30  確かにシャッターのとこはね、バカそう。
H3006  02:39:56.87–02:39:58.15  確かにシャッターんとこはね、パス。
C2886  02:39:58.30–02:40:01.34  そういうのがあるから見に行けないとこあるけど。
H3007  02:39:58.31–02:40:01.59  そう、そういうのがあるから、見に行けないとこあるけど。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 02:40–02:50

[02:40](#t0240) · [02:41](#t0241) · [02:42](#t0242) · [02:43](#t0243) · [02:44](#t0244) · [02:45](#t0245) · [02:46](#t0246) · [02:47](#t0247) · [02:48](#t0248) · [02:49](#t0249)

#### T02:40

```text
C2887  02:40:03.02–02:40:03.58  あ、そうなんだ。
H3008  02:40:03.03–02:40:03.91  あ、そうなんだ。
C2888  02:40:04.54–02:40:07.18  パシはさ、たぶんはい、はい。
H3009  02:40:04.79–02:40:07.19  パッシはさ、多分はいはい
C2889  02:40:07.98–02:40:08.22  ちょっと、
H3010  02:40:08.15–02:40:08.47  ちょっと
C2890  02:40:09.26–02:40:12.21  この話、たぶん僕11時だけど、絶対11時に終わんないじゃん。
H3011  02:40:09.43–02:40:12.79  この話、多分僕11だけど、絶対11で終わんないじゃん。
C2891  02:40:12.62–02:40:13.90  ああ、確かに。
H3012  02:40:13.35–02:40:13.99  ああ、確かに。
C2892  02:40:13.90–02:40:16.54  一回、赤毛の潰し行って終わったけど、
H3013  02:40:14.15–02:40:15.27  1回赤毛の潰し
C2893  02:40:17.98–02:40:18.30  どういうこと?
C2894  02:40:18.30–02:40:19.18  どういうこと?
H3014  02:40:19.13–02:40:21.85  でも、終わってからも金井さんはいないんじゃないの?
C2895  02:40:19.18–02:40:21.34  でも終わってからも、かなえさんはいないんじゃないの?
C2896  02:40:22.46–02:40:23.26  あ、綾野やってんの?
H3015  02:40:22.49–02:40:23.61  あ、彩乃やってんのに。
C2897  02:40:23.26–02:40:23.50  確かに。
H3016  02:40:23.69–02:40:23.85  うん。
C2898  02:40:23.82–02:40:24.70  連絡来た。
H3017  02:40:24.01–02:40:24.57  連絡来た。
H3018  02:40:24.65–02:40:25.37  行かなきゃね。
C2899  02:40:25.26–02:40:25.50  うん。
H3019  02:40:25.45–02:40:26.01  うん。
C2900  02:40:26.14–02:40:26.70  あ、やばいと。
H3020  02:40:26.25–02:40:28.65  行かないとあれ、エアドラ行くの?
C2901  02:40:27.02–02:40:28.78  あれ、なんか、これ、エアドル行くの、これ。
C2902  02:40:30.30–02:40:30.94  お願い。
H3021  02:40:30.57–02:40:31.05  お願い。
C2903  02:40:31.58–02:40:31.98  お願いします。
C2904  02:40:32.06–02:40:32.86  パシやりたい。
H3022  02:40:32.17–02:40:33.21  パスやりたい。
H3023  02:40:33.29–02:40:35.21  え、なんかえ、これエアドル行くの?
C2905  02:40:33.58–02:40:35.02  え、これ、エアドル行くの。
C2906  02:40:35.66–02:40:36.14  オッケー。
H3024  02:40:35.69–02:40:38.33  オッケー赤ギャンとタイマンやるらしい。
C2907  02:40:36.14–02:40:37.98  赤ギャンとタイマンやるらしい。
C2908  02:40:38.06–02:40:40.14  あ、ね、赤ギャンぶっ殺してから考え。
H3025  02:40:38.73–02:40:40.89  赤ギャンぶっ殺してから考えok
C2909  02:40:40.46–02:40:41.10  オッケー。
C2910  02:40:42.22–02:40:43.18  ごめんね、話ぶっかけて。
H3026  02:40:42.33–02:40:43.45  ごめんね、話ぶっすぎて。
C2911  02:40:43.50–02:40:45.18  武器はあるのか。
C2912  02:40:45.26–02:40:46.14  緑か。
C2913  02:40:46.54–02:40:47.34  おまじ好き放題。
C2914  02:40:47.50–02:40:48.06  好き放題。
C2915  02:40:49.26–02:40:49.74  お願いします。
C2916  02:40:49.74–02:40:54.22  緑の中に全部入ってんのか。
H3027  02:40:52.45–02:40:54.53  そっか、緑の中に全部入ってんのか。
C2917  02:40:54.70–02:40:55.82  もう装備品はここで。
H3028  02:40:54.85–02:40:56.05  もう装備品はあっこで。
C2918  02:40:55.82–02:40:56.22  ごめんね。
C2919  02:40:58.04–02:41:01.64  ごめんみんな忙しいじゃあラムがあったらあっちに展
```

#### T02:41

```text
C2920  02:41:03.00–02:41:04.84  開があったら聞いて何
C2921  02:41:05.88–02:41:06.12  何?
C2922  02:41:06.12–02:41:07.08  東島さ
C2923  02:41:08.60–02:41:13.88  東島にいたんだけどさ屋上にうちらさ暇でさ何も起きなくて
H3029  02:41:08.85–02:41:11.33  東塔に行ったんだけどさ、屋上に。
H3030  02:41:11.49–02:41:14.29  うちらさ、暇でさ、何も起きなくて、
C2924  02:41:15.24–02:41:20.04  上にいたんだけどみんなが護送されちゃった辺りにさラム落ちちゃったのまた
H3031  02:41:15.49–02:41:17.89  上にいたんだけど、まあ、みんなが護送されちゃっ
H3032  02:41:18.39–02:41:20.47  あたりにサラム落ちちゃったのまた。
H3033  02:41:20.55–02:41:21.27  うん。
C2925  02:41:21.24–02:41:26.76  そしたらねプール着地してねアーマー半分削れでね生きたのえっすごいヤバくない?
H3034  02:41:21.43–02:41:24.95  そしたらね、プール着地してね、アーマン半分削れでね、
H3035  02:41:24.95–02:41:25.59  生きたの。
H3036  02:41:25.67–02:41:26.95  え、すごいやばくない?
H3037  02:41:27.19–02:41:27.51  マジ?
H3038  02:41:28.47–02:41:29.83  みんなが撮り終わったから撮ろう
C2926  02:41:30.98–02:41:34.89  東島からは全部の警察の張り付きも見えてたし、
H3039  02:41:31.27–02:41:35.19  東塔からは全部の警察の張り付きも見えてたし、
C2927  02:41:35.46–02:41:38.02  車で突っ込む姿も見えてたんだけど、
H3040  02:41:35.67–02:41:41.59  車で突っ込む姿も見えてたんだけど、警察が車止めてる場所全部射程外で、
C2928  02:41:38.10–02:41:45.22  警察が車止めてる場所全部射程外で体丸さらしされて余裕な顔されてた。
H3041  02:41:41.67–02:41:43.11  もうから体丸さら
H3042  02:41:43.11–02:41:47.11  しされて余裕な顔されてたって言葉が聞こえてきたんだけど。
C2929  02:41:45.22–02:41:46.81  リスケって言葉は聞こえてきたんだけど。
C2930  02:41:46.81–02:41:49.62  リスケだリスケ。
C2931  02:41:49.86–02:41:51.06  リスケみたいな。
H3043  02:41:50.20–02:41:50.52  ビスケ
C2932  02:41:51.06–02:41:52.10  リスケか。
H3044  02:41:51.40–02:41:52.44  かビスケか
C2933  02:41:53.30–02:41:53.86  リスケか。
H3045  02:41:53.56–02:41:54.76  遠足また今度か
C2934  02:41:53.86–02:41:54.42  また今度か。
C2935  02:41:55.62–02:41:56.02  違う違う。
H3046  02:41:55.72–02:41:56.28  違う違う
C2936  02:41:58.02–02:41:59.78  誰かFMGの拡張いっぱい持ってってない?
H3047  02:41:58.04–02:42:00.36  誰かsmcの拡張をいっぱい持ってってない?
```

#### T02:42

```text
C2937  02:42:00.92–02:42:02.12  持ってない。
H3048  02:42:01.16–02:42:02.68  持ってない。
C2938  02:42:02.76–02:42:03.80  でももうなくなったかも。
H3049  02:42:02.76–02:42:03.96  いやでももうなくなったかも。
C2939  02:42:03.80–02:42:04.76  ガチ売り切れかこれ。
H3050  02:42:04.04–02:42:06.20  ガチ売り切れかこれ、普通になくなった?
C2940  02:42:04.84–02:42:05.72  普通になくなった?
C2941  02:42:07.16–02:42:08.60  え、一番下の方にあるよ。
H3051  02:42:07.16–02:42:08.68  え、1番下の方にあるよ。
C2942  02:42:08.68–02:42:08.84  え?
H3052  02:42:08.76–02:42:10.84  え、いや、4段目にある4段目。
C2943  02:42:09.00–02:42:10.60  いや、4段目にある、4段目。
C2944  02:42:10.68–02:42:11.24  4段目かこれ。
C2945  02:42:11.40–02:42:12.68  僕が見て、僕の目が。
H3053  02:42:12.28–02:42:14.76  僕の目が4段あれサプレッサでしょ?
C2946  02:42:12.68–02:42:13.40  4段目かこれ。
C2947  02:42:13.40–02:42:13.64  あれ?
C2948  02:42:13.64–02:42:14.60  サプレッサーでしょ?
C2949  02:42:15.00–02:42:15.80  違う、まだ原因。
C2950  02:42:16.20–02:42:16.92  あ、角間が。
H3054  02:42:16.36–02:42:17.24  あ、角膜か。
C2951  02:42:16.92–02:42:17.16  角
H3055  02:42:17.48–02:42:18.76  もう1回次こっちが
C2952  02:42:19.24–02:42:19.64  間が。
H3056  02:42:20.12–02:42:20.52  やる時じゃ
C2953  02:42:21.00–02:42:21.40  ないな。
H3057  02:42:21.38–02:42:21.86  ないな
C2954  02:42:21.40–02:42:21.96  うん。
C2955  02:42:23.32–02:42:25.16  いや、みんなならうまくクラフトできるか。
H3058  02:42:23.78–02:42:25.38  みんなならうまくクラフトできるか。
C2956  02:42:25.32–02:42:25.88  いや、僕やった。
H3059  02:42:25.46–02:42:27.38  いや僕個人の支援でさ
C2957  02:42:25.96–02:42:28.60  個人の支援でさ、やることはいけない。
C2958  02:42:28.60–02:42:29.16  僕誰だ?
H3060  02:42:28.74–02:42:29.46  僕誰だ?
C2959  02:42:29.80–02:42:31.24  僕誰だ?
C2960  02:42:31.46–02:42:31.78  お願いします。
C2961  02:42:32.82–02:42:34.50  まとめて作っといちゃって、三百個、四百個。
H3061  02:42:32.90–02:42:34.74  まとめて作っといちゃって300公園中。
C2962  02:42:34.82–02:42:36.10  ごめん、ごめん、ごめん。
H3062  02:42:35.06–02:42:35.70  ごめん、ごめんね
C2963  02:42:36.50–02:42:37.62  あ、いや、あの、あれは大丈夫。
H3063  02:42:37.22–02:42:39.62  あれは大丈夫、角膜が使うダイヤはカスだから大丈夫。
C2964  02:42:37.62–02:42:39.30  ここまで使うダイヤはカスだから大丈夫。
C2965  02:42:39.86–02:42:40.50  まあまあまあまあ。
H3064  02:42:39.94–02:42:42.02  まあまあまあまあまあ本当ごめん、ほんとごめん。
C2966  02:42:40.82–02:42:41.94  本当ごめん、本当ごめん。
C2967  02:42:41.94–02:42:43.14  また今度やろうぜ。
H3065  02:42:42.10–02:42:43.46  また今度やろうぜ。
C2968  02:42:43.46–02:42:44.18  また今度やろう。
H3066  02:42:43.54–02:42:44.34  また今度やろう。
C2969  02:42:44.34–02:42:45.06  本当ごめんね。
H3067  02:42:44.50–02:42:45.14  ほんとごめんね
C2970  02:42:46.82–02:42:48.58  じゃあ、もう一回さっきの話、再開する。
H3068  02:42:46.90–02:42:48.82  じゃもう1回さっきの話再開する?
C2971  02:42:50.74–02:42:52.50  じゃあ、パッシュの話するか。
H3069  02:42:51.46–02:42:52.66  パスの話するか。
C2972  02:42:53.14–02:42:53.70  はい。
H3070  02:42:53.46–02:42:54.42  はい。
```

#### T02:43

```text
C2973  02:43:00.26–02:43:02.26  オレンジに聞き込みもしたい。
H3071  02:43:00.50–02:43:02.82  オレンジに聞き込みもしたい。
C2974  02:43:03.12–02:43:04.32  警察がどう来るか。
H3072  02:43:03.30–02:43:04.90  警察がどう来るか。
C2975  02:43:06.00–02:43:08.23  僕はちょっと先にじゃあ抜けちまおうかな。
H3073  02:43:06.18–02:43:08.82  僕はちょっと先にじゃあ抜けちまおうかな。
C2976  02:43:08.96–02:43:10.08  お疲れ様でした。
H3074  02:43:09.14–02:43:10.58  お疲れ様でした。
C2977  02:43:12.40–02:43:13.20  頑張ってね。
H3075  02:43:12.66–02:43:13.54  頑張ってね。
C2978  02:43:13.52–02:43:14.24  頑張るよ。
H3076  02:43:13.62–02:43:14.26  頑張るよ。
C2979  02:43:14.24–02:43:14.80  頑張るよ。
H3077  02:43:14.42–02:43:15.06  頑張るよね
C2980  02:43:15.68–02:43:17.36  またね、あさってにお会いしましょう。
H3078  02:43:15.86–02:43:17.46  またね、明後日にお会いしましょう。
C2981  02:43:17.36–02:43:18.72  あ、お疲れ様。
H3079  02:43:17.54–02:43:18.42  あ、頑張って先生。
H3080  02:43:18.50–02:43:19.14  お疲れ様。
H3081  02:43:19.22–02:43:19.46  はい。
C2982  02:43:19.68–02:43:21.04  明日まるまるいないんだ。
H3082  02:43:19.78–02:43:21.06  明日まるまるいないんだ。
C2983  02:43:21.92–02:43:23.36  明日あさってまるまるいないんじゃないか。
H3083  02:43:22.12–02:43:23.56  明日明後日まるまるんじゃない?
C2984  02:43:23.76–02:43:25.04  明日って休みじゃないの。
H3084  02:43:24.04–02:43:25.72  明日って休みじゃないの?
C2985  02:43:26.24–02:43:26.64  いや、もう。
H3085  02:43:26.36–02:43:29.88  いや、休みじゃない休みじゃん、休みの日もうないかな。
C2986  02:43:27.28–02:43:27.84  休みじゃん。
C2987  02:43:27.84–02:43:29.60  休みの日もうないかな。
C2988  02:43:29.84–02:43:30.24  もうないよ。
H3086  02:43:29.96–02:43:30.44  もうないよね。
C2989  02:43:30.32–02:43:31.12  あ、なくなったんだ。
H3087  02:43:30.60–02:43:34.12  なくなったんだあ、ちなみに私明日いません。
C2990  02:43:31.68–02:43:33.52  あ、ちなみに私、明日いません。
C2991  02:43:34.64–02:43:36.08  じゃあ2人いないから
H3088  02:43:34.76–02:43:36.12  あ、2人いないから。
H3089  02:43:36.28–02:43:38.44  休みだと思ってたから予定入れちゃった。
C2992  02:43:37.12–02:43:43.84  11人かフルでいてフルでいて11人だねうん
H3090  02:43:39.56–02:43:41.88  11人かフルでいて。
H3091  02:43:42.20–02:43:43.88  フルでいて、11人だね。
C2993  02:43:47.44–02:43:54.32  ということでまあでも別に1人呼んで13人申請もいけるよねうちは主体性を持つのむずいね
H3092  02:43:48.52–02:43:52.20  までも別に1人呼んで13人申請もいけるよね。
H3093  02:43:53.30–02:43:54.66  主体性を持つのむずいね
C2994  02:43:55.68–02:43:59.92  私たちはうん何か自分より絶対に知識あってうまい
H3094  02:43:55.86–02:43:56.74  私たちは。
H3095  02:43:56.82–02:44:00.90  うん、なんか自分より絶対に知識あってうまい人がいるから、
```

#### T02:44

```text
C2995  02:44:00.08–02:44:04.48  人がいるから自分が主体性持っちゃいけないって思うめっちゃ分かる分かる
H3096  02:44:00.90–02:44:03.06  自分が主体性持っちゃいけないって思う。
H3097  02:44:03.14–02:44:04.66  めっちゃわかるわかる
C2996  02:44:06.28–02:44:08.76  何か聞いてからとかはできるけど、
H3098  02:44:06.42–02:44:09.14  なんか聞いて提案とかはできるけど、
C2997  02:44:10.44–02:44:14.76  じゃあこうしようみたいな先導ができないけど、
H3099  02:44:10.58–02:44:13.94  じゃあこうしようみたいな先導ができない
H3100  02:44:14.58–02:44:15.62  けど、それを
C2998  02:44:14.76–02:44:15.32  それを
C2999  02:44:16.68–02:44:18.36  やれたらすごい楽だよね。
H3101  02:44:16.90–02:44:19.38  やれたらすごい楽だよね、やっぱ。
C3000  02:44:18.44–02:44:18.84  やっぱ。
C3001  02:44:20.04–02:44:27.64  あれは何かさ自分たちが与えられたさ配置で回せるようにしたらいいんちゃう
H3102  02:44:20.18–02:44:20.74  あれは
H3103  02:44:21.73–02:44:24.85  なんかさ、自分たちが与えられたさあ配置
H3104  02:44:25.81–02:44:28.13  で回せるようにしたらいいんじゃいい
H3105  02:44:29.57–02:44:32.45  そうなんかそう、分かってることを教えるのもできるし、
C3002  02:44:29.72–02:44:32.20  何か分かってることを教えるのもできるし、
C3003  02:44:32.20–02:44:35.00  配置を考えるのもまあできるんだけど
H3106  02:44:32.45–02:44:35.17  配置を考えるのもまあできるんだけど
C3004  02:44:35.94–02:44:40.90  てかそもそも配置を誰が考えるか決まってなくて配置考えてほしいって話もなくて
H3107  02:44:36.05–02:44:39.01  てか、そもそも配置を誰が考えるか決まってなくて、
H3108  02:44:39.01–02:44:41.41  配置考えて欲しいって話もなくて。
C3005  02:44:41.38–02:44:45.22  確かに配置考える人は誰が考えるみたいなのもなかったな。
H3109  02:44:41.49–02:44:45.33  ま、確かに配置考える人は誰が考えるみたいなもなかった。
C3006  02:44:45.46–02:44:49.62  やる人いないからじゃあもうとりあえず作るわで昨日から作り出したんだけどそもそもね。
H3110  02:44:45.65–02:44:47.89  やる人いないから、じゃあもうとりあえず作るわで
H3111  02:44:47.97–02:44:49.89  昨日から作り出したんだけど、そもそもね。
C3007  02:44:51.31–02:44:53.30  ってなっちゃってるのもなんか良くないか?
H3112  02:44:51.46–02:44:53.94  ってなっちゃってるのも、なんか良くないか?
C3008  02:44:54.02–02:44:55.06  うんうんうん。
H3113  02:44:54.26–02:44:57.70  うん、うん、うん、このみんなも多分誰かに聞く以前に、
C3009  02:44:55.62–02:44:59.54  このみんなも多分誰かに聞く以前にどういう形になってるかわかんないよね。
H3114  02:44:57.70–02:45:00.02  どういう形になってるかわかんないよね。
```

#### T02:45

```text
H3115  02:45:00.18–02:45:01.30  うん、まあ、そうだね
C3010  02:45:00.42–02:45:01.22  まあそうだね。
C3011  02:45:01.95–02:45:04.82  でみんなも多分動こうにも動けないよねおそらくね。
H3116  02:45:02.58–02:45:05.46  みんなも多分動こうにも動けないよね、おそらくね。
C3012  02:45:06.10–02:45:06.42  うん。
H3117  02:45:06.26–02:45:06.66  うん
H3118  02:45:07.46–02:45:10.58  でも、こっちも誰が何を分かってないかが分かってないよね、
C3013  02:45:07.64–02:45:11.48  こっちも誰が何を分かってないかが分かってないんだよね多分そうだよね
H3119  02:45:10.58–02:45:11.38  多分教え
C3014  02:45:12.28–02:45:16.76  うんそうだよねいつももたつく部分は作るんだけどあいやいやい
H3120  02:45:13.30–02:45:13.86  そうだよね。
H3121  02:45:14.18–02:45:16.90  いつももたつく部分は作るんだけど、はいはい
C3015  02:45:17.88–02:45:19.16  みたいなにはなってる
H3122  02:45:17.94–02:45:19.62  みたいなにはなってる。
C3016  02:45:22.52–02:45:27.56  頼りっぱなしですまあいやいやそれはそういいんだけどその
H3123  02:45:22.90–02:45:25.14  頼りっぱなしで妻。
H3124  02:45:25.22–02:45:27.62  あいやいや、それはそういいんだけど、その
C3017  02:45:28.36–02:45:34.84  どうしてもねもたついたりあとやっぱ警察は連携取ってうまいことやってる部分あるからあ
H3125  02:45:28.58–02:45:35.22  どうしてもね、もたつきたり、あとやっぱ警察は連携取ってうまいことやってる部分あるから、
C3018  02:45:35.08–02:45:40.08  あやってガーッていうのもこっちは多分このなんだろうな。
H3126  02:45:35.22–02:45:36.50  ああやってガーってのも。
H3127  02:45:36.58–02:45:36.74  うん
H3128  02:45:37.38–02:45:42.66  こっちは多分このなんだろうなったらエンジョイとガチみたいな感じなのよ
C3019  02:45:40.88–02:45:42.40  エンジョイとガチみたいな感じなのよ。
C3020  02:45:43.20–02:45:44.00  うんうんうん。
C3021  02:45:44.00–02:45:44.96  エンジョイで。
H3129  02:45:44.26–02:45:45.14  エンジョイで
H3130  02:45:46.10–02:45:48.34  でも勝ちたいじゃん、多分やるならうんで
C3022  02:45:46.16–02:45:47.68  でも勝ちたいじゃん、多分やるなら。
C3023  02:45:47.92–02:45:48.80  うんうんうん。
C3024  02:45:48.80–02:45:49.12  でしょう。
H3131  02:45:48.98–02:45:49.22  しょ?
C3025  02:45:50.16–02:45:50.80  と思うから。
H3132  02:45:50.57–02:45:51.05  思うから
C3026  02:45:51.52–02:45:52.80  え、エアドロみんな行ってます。
H3133  02:45:51.69–02:45:53.29  これ、エアドロみんな行ってます?
C3027  02:45:53.12–02:45:53.44  場所。
H3134  02:45:53.37–02:45:53.69  場所
C3028  02:45:53.84–02:45:54.00  あ。
C3029  02:45:54.48–02:45:55.36  ごめ
H3135  02:45:55.45–02:45:55.61  だった
C3030  02:45:56.88–02:45:56.96  ん。
C3031  02:45:56.96–02:45:57.76  分かってくれてる。
H3136  02:45:58.49–02:46:00.81  人いる一人かわいそうに。
C3032  02:45:59.44–02:46:00.32  かわいそうに。
```

#### T02:46

```text
C3033  02:46:00.88–02:46:02.48  そう、でもなんかエアドロ来てるっちゃ来てる。
H3137  02:46:01.53–02:46:04.09  エアドロ来てるっちゃ来てんだそうし、あの、
C3034  02:46:02.64–02:46:04.96  そうし、あの、あれなんだよね、あの。
H3138  02:46:04.09–02:46:04.97  あれなんだよね、あの
C3035  02:46:05.68–02:46:06.08  なんだろう。
H3139  02:46:05.77–02:46:09.29  なんだろう、僕時間ないって最初から言ってるから
C3036  02:46:06.56–02:46:09.28  僕時間ないって最初から言ってるから。
C3037  02:46:09.92–02:46:10.24  その。
C3038  02:46:11.04–02:46:12.32  その、なんだろうな。
H3140  02:46:11.85–02:46:15.29  なんだろうな、僕に任せきりなのもちょっと困る
C3039  02:46:12.76–02:46:15.00  僕に任せきりなのもちょっと困る。
C3040  02:46:15.49–02:46:15.96  うん。
C3041  02:46:16.52–02:46:19.32  部分もあるんで、僕イン結構ギリギリだったりするから。
H3141  02:46:16.57–02:46:19.85  部分もあるので、僕委員結構ギリギリだったりするから。
C3042  02:46:22.52–02:46:23.00  まあ、そうよね。
H3142  02:46:22.76–02:46:27.80  まあそうよねーそうそうあらかじめこっちでなんか仮決めみたいなしといて、
C3043  02:46:23.64–02:46:24.20  そうそうそう。
C3044  02:46:24.28–02:46:27.56  まあ、あらかじめこっちでなんか仮決めみたいなしといて、
C3045  02:46:27.64–02:46:29.16  これどうですかみたいな。
H3143  02:46:27.88–02:46:33.08  これどうですかみたいなうんそのなんかあれを立てといた方が、
C3046  02:46:29.17–02:46:30.04  うん。
C3047  02:46:30.04–02:46:34.04  その、なんかあれを立てといた方が多分楽ってことですよね。
H3144  02:46:33.08–02:46:34.60  多分楽ってことですよね、お、多
C3048  02:46:34.04–02:46:35.08  多分お互い。
H3145  02:46:34.68–02:46:35.16  分お互い。
C3049  02:46:35.08–02:46:35.48  あ、そうそう。
H3146  02:46:35.24–02:46:37.48  あ、そう、これよりこっちの方がいいよっていうのと、
C3050  02:46:35.48–02:46:37.24  これよりこっちの方がいいよっていうのと、
C3051  02:46:37.24–02:46:41.80  一から考えて、これはこうでこうで、だからここはこうしてこうしてって全部説明するのも。
H3147  02:46:37.48–02:46:42.36  1から考えて、これはこうでこうでだからここはこうしてこうしてって全部説明するのも、
C3052  02:46:43.08–02:46:44.44  ちょっと時間的にきつい。
H3148  02:46:43.16–02:46:44.92  ちょっと時間的にきつい。
C3053  02:46:44.76–02:46:46.12  うん。
C3054  02:46:47.60–02:46:48.16  まあそうだよね。
H3149  02:46:47.64–02:46:48.28  まあ、そうだね。
C3055  02:46:48.48–02:46:52.16  かなかなもうそれそれにつきっきりになっちゃってるもんね今ね。
H3150  02:46:48.71–02:46:52.07  カナカのもうそれ、それに付きっきりになっちゃってもんね、
H3151  02:46:52.07–02:46:52.47  今ね。
C3056  02:46:52.40–02:46:53.20  はい一ついいですか?
H3152  02:46:52.55–02:46:53.27  はい、1ついいですか?
C3057  02:46:53.20–02:46:58.32  僕はそのみんなVCR楽しみたいと思うから配信外で一人でやってる
H3153  02:46:53.43–02:46:56.87  僕はそのみんなvcr楽しみたいと思うから、
H3154  02:46:56.87–02:46:58.39  配信外で一人でやってる
```

#### T02:47

```text
C3058  02:47:00.32–02:47:04.48  ことがの方がいいかなと思ってやってたんだけどどうしても説明の手間かかっちゃう
H3155  02:47:00.47–02:47:02.79  ことがの方がいいかなと思ってやってたんだけど、
H3156  02:47:02.87–02:47:05.35  ちょっとどうしても説明の手間かかっちゃうなと。
C3059  02:47:04.72–02:47:05.92  なとは思う。
H3157  02:47:05.43–02:47:05.59  うん
C3060  02:47:07.44–02:47:07.92  そうだよね。
H3158  02:47:07.67–02:47:09.19  そうだよね、ごめんね
C3061  02:47:08.64–02:47:09.12  ごめんね。
C3062  02:47:09.12–02:47:09.28  はい。
C3063  02:47:10.24–02:47:11.12  何ですかウルハさん。
H3159  02:47:10.31–02:47:12.07  何ですか、ウルハイですか?
C3064  02:47:12.16–02:47:12.48  はい。
H3160  02:47:12.39–02:47:15.19  はいま今、パシフィックは、あの、
C3065  02:47:12.72–02:47:18.48  まあ今パシフィックはあのかなえさんがとりあえず考えてくれたやつがあるじゃないですか。
H3161  02:47:15.35–02:47:18.31  金井さんがとりあえず考えてくれたやつがあるじゃないですか。
C3066  02:47:18.96–02:47:19.20  はい。
H3162  02:47:19.19–02:47:21.19  はい、スプレッドシートのやつ。
C3067  02:47:19.20–02:47:20.64  スプレッドシートのやつ。
C3068  02:47:22.28–02:47:29.80  で例えばうちらがサーバールームをやるか否かはちょっと分かってないっていうか、
H3163  02:47:22.47–02:47:27.83  で、ま、例えば、ま、うちらがサーバールームをやるか否か
H3164  02:47:28.79–02:47:31.99  はちょっと分かってないっていうか、多分今決めてないと思うんですけど、
C3069  02:47:29.80–02:47:31.72  多分今決めてないと思うんですけど
H3165  02:47:33.43–02:47:39.11  そのもしーバールームもやるで、メイズももう1回挑戦するとか
C3070  02:47:33.72–02:47:39.08  もしサーバールームもやるで、メイズももう一回挑戦するとか
C3071  02:47:40.20–02:47:43.24  があるなら、えっと担当分けして、
H3166  02:47:40.39–02:47:43.43  があるなら、えっと、担当分けして、
C3072  02:47:44.04–02:47:47.08  あのそれぞれでもうちらって多分みんな
H3167  02:47:44.07–02:47:47.03  あの、それぞれでもうちらって多分みんな
C3073  02:47:47.40–02:47:50.20  みんなっていうかまあほんとに知識ある人が少ないじゃん
H3168  02:47:47.83–02:47:50.23  てかまぁ本当に知識ある人が少ないじゃん。
H3169  02:47:51.14–02:47:55.30  はい、この犯罪をやるにあたって、こういう配置取らなきゃいけないみたいな。
C3074  02:47:51.24–02:47:54.84  この犯罪をやるにあたって、こういう配置取らなきゃいけないみたいな。
C3075  02:47:55.72–02:48:01.88  でも少ない上に期間ももうないから正直有識者に聞くしかないと思うんですよ
H3170  02:47:55.78–02:48:02.26  でも少ない上に、期間ももうないから、もう正直有識者に聞くしかないと思うんですよ。
```

#### T02:48

```text
C3076  02:48:02.68–02:48:08.44  確かに現実的なのがうちらで考えて試行回数重ねての時間がないじゃん予約とかもあるし
H3171  02:48:02.90–02:48:07.70  確かに現実的なのが、うちらで考えて思考回数重ねての時間がないじゃん、
H3172  02:48:07.70–02:48:08.90  予約とかもあるし。
C3077  02:48:09.56–02:48:14.52  だからもう初心者ってかうちら知らないなりにもとりあえず割り振って
H3173  02:48:09.70–02:48:13.14  だからもう初心者てか、うちら知らないなりにも、
H3174  02:48:13.14–02:48:16.74  とりあえず割り振って、その割り振られた組は、
C3078  02:48:15.24–02:48:19.96  割り振られた組はあの有識者に聞きに行って自分たちで担当するのどうですか?
H3175  02:48:16.74–02:48:20.10  あの、有識者に聞きに行って、自分たちで担当するのどうですか?
C3079  02:48:20.92–02:48:22.68  他のギャングとかのってこと?
H3176  02:48:21.24–02:48:23.00  他のギャングとかのってこと?
C3080  02:48:22.92–02:48:27.47  他のギャングでもいいしそれこそなんかストグラでめっちゃやってる人たちの知り合いが
H3177  02:48:23.08–02:48:25.80  他のギャングでもいいし、それこそ参加スト
H3178  02:48:25.96–02:48:28.04  グラでめっちゃやってる人たちの知り合いがいるんだったら、
C3081  02:48:27.47–02:48:29.48  いるんだったらその人たちに聞くでもいいし
H3179  02:48:28.12–02:48:29.80  その人たちに聞くでもいいし、
C3082  02:48:30.74–02:48:36.74  自分たちで声かけて、じゃあもううちサーバールームうちとラムチと
H3180  02:48:30.92–02:48:35.00  自分たちで声かけてじゃあもううちサーバールーム、
H3181  02:48:35.32–02:48:36.76  まあ、うちとラムチと
C3083  02:48:37.94–02:48:43.78  誰とかかで担当してその何人かで有識者に張り付いて聞いて把
H3182  02:48:38.12–02:48:40.60  誰とかで担当して、もうその
H3183  02:48:41.24–02:48:44.60  何人かでもう有識者に張り付いて聞いて把握したら、
C3084  02:48:44.10–02:48:46.26  握したらそれをみんなに共有してみたいな。
H3184  02:48:44.60–02:48:46.60  それをみんなに共有してみたいな
C3085  02:48:47.94–02:48:53.86  って分担した方が早いし、そもそも聞きに行ってるメンバーはその人を教えてくれる人がも
H3185  02:48:48.04–02:48:50.92  って分担した方が早いし、そもそも聞きに
H3186  02:48:51.40–02:48:54.60  てるメンバーはその人をなんか教えてくれる人がもしいれば、
C3086  02:48:53.86–02:48:58.10  しいれば、その人たちの話をもう真剣にめちゃくちゃ聞くやん隅から隅まで。
H3187  02:48:54.60–02:48:57.48  その人たちの話をもう真剣にめちゃくちゃ聞くや、
H3188  02:48:57.48–02:48:58.36  隅から隅まで
C3087  02:48:59.14–02:49:01.86  だから1回で把握できる人数も多いし。
H3189  02:48:59.16–02:49:02.28  だから、1回で把握できる人数も多いし。
```

#### T02:49

```text
C3088  02:49:04.26–02:49:05.70  そもそもの話をしていい?
H3190  02:49:04.52–02:49:06.04  そもそもの話をしていい?
C3089  02:49:06.26–02:49:06.74  はいどうぞ。
H3191  02:49:06.36–02:49:07.16  はい、どうぞ。
C3090  02:49:07.06–02:49:07.38  はい。
H3192  02:49:07.24–02:49:07.88  はい。
C3091  02:49:08.02–02:49:14.02  そもそもの話で、えっと残りの期間その短いっていうのとその連その連動的にどうしても
H3193  02:49:08.20–02:49:12.20  そもそもの話で、えっと、残りの期間、その短いっていうのと、
H3194  02:49:12.20–02:49:14.84  その連その連動的にどうしてもっていう話は、
C3092  02:49:14.02–02:49:16.18  っていう話は多分その大前提としてさ
H3195  02:49:14.84–02:49:16.44  多分その大前提としてさ
C3093  02:49:18.98–02:49:21.94  あのー今からその練習してその大型の
H3196  02:49:19.40–02:49:22.44  今からその練習して、その大型のた
C3094  02:49:22.82–02:49:27.62  多分1本に絞ってやると思うんだよねその残りの期間的に連動的にどうしても
H3197  02:49:23.10–02:49:25.34  多分1本に絞ってやると思うんだよね。
H3198  02:49:25.42–02:49:29.90  その残りの期間的に、限度的に、どうしてもその足んなくなるからやるってなったら、
C3095  02:49:27.94–02:49:34.34  その足んなくなるからやるってなったらそもそも多くても2個だねそうだからそもそもその
H3199  02:49:29.90–02:49:31.74  そもそも多くてもいいからね。
H3200  02:49:31.82–02:49:32.14  そう
H3201  02:49:32.78–02:49:34.14  だから、そもそも、その
C3096  02:49:35.76–02:49:41.12  みんなの意思として大型を一つ、えっと、極めて成功させたいっていう
H3202  02:49:35.90–02:49:39.58  みんなの意思として、大型を一つ、えっと、
H3203  02:49:39.58–02:49:41.50  極めて成功させたいっていう
C3097  02:49:43.20–02:49:45.60  いう方針でうちはいいんだよね。
H3204  02:49:43.66–02:49:45.82  方針で、うちはいいんだよね。
C3098  02:49:45.60–02:49:48.32  そうそうそうそう僕が言う方も本当にそれで。
H3205  02:49:45.90–02:49:50.14  そうそうそう、僕が本当にそれでじゃあもうそれにしのね。
C3099  02:49:48.48–02:49:50.08  あじゃあもうそれにしのね。
C3100  02:49:50.16–02:49:55.44  今から座学とか今からめっちゃ時間使うほどの熱量というか余裕があるのか
H3206  02:49:50.38–02:49:52.62  今から座学とか、今からめっちゃ時間使
H3207  02:49:53.47–02:49:56.59  ほどの熱量というか、余裕があるのか、時間だったり、
C3101  02:49:55.68–02:49:57.36  時間だったり熱量だったりが。
H3208  02:49:56.59–02:49:58.03  熱量だったりが。
C3102  02:49:58.48–02:50:04.88  それかもしあのなんかあれだったらそのVCRのその
H3209  02:49:58.83–02:50:03.47  それか、もし、あの、なんか、あれだったら、
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 02:50–03:00

[02:50](#t0250) · [02:51](#t0251) · [02:52](#t0252) · [02:53](#t0253) · [02:54](#t0254) · [02:55](#t0255) · [02:56](#t0256) · [02:57](#t0257) · [02:58](#t0258) · [02:59](#t0259)

#### T02:50

```text
H3210  02:50:03.47–02:50:05.95  その vcr の、その、なんだ、
C3103  02:50:05.36–02:50:08.16  なんだ残りのコンテンツをエンジョイで楽しむみたいな。
H3211  02:50:05.95–02:50:09.55  残りのコンテンツをエンジョイで楽しむみたいなのかでもいい
C3104  02:50:08.16–02:50:09.44  そうそうそうそうでもいい。
C3105  02:50:10.54–02:50:13.50  あの1本そのギャングでみんなの
H3212  02:50:11.15–02:50:13.87  1本、そのギャングでみんなの
C3106  02:50:14.30–02:50:19.10  目標みたいな大型のやつ決めてそのクリアに向けて頑張るのかの
H3213  02:50:14.51–02:50:19.39  目標みたいな大型のやつ決めて、そのクリアに向けて頑張るのかの
C3107  02:50:19.82–02:50:23.50  何かの方針をとりあえずどっちか決めた方がいいんじゃないかなっていうのを決めたい
H3214  02:50:20.03–02:50:23.39  なんかの方針を、とりあえずどっちか決めた方がいいんじゃないかなっていうのは。
H3215  02:50:25.40–02:50:26.20  いや、そうそう
C3108  02:50:25.58–02:50:26.06  そもそも
C3109  02:50:27.58–02:50:28.86  じゃあ今日のパシやって
H3216  02:50:27.72–02:50:29.64  じゃあ今日のパシやって、
C3110  02:50:29.98–02:50:34.54  今までやった大型の中でどれが一番ワンチャンありそうかいったん考えてみる?
H3217  02:50:30.28–02:50:33.88  今までやった大型の中でどれが一番ワンチャンありそうか、
H3218  02:50:33.88–02:50:35.08  一旦考えてみる?
C3111  02:50:35.74–02:50:37.34  それで1本2周ボール?
H3219  02:50:35.88–02:50:41.24  それで1本に絞る量やる気時間余裕の話は今した方がいいかも。
C3112  02:50:40.14–02:50:41.02  今した方がいいかも。
C3113  02:50:41.10–02:50:43.98  その一つに絞るをそもそもするのかしないのかみたいな話。
H3220  02:50:41.32–02:50:44.20  その1つに絞るをそもそもするのかしないのかみたいな話
C3114  02:50:43.98–02:50:45.10  うんうんうん。
C3115  02:50:45.10–02:50:50.38  じゃあ、また成功させたいから、私も一個に絞ってちょっとやってみたい。
H3221  02:50:45.32–02:50:50.60  じゃあ大型成功させたいから絞り絞りたい1個に絞ってちょっとやってみたい。
C3116  02:50:50.46–02:50:50.94  そうだね。
H3222  02:50:50.68–02:50:54.68  そうだね、ま、広く浅くっていうか、1つ1点突破でこう集中的に。
C3117  02:50:50.94–02:50:55.90  まあ、広く浅くっていうか、一つ一点突破でこう集中的にやる感じで。
H3223  02:50:55.30–02:50:58.58  やる感じで大侵害とかで座学とかする?
C3118  02:50:55.90–02:50:58.38  配信外とかで座学とかする?
C3119  02:50:58.46–02:50:59.10  その一つを。
H3224  02:50:58.66–02:50:59.38  その1つを
C3120  02:50:59.50–02:51:00.86  え、したい、全然。
```

#### T02:51

```text
H3225  02:51:00.18–02:51:01.46  したい全然うん
C3121  02:51:00.86–02:51:01.34  うん。
C3122  02:51:01.82–02:51:02.54  それでいこう。
H3226  02:51:02.10–02:51:03.86  それでいこうやりますもちろん
C3123  02:51:02.54–02:51:03.02  やります。
C3124  02:51:03.26–02:51:03.74  もちろ
C3125  02:51:06.38–02:51:06.46  ん。
C3126  02:51:06.86–02:51:08.94  パッシュだけマジで、マジでいくか。
H3227  02:51:07.06–02:51:09.30  パッシーだけマジでマジで行くか
C3127  02:51:10.14–02:51:12.94  なんかさ、今やるって言ってない人を。
H3228  02:51:10.58–02:51:10.74  さ
H3229  02:51:11.54–02:51:14.02  今やるって言ってない人がちょっと気になるかも。
C3128  02:51:13.16–02:51:15.24  がちょっと気になるかも、そのでできるかできないか、
H3230  02:51:14.10–02:51:16.58  そのでできるかできないか、やる気があるかよりもなんか
C3129  02:51:15.24–02:51:18.60  やる気があるかよりも、なんか時間的に難しい人っていると思うの絶対。
H3231  02:51:16.74–02:51:22.34  時間的に難しい人っていると思うの絶対私そうだね忙しい人もいると思うし体力もあるしな
C3130  02:51:18.60–02:51:19.08  まあ私。
C3131  02:51:19.40–02:51:19.88  そうだね。
C3132  02:51:19.88–02:51:21.08  忙しい人もいると思うし。
C3133  02:51:21.16–02:51:22.12  体力もあるしな。
C3134  02:51:22.52–02:51:25.48  そもそもこの配信時間でも九時間やってるし。
H3232  02:51:22.82–02:51:23.54  そもそもこの
H3233  02:51:23.78–02:51:25.62  配信時間でも9時間やってるし。
C3135  02:51:25.80–02:51:27.56  他の人の分も晩酌する。
H3234  02:51:26.24–02:51:28.08  他の人の分も板書するそうそう
C3136  02:51:28.68–02:51:30.68  まあでもここの場では言いにくいだろうし、
H3235  02:51:28.72–02:51:30.96  まあでも、ここの場では言いにくいだろうし、
C3137  02:51:30.68–02:51:33.00  配信外のチャットとかでもいいんじゃない、
H3236  02:51:30.96–02:51:33.68  配信外のチャットとかでもいいんじゃないその辺は。
C3138  02:51:33.00–02:51:33.64  その辺は。
C3139  02:51:33.72–02:51:34.28  そうだね。
H3237  02:51:33.76–02:51:34.72  ああ、そうだね。
H3238  02:51:34.80–02:51:34.96  うん
C3140  02:51:36.44–02:51:38.92  生活リズム的に、そのこのV.
H3239  02:51:36.72–02:51:42.48  生活リズム的に、その、このvcrのサーバーが終わった後にするっていうのが、
C3141  02:51:39.00–02:51:43.16  C. R. のサーバーが終わった後にするっていうのがちょっときつくて。
H3240  02:51:42.48–02:51:43.68  ちょっときつくて、
C3142  02:51:44.26–02:51:48.98  全然それはしょうがないと思うできる時間があるんだったら昼とか昼とかそうあの
H3241  02:51:44.48–02:51:45.84  全然いいそれはしょうがないと。
H3242  02:51:45.92–02:51:48.40  まあ、できる時間があるんだったら、昼とか昼とかね。
H3243  02:51:48.48–02:51:53.28  そう、あの、来る前とかだったら、全然余裕あるからいいんだけど、
C3143  02:51:49.30–02:51:52.90  これ前とかだったら全然余裕あるからいいんだけど
C3144  02:51:53.54–02:51:57.06  終わったあとは私ちょっときついかなまあできる人が
H3244  02:51:53.76–02:51:55.68  終わった後は私ちょっときついかも。
H3245  02:51:56.24–02:51:57.36  まあまあ、できる人が
C3145  02:51:57.78–02:52:01.30  やって集まれた人でスクショして貼ってまとめればいいんじゃない?
H3246  02:51:58.00–02:52:01.36  やって集まれた人でスクショして貼ってまとめればいいんじゃない
```

#### T02:52

```text
C3146  02:52:02.90–02:52:08.18  やれる人がやるだけでも違うから半分以上が知ってれば多分かなり違うそうだね
H3247  02:52:03.12–02:52:04.88  やれる人がやるだけでも十分。
H3248  02:52:05.04–02:52:07.44  そう、半分以上が知ってれば、多分かなり違う。
H3249  02:52:07.52–02:52:08.16  うん、そうだね
C3147  02:52:11.14–02:52:14.42  とりあえずその何か参加する参加しないっていうのは
H3250  02:52:11.28–02:52:14.64  とりあえず、そのなんか参加する参加しないっていうのは、
H3251  02:52:14.64–02:52:18.40  まああのまあ今日配信終わった後なんかチャットなりで
C3148  02:52:15.54–02:52:18.24  今日配信終わったあとまあ何かチャット隣で。
C3149  02:52:19.12–02:52:21.92  一旦一個に絞るでいいってことね。
H3252  02:52:20.56–02:52:22.48  一旦1個に絞るでいいってことね。
C3150  02:52:22.48–02:52:22.72  はい。
H3253  02:52:22.64–02:52:23.44  はい今日の
C3151  02:52:23.04–02:52:23.84  今日のパシやって。
C3152  02:52:24.64–02:52:26.40  何に絞るかは後にしようか。
H3254  02:52:24.88–02:52:26.48  何に絞るかは後にしようか。
C3153  02:52:27.28–02:52:28.56  パシやってから決めようか。
C3154  02:52:29.28–02:52:33.52  最後の目標としては三十の、まあ、柴原が明日去っていないから。
H3255  02:52:29.47–02:52:33.95  最後の目標としては30の、まあ、縛るが明日明後日いないから、
H3256  02:52:33.95–02:52:37.07  まあ、柴が最終日合流できる、そこでなんか、
C3155  02:52:34.00–02:52:37.04  まあ、柴原が最終日合流できる、そこで、なんかまあ、
C3156  02:52:37.04–02:52:39.84  クリアできるように、連動を高めていくっていうのが。
H3257  02:52:37.07–02:52:40.43  まあ、クリアできるように練度を高めてくっていうのが。
C3157  02:52:40.64–02:52:42.88  ちなみにさ、一時十分にパシって言ったよね。
H3258  02:52:40.91–02:52:41.47  ちなみにさ、
H3259  02:52:41.55–02:52:43.47  1時10分にパシって言ったよね。
C3158  02:52:43.52–02:52:44.40  うん、言ってたね。
H3260  02:52:43.63–02:52:45.79  うん、言ってたね僕なしで
C3159  02:52:44.56–02:52:45.60  だから、僕なしで。
C3160  02:52:47.52–02:52:47.92  えっと。
C3161  02:52:47.92–02:52:49.20  確かに、かなかな、いないのか。
H3261  02:52:48.43–02:52:52.59  カナカナいないのかえなんか昨日でもかなえさん1時10分だったけど。
C3162  02:52:49.46–02:52:52.50  え、なんか昨日でもかなえさん1時10分だったら行けるみたいな。
C3163  02:52:52.74–02:52:54.98  そう、でもこの準備の速度じゃ無理だと思うんだよね。
H3262  02:52:52.83–02:52:55.15  そうでもこの準備の速度じゃ無理だと思うんだよね。
C3164  02:52:55.06–02:52:57.06  むしろ入れない方が円滑だと思うんだけど。
H3263  02:52:55.23–02:52:57.31  むしろ入れない方が円滑だと思うんだけど。
C3165  02:52:58.02–02:53:00.82  ああ、まあ今日は一旦やめといて。
H3264  02:52:58.33–02:53:01.13  あー、ま、今日は一旦やめといて。
```

#### T02:53

```text
C3166  02:53:01.22–02:53:02.34  あ、いや、えっと、そうそうそうそう。
H3265  02:53:01.29–02:53:02.25  あ、いや、えっと、そうそうそう
C3167  02:53:02.98–02:53:03.62  はいはいはい。
C3168  02:53:03.78–02:53:04.34  多分その、
H3266  02:53:03.93–02:53:04.41  多分、その
C3169  02:53:05.54–02:53:10.33  1時10分に僕は別に自分で自分の配置もわかるし、
H3267  02:53:05.69–02:53:10.57  1時10分に、僕は別に自分で自分の配置もわかるし、
C3170  02:53:10.42–02:53:12.10  やるべきこともわかるし、何するかわかる。
H3268  02:53:10.57–02:53:12.33  やるべきことも分かるし、何するか分かるか、
C3171  02:53:12.10–02:53:13.94  僕単体が行けば無理できるけど。
H3269  02:53:12.33–02:53:14.33  僕単体が行けばこれでできるけど。
H3270  02:53:14.41–02:53:16.65  え、でもうちパシの裏わかる?
C3172  02:53:14.50–02:53:16.42  え、でもうち、パッシュの裏わかる。
C3173  02:53:16.98–02:53:18.10  裏詰めわかるよ。
H3271  02:53:17.13–02:53:17.61  裏詰め
H3272  02:53:17.61–02:53:18.57  わかるよ。
C3174  02:53:21.12–02:53:21.68  それでもダメか。
H3273  02:53:21.13–02:53:22.01  それでもダメか。
C3175  02:53:21.68–02:53:21.92  パシー。
C3176  02:53:22.79–02:53:23.44  パシー。
C3177  02:53:23.60–02:53:25.75  その、あれだよね、この間のみんな。
H3274  02:53:23.85–02:53:26.41  そのあれだよね、この間の車詰
C3178  02:53:25.76–02:53:26.48  車詰め。
C3179  02:53:26.48–02:53:28.40  屋上、屋上とか、その中。
H3275  02:53:27.29–02:53:28.97  屋上とかその中とか。
C3180  02:53:29.20–02:53:30.96  あれ、昨日配置決めしてなかった。
H3276  02:53:29.50–02:53:31.74  あれ、昨日配置決めしてなかった?
C3181  02:53:31.92–02:53:34.24  いや、今日、メイ、メイズもパシも、要は配置決めして、
H3277  02:53:32.06–02:53:35.74  いや、今日メイ、メイズもパシも要は配置決めしてこんだけかかってるから、
C3182  02:53:34.24–02:53:35.20  こんだけかかってるから。
H3278  02:53:35.74–02:53:39.18  うんめ、メイパシも同じようになることが予想されるじゃん。
C3183  02:53:36.08–02:53:38.56  メイ、メイ、パシも同じようになることが予想されるじゃん。
C3184  02:53:40.40–02:53:40.96  そうですね。
H3279  02:53:40.62–02:53:44.38  そうですねそうで、傭兵が決まんないと配置って決まんなくて、
C3185  02:53:41.44–02:53:44.16  そうで、傭兵が決まんないと、配置って決まんなくて、
C3186  02:53:44.16–02:53:46.48  配置が決まんないと、準備物って決まんないから。
H3280  02:53:44.46–02:53:49.10  配置が決まんないと準備物って決まんないからどうなんだろうへは早めに決めようか。
C3187  02:53:46.48–02:53:47.12  まあ、確かに。
C3188  02:53:47.36–02:53:48.56  傭兵は早めに決めようか。
C3189  02:53:49.12–02:53:49.36  はい。
H3281  02:53:49.26–02:53:49.90  はいうん
C3190  02:53:50.88–02:53:51.36  確かに。
H3282  02:53:51.02–02:53:51.82  確かに。
C3191  02:53:51.84–02:53:52.96  で、僕がこう。
H3283  02:53:51.98–02:53:54.86  で、僕がこう言ってああだこうだ言う時間はないから、
C3192  02:53:53.18–02:53:57.74  ってああだこうだ言う時間はないから、一旦僕以外の人入れてやるか。
H3284  02:53:54.86–02:53:56.78  一旦僕以外の人入れて。
H3285  02:53:57.49–02:53:58.37  やるか、
C3193  02:53:59.26–02:54:02.14  な、ペパさんいたらペパさんに手伝ってもらうとかもあり。
H3286  02:53:59.41–02:54:02.37  んなペパさんいたらペパさんに手伝ってもらうとかもあり
```

#### T02:54

```text
C3194  02:54:03.26–02:54:06.78  え、かなえさん自体は一時十分の犯罪は来れる。
H3287  02:54:03.33–02:54:07.09  えないさん自体は1時10分の犯罪は来れる?
H3288  02:54:07.17–02:54:09.97  あ、そう、その、要は1時10分ジャストにできて、
C3195  02:54:07.18–02:54:09.74  あ、そう、その、要は一時十分ジャストにできて、
C3196  02:54:09.82–02:54:12.54  一時十分ジャストにして犯罪開始で問題ないんだよね、
H3289  02:54:09.97–02:54:12.77  1時10分ジャストにインして犯罪開始で問題ないんだよね、
C3197  02:54:12.54–02:54:12.94  僕は。
H3290  02:54:12.77–02:54:13.17  僕は。
H3291  02:54:13.25–02:54:15.25  あ、じゃあその準備ができる自信
C3198  02:54:13.26–02:54:16.54  あ、じゃあ、その準備ができる自信があるんだったらやろうってこと。
H3292  02:54:15.25–02:54:17.09  があるんだったらやろうってこと?
C3199  02:54:18.62–02:54:21.18  っていうよりも、難しいと思うから、他の人入れてやったら、
H3293  02:54:18.69–02:54:23.09  っていうよりも難しいと思うから他の人いてやったら方がいいかもっていう話。
C3200  02:54:21.58–02:54:22.62  方がいいかもっていう話。
C3201  02:54:23.18–02:54:24.38  ああ。
H3294  02:54:23.41–02:54:23.81  ああ
C3202  02:54:25.98–02:54:30.22  教えてくれる人、かなえさんが来れない時間に教えてくれる人が必要ってこと。
H3295  02:54:26.24–02:54:30.48  教えてくれる人、金井さんが来れない時間に教えてくれる人が必要ってこと?
C3203  02:54:30.70–02:54:32.78  あ、そうそう、どっちにしても配置にかなり時間かかってるから。
H3296  02:54:30.72–02:54:33.44  あ、そうそう、どっちにしろ配信かなり時間かかってるからなる
H3297  02:54:33.84–02:54:36.40  んだと時間的にかなりむちゃくちゃになっちゃうと思うから
C3204  02:54:33.98–02:54:36.14  時間的にかなりむちゃくちゃになっちゃうと思うから。
C3205  02:54:37.10–02:54:37.34  その。
H3298  02:54:37.60–02:54:40.40  何が時間かかって配信何が時間かかってるの?
C3206  02:54:38.62–02:54:40.30  配置に何が時間かかってるの。
C3207  02:54:40.70–02:54:42.06  その話をしたいんだけど。
H3299  02:54:40.88–02:54:44.64  その話をしたいんだけど、ちょっとそこの時間だよね。
C3208  02:54:42.22–02:54:42.38  ちょっと。
C3209  02:54:42.62–02:54:43.34  この時間だよね。
C3210  02:54:43.50–02:54:44.46  確かに時間が。
C3211  02:54:44.94–02:54:49.90  このパシフィックのかなえさんのスプレッドシートを見たらわかるんだけど。
H3300  02:54:45.12–02:54:49.52  このパシフィックの金井さんのスプレッドシート見たら分かるんだ
H3301  02:54:49.52–02:54:52.40  けど、そもそもこのパシの詰め物とか
C3212  02:54:49.90–02:54:52.06  そもそもこのパシの詰め物とか。
C3213  02:54:52.70–02:54:53.02  うん。
C3214  02:54:54.58–02:54:54.74  うん。
H3302  02:54:54.79–02:54:57.03  うん、もう行かなきゃいけないんだよね、かないさん。
C3215  02:54:55.38–02:54:56.81  もう行かなきゃいけないんだよね、かなえさん。
C3216  02:54:56.82–02:54:57.06  そう。
H3303  02:54:57.11–02:55:01.11  そう、過去にこの配置って、僕、ペッケーさんのペッパーさんと一緒にやってる配置だから、
C3217  02:54:57.22–02:55:00.66  過去にこの配置って、僕、けいさんのペッパーさんと一緒にやってる配置だから。
```

#### T02:55

```text
C3218  02:55:00.97–02:55:01.54  うん。
H3304  02:55:01.11–02:55:04.55  うんペッパーさんに言えば、この配置がどういうものか分かるはず。
C3219  02:55:01.54–02:55:04.26  ペッパーさんに言えば、この配置がどういうものかわかるはず。
C3220  02:55:04.82–02:55:04.98  はい。
H3305  02:55:04.87–02:55:06.79  はいで一応1時にチャ
C3221  02:55:05.54–02:55:08.26  一応一時にチャット見るから、どうなったか決めて、
H3306  02:55:06.79–02:55:10.31  ット見るから、どうなったか決めて、そのはい、
C3222  02:55:08.26–02:55:08.58  その。
C3223  02:55:08.90–02:55:09.14  はい。
C3224  02:55:09.54–02:55:09.62  はい。
C3225  02:55:09.62–02:55:11.70  本当、本当に全然別入れていいから。
H3307  02:55:10.31–02:55:12.07  本当に全然別入れていいから。
C3226  02:55:11.94–02:55:14.82  じゃあ、かなえさんはやるってなったら、数に入れていいんだよね。
H3308  02:55:12.15–02:55:14.71  じゃあ、金井さんはやるってなったら数に入れていいんだよね。
H3309  02:55:14.79–02:55:15.99  うん、入れていいし、分かった。
C3227  02:55:14.82–02:55:15.46  入れていいし。
C3228  02:55:15.54–02:55:15.94  わかった。
C3229  02:55:15.94–02:55:18.34  その難しそうだったら、マジ他の人でゆっくり準備してやってもいい。
H3310  02:55:16.07–02:55:18.71  その難しそうだったら、マジ他の人でゆっくり準備してやってもいい。
C3230  02:55:18.66–02:55:18.82  はい。
H3311  02:55:18.79–02:55:19.83  はい了解。
C3231  02:55:19.22–02:55:20.18  わかる。
C3232  02:55:20.18–02:55:21.78  あと、ずっとみんなに言えなかったんだけど、
H3312  02:55:20.31–02:55:22.07  あとずっとみんなには言えなかったんだけど、
C3233  02:55:21.78–02:55:22.18  実は。
H3313  02:55:22.07–02:55:22.47  実は
C3234  02:55:23.70–02:55:24.18  ああね。
C3235  02:55:25.04–02:55:26.16  でも、マジ好きやな。
H3314  02:55:26.23–02:55:29.59  だって歌詞ってあれ、はるちゃんとかなえさんが、
C3236  02:55:26.56–02:55:28.96  マジって、あれ、はるちゃんとかなえさんが、
C3237  02:55:29.52–02:55:30.96  あ、じゃあ、はるちゃんがいないだけ?
H3315  02:55:29.59–02:55:31.43  あ、じゃあはるちゃんがいないだけ?
C3238  02:55:31.68–02:55:33.68  うん、かなえさんは戻ってこれるって。
H3316  02:55:32.31–02:55:33.75  金井さんは戻ってこれるって。
C3239  02:55:33.68–02:55:37.04  あ、えにもいないから、1時には落ちないとです。
H3317  02:55:33.83–02:55:37.27  あ、エニもいないから1には落ちないとです。
C3240  02:55:37.28–02:55:38.24  あ、OK、OK。
H3318  02:55:37.35–02:55:43.19  あ、okそっかそっかそっかってことは11か2人いなくなるってことは11だから、
C3241  02:55:38.48–02:55:40.56  ってことは、11か?
C3242  02:55:40.88–02:55:43.92  2人いなくなるってことは、11だから、あと4人?
H3319  02:55:43.19–02:55:43.91  あと4
H3320  02:55:43.91–02:55:44.47  人?
C3243  02:55:44.72–02:55:47.12  まあ、だから、あー、むずいね。
H3321  02:55:44.95–02:55:48.31  まあだから、ああむずいね、そう、全員で
C3244  02:55:47.28–02:55:50.40  全員でできるのって、もう結構、
H3322  02:55:48.95–02:55:50.87  できるのってもう結構。
H3323  02:55:51.89–02:55:54.37  そう、結構かかる最後の日ぐらいしかもうないんじゃない?
C3245  02:55:52.48–02:55:54.08  最後の日ぐらいしかもうないんじゃない?
H3324  02:55:55.25–02:55:58.13  じゃ一旦一旦傭兵もう探すね。
C3246  02:55:56.18–02:56:00.02  傭兵も探すねえみみさんありがとうございます。
H3325  02:55:58.21–02:55:58.77  え、ミニさん
H3326  02:55:59.49–02:55:59.97  ありがとうございます
```

#### T02:56

```text
C3247  02:56:00.50–02:56:03.38  これって13人申請はできないんですか?
H3327  02:56:00.61–02:56:03.65  これって13人申請はできないんですか?
H3328  02:56:05.57–02:56:06.53  13人申請
C3248  02:56:06.98–02:56:12.74  いやでも13人申請もできると思うけどえっとかなえさんがこの用意してくれてる配
H3329  02:56:07.33–02:56:10.93  でも13人申請もできると思うけど、えっと、
H3330  02:56:10.93–02:56:14.77  かなえさんがこの用意してくれてる配置がそもそも15人必要だから、
C3249  02:56:12.98–02:56:18.02  置がそもそも15人必要だから15人なんだなるほど15人の方がいいと思う
H3331  02:56:14.77–02:56:15.57  15人なんだ。
H3332  02:56:15.65–02:56:18.13  なるほど15人の方がいいと思う。
C3250  02:56:19.94–02:56:24.90  それこそ多分13人になった時どこ開けていいかって多分かなえさんに聞かないと分かん
H3333  02:56:20.04–02:56:23.48  なんか、それこそ多分13人になった時、どこ開けていいかって、
H3334  02:56:23.56–02:56:25.64  多分金井さんに聞かないとわかんないじゃん。
C3251  02:56:24.90–02:56:25.22  ないじゃん。
C3252  02:56:25.46–02:56:29.22  いやこれねあとその素材準備していきます
H3335  02:56:25.72–02:56:28.68  いや、これね、あとその素材的な
C3253  02:56:30.76–02:56:34.04  素材的な話もあって、
H3336  02:56:31.00–02:56:31.56  素材的な
H3337  02:56:32.84–02:56:34.20  話もあって、
C3254  02:56:35.08–02:56:38.36  実際そのさっき言ってた、まあちょっと俺わかんないんだけど、
H3338  02:56:35.32–02:56:38.76  実際そのさっき言ってた、まあ、ちょっと俺わかんないんだけど、
C3255  02:56:38.84–02:56:40.52  ダイヤが足りてないとか、
H3339  02:56:39.24–02:56:40.84  ダイヤが足りてないとか、
C3256  02:56:41.56–02:56:43.48  もう結構大型、まあやって、
H3340  02:56:41.64–02:56:43.80  もう結構大型まあやって
C3257  02:56:44.76–02:56:49.00  なんだろう、中型回すよりも大型結構多めにやったりしてるから、
H3341  02:56:44.92–02:56:45.32  なんだろう
H3342  02:56:45.96–02:56:47.96  中型回すよりも大型結構多めにやって。
H3343  02:56:48.30–02:56:49.10  たりしてるから
C3258  02:56:50.36–02:56:55.00  まあそのね、道具がそもそもなんか用意できない説もあったりするかもしれない。
H3344  02:56:50.54–02:56:55.10  まあそのね、道具がそもそもなんか用意できない説もあったりするかもしれない、
C3259  02:56:55.00–02:56:56.20  今見てないからわかんないんだけど。
H3345  02:56:55.10–02:56:56.30  今見てないからわかんないんだけど。
C3260  02:56:56.21–02:56:58.44  え、ダイヤが取れる中型ってなんだっけ?
H3346  02:56:56.38–02:56:59.42  え、ダイヤが取れる中型ってなんだっけ、宝石店だっけ?
C3261  02:56:58.44–02:56:59.24  宝石店だっけ?
C3262  02:56:59.24–02:56:59.88  宝石店。
H3347  02:56:59.50–02:56:59.98  宝石店
```

#### T02:57

```text
C3263  02:57:00.52–02:57:01.40  宝石店やる?
H3348  02:57:00.62–02:57:01.50  宝石店やる?
C3264  02:57:01.40–02:57:01.96  じゃあ今日。
H3349  02:57:01.58–02:57:06.62  じゃあ今日店かあれかなーでも予約しちゃってるいや、
C3265  02:57:04.72–02:57:05.60  でも予約しちゃってる?
C3266  02:57:06.16–02:57:07.44  いや、全敗はしてない。
H3350  02:57:06.62–02:57:07.50  全敗はしてない
C3267  02:57:08.00–02:57:11.76  てか、そもそも宝石ってか、ダイヤモンド自体は取られないよね。
H3351  02:57:08.14–02:57:12.22  てか、そもそも宝石てか、ダイヤモンド自体は取られないよね。
C3268  02:57:12.07–02:57:12.56  そもそも。
H3352  02:57:12.38–02:57:15.26  そもそも取られそうか確定で取れんのか。
C3269  02:57:12.56–02:57:13.28  いや、取られない。
C3270  02:57:15.20–02:57:16.31  あと、このパシフィック、
H3353  02:57:15.42–02:57:16.38  あと、このパシフィック
C3271  02:57:17.36–02:57:18.40  どっちがいいかじゃない?
H3354  02:57:17.72–02:57:20.12  どっちがいいかじゃない、あの、クルーザーと宝石店、
C3272  02:57:18.48–02:57:20.56  あの、クルーザーと宝石店、どっちも取れるよ、
H3355  02:57:20.12–02:57:21.24  どっちも取れるよ、ダイヤ
C3273  02:57:20.57–02:57:20.96  ダイヤ。
C3274  02:57:21.92–02:57:27.52  ああ、まずさ、まずさ、一つ一つ問題を潰していった方がいいと思うんだけどさ。
H3356  02:57:22.04–02:57:22.28  ああ
H3357  02:57:23.72–02:57:27.64  まずさ、まずさ、そう、1つ1つ問題を潰してった方がいいと思うんだけどさ、
H3358  02:57:27.72–02:57:28.12  行くの?
H3359  02:57:28.20–02:57:31.08  うんそう、素材がまず足りるかどうか、じゃ、
C3275  02:57:28.88–02:57:31.52  素材がまず足りるかどうか、じゃあ、まずそもそも。
H3360  02:57:31.08–02:57:33.32  まずそもそもできるそうだね、まずそもそもそうだね。
C3276  02:57:31.76–02:57:33.20  そうだね、まずそもそもそうだね。
C3277  02:57:33.28–02:57:34.80  そうそうそう、まずまずまず分かんないから、
H3361  02:57:33.48–02:57:35.00  そうそうそう、まずまずそれわかんないから、
C3278  02:57:34.80–02:57:34.96  それ。
C3279  02:57:34.96–02:57:35.68  チェックする?
H3362  02:57:35.00–02:57:35.24  それ。
H3363  02:57:35.32–02:57:35.56  チェック
H3364  02:57:35.56–02:57:36.20  する?
C3280  02:57:36.42–02:57:36.98  確認しよう。
H3365  02:57:36.60–02:57:37.08  確認しよう。
C3281  02:57:36.98–02:57:37.86  一つ確認しよう。
H3366  02:57:37.16–02:57:38.04  1つ確認しよう。
C3282  02:57:37.86–02:57:38.50  確認しよう。
H3367  02:57:38.12–02:57:38.76  確認しよう。
H3368  02:57:38.84–02:57:39.72  え、1回
C3283  02:57:38.98–02:57:43.14  一回、ちょっとね、用意し、例えば、でも、
H3369  02:57:40.36–02:57:45.00  ちょっとね、ま用意し、例えばでも用意してるとするじゃない、
C3284  02:57:43.38–02:57:44.82  用意してるとするじゃない?
C3285  02:57:44.82–02:57:48.33  もう、あるとしても、1回分しかないんだったら、
H3370  02:57:45.08–02:57:48.28  もういっあるとす、あるとしても、1回分しかないんだったら
H3371  02:57:48.80–02:57:52.88  うん、話買ってくるマジで今日のうちにダイヤ集めとかないといけないよね。
C3286  02:57:49.14–02:57:49.78  話変わってくる。
C3287  02:57:50.42–02:57:52.58  今日のうちにダイヤ集めとかないといけないよね。
C3288  02:57:52.58–02:57:53.86  ダイヤとか何かしら。
H3372  02:57:53.44–02:57:54.88  何かしらそうだね。
C3289  02:57:54.18–02:57:54.74  そうだね。
C3290  02:57:54.82–02:58:00.18  次のパシの分は大丈夫で、201号室の鍵ってこれ作るんすか?
H3373  02:57:54.96–02:58:00.32  次のパシの分は大丈夫でなんか201号室の鍵ってこれ作るんですか?
```

#### T02:58

```text
C3291  02:58:00.98–02:58:02.66  えっと、パシ作るはず。
H3374  02:58:01.12–02:58:03.12  えっと、パシ作るはず。
C3292  02:58:03.46–02:58:04.98  受注する場所で
H3375  02:58:03.60–02:58:05.60  作る受注する場所で作る。
H3376  02:58:06.24–02:58:10.48  万能接合剤4個を犯罪用大型パッター3つ、
C3293  02:58:06.42–02:58:06.74  作
C3294  02:58:08.66–02:58:08.82  る。
C3295  02:58:09.64–02:58:15.16  3つ犯罪用ノートパソコングレード3が3つ犯罪用大型ドリル2つ
H3377  02:58:10.48–02:58:13.52  えー、犯罪用ノートパソコン、グレード3が3つ、
H3378  02:58:13.52–02:58:15.60  犯罪用大型ドリル2つ。
C3296  02:58:17.96–02:58:24.68  やべえちょっと待ってはるちゃんの石にドリルとか入ってるわあ僕渋春から車もらってますよ
H3379  02:58:18.27–02:58:23.15  やべえ、ちょっと待って、はるちゃんのイッシーにドリルとか入ってるわあ僕、
H3380  02:58:23.39–02:58:25.07  渋春から車もらってますよ。
C3297  02:58:25.00–02:58:26.20  あの白い石ある?
H3381  02:58:25.15–02:58:26.67  あの、白い石ある?
C3298  02:58:26.60–02:58:27.32  ナイス
H3382  02:58:26.83–02:58:27.39  ないし
C3299  02:58:32.36–02:58:32.44  え
C3300  02:58:33.56–02:58:36.60  あとで俺も言うんだけどドリルちょっと
H3383  02:58:33.79–02:58:36.59  後で俺も言うんだけど、あの、ちょっと
C3301  02:58:37.08–02:58:40.12  あの話し合いをしたあとでちょっと申し訳ないんだけど今日の多分
H3384  02:58:37.23–02:58:39.55  あの話し合いをした後で、ちょっと申し訳ないんだけど、
H3385  02:58:39.55–02:58:40.35  今日の多分
C3302  02:58:41.12–02:58:43.12  配信終わった後のスクリームいけないんだよな。
H3386  02:58:41.31–02:58:43.23  配信終わった後のスクリムいけないんだよな、
C3303  02:58:43.20–02:58:43.76  俺もちょっと。
H3387  02:58:43.31–02:58:45.47  俺もちょっとまあまあ別にいいよ、それは
C3304  02:58:43.76–02:58:44.88  まあまあ、別にいいよ。
C3305  02:58:44.88–02:58:45.44  それは。
H3388  02:58:46.11–02:58:46.27  この
C3306  02:58:46.24–02:58:47.04  それは全然。
C3307  02:58:49.76–02:58:50.24  全然。
H3389  02:58:50.02–02:58:50.74  全然。
C3308  02:58:50.80–02:58:51.68  いや、神ともね。
H3390  02:58:50.82–02:58:53.78  いや、神糸ともね、ほん、本業ある中、ありがとうな、
C3309  02:58:52.00–02:58:53.92  本業ある中、ありがとうな、本当に。
H3391  02:58:53.78–02:58:54.26  本当に。
C3310  02:58:53.92–02:58:55.52  いや、いや、ごめん。
C3311  02:58:55.52–02:58:57.20  本業のプール清掃がね。
H3392  02:58:55.70–02:58:58.90  本業のプール清掃のね、ちょっと申し訳ないんですけど。
C3312  02:58:57.44–02:58:57.60  い
C3313  02:58:58.80–02:59:00.07  や、これって、その。
H3393  02:58:59.30–02:59:00.18  これって、その
```

#### T02:59

```text
C3314  02:59:00.80–02:59:03.52  そのスクリームをみんなに強制するって話じゃなくて。
H3394  02:59:01.22–02:59:03.94  スクリームをみんなに強制するって話じゃなくて、
C3315  02:59:04.32–02:59:06.80  その、やれる人がどんぐらいいて。
H3395  02:59:04.42–02:59:10.18  そのやれる人がどんぐらいいて、実現できるのはどんぐらいなのかっていう話し合いだから。
C3316  02:59:07.28–02:59:10.08  実現できるのはどんぐらいなのかっていう話し合いだから。
C3317  02:59:10.08–02:59:10.72  そうそうそう。
H3396  02:59:10.26–02:59:10.90  そうそうそう。
C3318  02:59:11.12–02:59:12.32  把握したいだけだから。
H3397  02:59:11.38–02:59:12.50  把握したいだけだから。
C3319  02:59:12.88–02:59:16.96  でも明日だけなんで、その明日ちょっと俺も縛るのライブの。
H3398  02:59:12.98–02:59:13.22  でも、
H3399  02:59:13.22–02:59:17.78  明日だけなんで、その明日ちょっと俺もシバルのライブの大丈夫、
C3320  02:59:17.28–02:59:17.68  大丈夫。
C3321  02:59:17.68–02:59:18.56  それあのいいよ。
H3400  02:59:17.86–02:59:19.70  それ、あの、いいよ、チャットで、チャットでいいよ、
C3322  02:59:18.56–02:59:19.52  チャットでチャットでいいよ。
C3323  02:59:19.52–02:59:19.92  そういうの。
H3401  02:59:19.70–02:59:20.10  そういうの。
C3324  02:59:20.16–02:59:24.56  なんか他のあの言いたくない人とかがあのちょっと気まずくなるから。
H3402  02:59:20.44–02:59:21.48  なんか他の、あの、
H3403  02:59:22.28–02:59:25.88  言いたくない人とかが、あの、ちょっと気まずくなるからそうねこれ、
C3325  02:59:24.56–02:59:24.88  そうね。
C3326  02:59:25.20–02:59:32.88  これパシやるってなったら、あのうち昨日その詰め物をやってる時に、
H3404  02:59:25.88–02:59:27.64  パシやるってなったら、
H3405  02:59:28.60–02:59:28.76  あの
H3406  02:59:29.72–02:59:35.48  うち昨日その詰め物やってる時に、その自分の分担の場所
C3327  02:59:33.04–02:59:35.28  その自分の分担の場所
C3328  02:59:36.72–02:59:39.52  の前が詰め物だったから、その
H3407  02:59:36.76–02:59:39.32  の前が詰め物だったから、その
C3329  02:59:40.56–02:59:45.12  詰め物の話聞きたくて、昨日かなえさんと話したんだけど。
H3408  02:59:40.76–02:59:45.40  詰め物の話聞きたくて、昨日叶えさんと話したんだけど、
C3330  02:59:45.86–02:59:50.66  結構この画像にある詰め物結構大変そうだったからあ
H3409  02:59:46.04–02:59:50.20  結構この画像にある詰め物、結構大変そうだったから。
H3410  02:59:51.09–02:59:52.21  ああ、そうっすね。
C3331  02:59:51.38–02:59:56.49  そうっすねえっそうだからパシできるって素材がなったとしてもこの詰め物をう
H3411  02:59:52.29–02:59:55.81  え、そうだから、パシできるって素材がなったとしても、
H3412  02:59:55.81–03:00:00.77  この詰め物をうちら完璧にやった上でパシやるになるから。
C3332  02:59:56.66–03:00:00.50  ちらが完璧にやった上でパシやるになるから
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 03:00–03:10

[03:00](#t0300) · [03:01](#t0301) · [03:02](#t0302) · [03:03](#t0303) · [03:04](#t0304) · [03:05](#t0305) · [03:06](#t0306) · [03:07](#t0307) · [03:08](#t0308) · [03:09](#t0309)

#### T03:00

```text
H3413  03:00:01.25–03:00:02.69  うん、
C3333  03:00:01.54–03:00:08.34  まあちょっとね結構ねだからね俺怪しいんじゃないかと思ってるのは今日うちもね結構これ
H3414  03:00:03.33–03:00:06.61  結構ね、だからね、俺、怪しいんじゃないかと思ってんだ、
H3415  03:00:06.69–03:00:11.65  今日まうちもね、結構これ怪しいんじゃないか説はある詰め物が
C3334  03:00:08.50–03:00:14.58  怪しいんじゃないか説はある詰め物が1回分しかないとしたらパシねうん
H3416  03:00:12.45–03:00:14.37  1回分しかないとしたら、パシね。
H3417  03:00:14.45–03:00:14.69  うん
C3335  03:00:15.62–03:00:17.78  そしたらもう集めにいかなきゃいけないわけじゃない?
H3418  03:00:15.73–03:00:18.29  したらもう集めに行かなきゃいけないわけじゃない?
C3336  03:00:18.52–03:00:19.32  はいはいはい。
H3419  03:00:18.61–03:00:19.41  はいはいはい。
C3337  03:00:19.40–03:00:23.88  そうだから先になんかもしかしたら先に2回分確保しておくとか
H3420  03:00:19.49–03:00:20.69  そうだから、先になんか
H3421  03:00:21.44–03:00:24.40  もしかしたら先に2回分確保しておくとか、
C3338  03:00:24.36–03:00:29.96  そのあとにまあほんとにみんなで長くできるために今にするみたいなやらないと
H3422  03:00:24.56–03:00:29.12  その後に、まあ、本当にみんなで長くできるためにするみたいな、
H3423  03:00:29.12–03:00:32.48  やらないと、まあ、ちょっと1回分がもう無駄になっちゃうっていうか、
C3339  03:00:30.36–03:00:34.12  ちょっと1回分がもう無駄になっちゃうっていうか中途半端で終わるのが一番もったいない
H3424  03:00:32.48–03:00:33.44  その中途半端で終わる
H3425  03:00:33.44–03:00:34.88  のが一番もったいないから、
C3340  03:00:34.12–03:00:40.68  からうん気持ち的にもそのやりきってもしダメだったら多分みんなも気持ちいいと思うしま
H3426  03:00:35.52–03:00:39.76  うん、多分気持ち的にも、その、やりきってもしダメだったら、
H3427  03:00:39.76–03:00:41.52  多分みんなも気持ちいいと思うし、まだね、
C3341  03:00:40.68–03:00:45.72  だねもしこの1本に絞ってさダイヤの在庫はどうだった?
H3428  03:00:42.00–03:00:43.44  もしこの1本に絞ってさ
H3429  03:00:44.40–03:00:47.12  ダイヤの在庫はどうだそう、何発できるからね
C3342  03:00:45.88–03:00:50.44  そう何発できるからねあっちに190あるのは一緒にしていい?
H3430  03:00:48.16–03:00:50.88  あっち190あるのは一緒にしていい?
C3343  03:00:50.84–03:00:51.88  うんありがとう
H3431  03:00:50.96–03:00:52.00  うん、ありがとう。
C3344  03:00:53.58–03:00:55.58  もう今ここにある分しかないんだよね、ダイ
H3432  03:00:53.76–03:00:55.44  もう今ここにある分しかないんだよね
C3345  03:00:57.02–03:00:57.10  ヤ。
C3346  03:00:59.58–03:01:00.54  どこに入れてる?
H3433  03:00:59.76–03:01:00.56  どこに入れてる?
```

#### T03:01

```text
C3347  03:01:01.34–03:01:01.74  一番右。
H3434  03:01:01.52–03:01:02.16  1番右
C3348  03:01:01.74–03:01:03.34  一番右。
H3435  03:01:02.80–03:01:03.60  一番右。
C3349  03:01:04.06–03:01:05.26  めっちゃ把握してねえな。
H3436  03:01:04.64–03:01:07.36  把握してねえなまあでもあれじゃない、その
C3350  03:01:05.74–03:01:07.02  まあでもあれじゃない?
C3351  03:01:07.02–03:01:11.66  そのパシ行って、どれかしらのさ、あれやるんだったらさ、
H3437  03:01:08.48–03:01:11.84  パシ行って、あ、でもどれかしらのさ、あれやるんだったらさ、
C3352  03:01:11.74–03:01:15.58  え、でも多分これ、あれだぞ、パシフィックが一番素材少ないぞ。
H3438  03:01:11.84–03:01:16.24  え、でも多分これあれだぞ、パシフィックが一番素材少ないぞ。
C3353  03:01:16.54–03:01:16.94  あ、そうなんだ。
H3439  03:01:16.56–03:01:17.20  あ、そうなんだ。
C3354  03:01:16.94–03:01:19.90  ああ、大型C41、USB3.
H3440  03:01:17.28–03:01:20.32  ああ大型c41 usb 3.0
C3355  03:01:19.90–03:01:20.30  0、何、
H3441  03:01:20.48–03:01:21.04  2 4
C3356  03:01:21.66–03:01:22.62  何回も。
H3442  03:01:22.47–03:01:25.11  鍵の素材が結構だるいかもね。
C3357  03:01:24.98–03:01:25.78  鍵の素材誰?
H3443  03:01:25.19–03:01:29.19  鍵の素材誰なんか4つぐらいで、それを作るためにも。
C3358  03:01:26.50–03:01:29.06  4つぐらいで、それを作るためにも。
C3359  03:01:29.54–03:01:30.98  一番少ないのは
H3444  03:01:29.83–03:01:31.35  一番少ないのは
C3360  03:01:33.06–03:01:35.22  204か204か205。
H3445  03:01:33.19–03:01:37.03  204か204か205だからネイズか
C3361  03:01:35.54–03:01:36.82  だから、メイズか
C3362  03:01:40.50–03:01:41.38  204って何だ?
H3446  03:01:40.63–03:01:41.59  204ってなんだ?
C3363  03:01:41.46–03:01:41.94  そっか。
H3447  03:01:41.67–03:01:41.99  そっか
C3364  03:01:42.74–03:01:44.42  まあ、でも素材は鍵プリで
H3448  03:01:42.95–03:01:44.71  でも素材は鍵プリで
C3365  03:01:45.54–03:01:46.10  作りますよ。
H3449  03:01:45.67–03:01:46.31  作りますよ
C3366  03:01:46.82–03:01:48.02  204ユニオンか。
H3450  03:01:46.95–03:01:48.23  204ユニオンか
C3367  03:01:48.98–03:01:52.58  これでもさ次の犯罪1時からはもう決まってるんでしょ?
H3451  03:01:49.03–03:01:52.47  これでもさあ次の犯罪1時からはもう決まってるんでしょ?
C3368  03:01:52.66–03:01:54.90  そのどの犯罪やるにせよ。
H3452  03:01:52.95–03:01:53.27  その
H3453  03:01:53.91–03:01:55.27  どの犯罪やるにせよ
C3369  03:01:57.14–03:01:58.74  決まってるんじゃない?
H3454  03:01:57.35–03:01:59.03  決まってるんじゃないかな
C3370  03:01:58.74–03:02:02.82  で、その、どの犯罪に絞るかは、もう、まだその、
```

#### T03:02

```text
H3455  03:02:00.63–03:02:03.67  どの犯罪に絞るかはもうまだその後で。
C3371  03:02:03.06–03:02:03.38  あとで。
C3372  03:02:03.86–03:02:07.30  今の話、あ、で、その、これから1点突破で、
H3456  03:02:03.99–03:02:08.55  今の話、あ、で、その、これから1点突破でどれやるかって話で、
C3373  03:02:07.30–03:02:08.66  どれやるかって話ね、それは。
H3457  03:02:08.55–03:02:08.95  それは。
C3374  03:02:08.66–03:02:08.98  うん。
H3458  03:02:09.03–03:02:09.83  うんこの
C3375  03:02:09.54–03:02:11.06  で、この三日間ダイヤって。
H3459  03:02:10.55–03:02:12.71  ダイヤってあと2時間あんじゃん?
C3376  03:02:11.14–03:02:12.26  あと2時間あるじゃん?
C3377  03:02:12.65–03:02:13.06  うんうん。
H3460  03:02:12.79–03:02:13.19  うんうん
C3378  03:02:13.70–03:02:16.98  その2時間を、パシの座学に使いたくない?
H3461  03:02:13.83–03:02:17.99  その2時間をパシの座学に使いたくないって思っちゃうんだけど、
C3379  03:02:16.98–03:02:18.02  って思っちゃうんだけど、俺。
H3462  03:02:17.99–03:02:18.23  俺。
C3380  03:02:18.34–03:02:19.54  パシでいいと思うんだよな、もう。
C3381  03:02:19.70–03:02:21.06  準備に使いたい。
H3463  03:02:19.91–03:02:22.95  準備に使いたい、その車詰められたらそうそうだからそれも、
C3382  03:02:21.06–03:02:21.94  その車詰める。
C3383  03:02:21.94–03:02:24.02  あ、そうそう、だから、それも、まあ、言うなれば座学じゃん、
H3464  03:02:22.95–03:02:24.31  まあ、言うなれば座学じゃんその
C3384  03:02:24.02–03:02:24.34  その。
C3385  03:02:24.58–03:02:25.06  うんうん。
H3465  03:02:24.85–03:02:28.77  うんうん、犯罪準備もてか、確かにうち前回
C3386  03:02:25.86–03:02:26.58  犯罪準備も。
C3387  03:02:27.06–03:02:31.36  てか、確かに、うち、前回、言われてた場所と違う場所だから。
H3466  03:02:29.41–03:02:31.73  言われてた場所と違う場所だから、
C3388  03:02:32.56–03:02:33.68  言われてた場所。
H3467  03:02:32.69–03:02:35.01  言われてた場所ちょっと待ってね。
C3389  03:02:33.76–03:02:34.48  ちょっと待ってね。
C3390  03:02:35.28–03:02:38.16  その屋上の人とか作んないといけないものがあるから、
H3468  03:02:35.33–03:02:38.37  そう、屋上の人とか作んないといけないものあるから、
C3391  03:02:38.16–03:02:38.56  ちょっと待って。
H3469  03:02:38.37–03:02:39.81  ちょっと待ってもう多分下の状況
C3392  03:02:38.56–03:02:39.68  もう多分下の状況。
C3393  03:02:39.68–03:02:41.44  わかんないと思うから。
H3470  03:02:40.69–03:02:41.57  わかんないと思うから。
C3394  03:02:41.44–03:02:42.88  まあ実際な、その。
H3471  03:02:41.89–03:02:46.21  実際なその素材やいんだったら、パシーでもいい気がするよな。
C3395  03:02:42.88–03:02:45.92  まあ素材やってるんだったら、パシでもいい気がするよな。
C3396  03:02:46.16–03:02:47.92  えっと、あれか、大型ドリル。
H3472  03:02:46.29–03:02:51.89  えっと、あれか、大型ドリルじゃ一旦パシの準備しようぜパシの準備するんだったら
C3397  03:02:48.56–03:02:49.68  パシの準備しようぜ。
C3398  03:02:50.00–03:02:51.36  えっと、パシの準備するんだったら。
C3399  03:02:52.88–03:02:56.64  傭兵もそうだし、さっきかなえさんが言ったみたいに、
H3473  03:02:53.41–03:02:53.57  そう。
H3474  03:02:53.92–03:02:56.88  傭兵もそうだし、さっき金井さんが言ったみたいに、
C3400  03:02:56.64–03:02:58.96  ペッパーさんに声かけないと無理だと思うな、
H3475  03:02:56.88–03:02:59.28  ペッパーさんに声かけないと無理だと思うな、
C3401  03:02:58.96–03:02:59.20  これ。
H3476  03:02:59.28–03:02:59.76  これ。
C3402  03:02:59.58–03:03:00.06  確かに。
H3477  03:02:59.84–03:03:00.32  確かに。
```

#### T03:03

```text
C3403  03:03:00.70–03:03:00.94  この。
H3478  03:03:00.80–03:03:01.12  この
C3404  03:03:02.70–03:03:05.02  パシやるでいいのか。
H3479  03:03:02.88–03:03:06.40  パシーやるでいいのか、今確認してくれてんのか?
C3405  03:03:05.10–03:03:06.14  今確認してくれてんのか。
C3406  03:03:06.14–03:03:11.02  パシやるで、えっと、パシの準備これからする。
H3480  03:03:06.80–03:03:10.88  パシーやるで、えっと、パシの準備、これからする
C3407  03:03:11.74–03:03:12.14  します。
H3481  03:03:11.76–03:03:12.16  します。
C3408  03:03:12.14–03:03:14.22  で、パシの配置に関しては、えっと。
H3482  03:03:12.24–03:03:17.92  で、パシの配置に関しては、えっと、前回俺たちが決めたやつ
C3409  03:03:15.26–03:03:19.82  前回俺たちが決めたやつと、あとこのかなかなの、
H3483  03:03:18.56–03:03:21.36  と、あとこのカナカナのこの準備してくれたやつ
C3410  03:03:19.82–03:03:21.10  この準備してくれたやつ。
H3484  03:03:22.32–03:03:22.88  を持って。
C3411  03:03:22.38–03:03:22.70  を持って。
C3412  03:03:23.58–03:03:23.90  そうだね。
H3485  03:03:23.68–03:03:24.24  そうだね。
C3413  03:03:24.94–03:03:27.98  えっと、声をかけるっていうので、いいんだよね。
H3486  03:03:25.41–03:03:28.21  えっと、声をかけるっていうのでいいんだよね、
C3414  03:03:27.98–03:03:28.30  その。
H3487  03:03:28.21–03:03:28.85  そのうん
C3415  03:03:28.31–03:03:28.70  うん。
C3416  03:03:29.26–03:03:29.50  うん。
C3417  03:03:29.84–03:03:34.40  いや、そもそも、その、今日、今日パシはもう行くって感じ。
H3488  03:03:31.17–03:03:34.77  そもそも、その、今日今日パシーはもう行くって感じ?
H3489  03:03:34.85–03:03:36.21  え、でも予約しちゃってるんでしょ?
C3418  03:03:34.88–03:03:36.00  え、でも予約しちゃってるんでしょう。
C3419  03:03:36.00–03:03:37.52  うん、行くでいいんじゃないかな。
H3490  03:03:36.29–03:03:38.37  うん、行くでいいんじゃないかな確定
C3420  03:03:38.08–03:03:38.48  確定。
C3421  03:03:38.48–03:03:39.20  予約してるんだ。
H3491  03:03:39.01–03:03:40.45  してるんだもん予約はしてる
C3422  03:03:39.68–03:03:40.40  予約してる。
C3423  03:03:40.80–03:03:41.84  うん、多分帰れる。
H3492  03:03:41.17–03:03:41.97  多分変えれる
C3424  03:03:42.64–03:03:43.60  あ、帰れるんだ。
H3493  03:03:43.01–03:03:43.65  変えれるんだ
C3425  03:03:43.84–03:03:46.40  帰れると、キャンセルができるから。
C3426  03:03:46.88–03:03:47.84  あ、今ね、ミミさんが。
H3494  03:03:47.33–03:03:47.49  ね
C3427  03:03:48.32–03:03:51.92  正直俺なんか、無理やりやんの怪しいなと思ってるけどな、
H3495  03:03:48.61–03:03:52.29  正直、俺なんか無理やりやんの怪しいなと思ってるけどな今。
C3428  03:03:51.92–03:03:52.00  今。
C3429  03:03:53.36–03:03:53.76  どうだろう。
H3496  03:03:53.55–03:03:54.67  どうだろう、いや、わかんない。
C3430  03:03:53.84–03:03:54.40  いや、わかんない。
H3497  03:03:54.75–03:03:55.55  あ、でも言うて
C3431  03:03:54.80–03:03:55.44  でも、言うて。
C3432  03:03:56.08–03:03:57.36  昨日、あの、私が。
H3498  03:03:57.23–03:03:57.55  私が
C3433  03:03:57.52–03:03:57.76  その、
H3499  03:03:58.83–03:04:02.59  そのなんか車詰めるやつとかも全然スムーズにできそうだったら、
C3434  03:03:59.20–03:04:01.99  なんか車詰めるやつとかも全然スムーズにできそうだ。
```

#### T03:04

```text
C3435  03:04:02.00–03:04:05.60  たら俺そこわかんないからさ、自分の一応俺役割はわかってるけど、
H3500  03:04:02.59–03:04:05.79  俺そこわかんないからさ、自分の一応俺役割は分かってるけど、
C3436  03:04:05.60–03:04:08.32  そのクラウンからどうすんのかっていうのはわかってんだけど、
H3501  03:04:05.79–03:04:08.59  そのクラウンからどうすんのかっていうのは分かってんだけど、
C3437  03:04:08.40–03:04:10.96  他の人がポジションも全部いけるんだったら。
H3502  03:04:08.59–03:04:10.75  他の人がポジションも全部いけるんだ
H3503  03:04:10.75–03:04:11.07  ったら
C3438  03:04:12.16–03:04:12.80  って感じかな。
H3504  03:04:12.19–03:04:12.91  って感じかな。
C3439  03:04:12.96–03:04:16.16  車詰めはうちもはうち覚えてる。
H3505  03:04:13.23–03:04:16.67  車詰めはうちもうち覚えてる。
C3440  03:04:16.80–03:04:19.84  いや、リサその車詰めから多分変わってる。
H3506  03:04:16.99–03:04:20.27  いや、リサその車詰から多分変わってる。
C3441  03:04:20.33–03:04:22.08  え、この画像の感じですよね。
H3507  03:04:20.35–03:04:21.95  え、この画像の感じですよね。
C3442  03:04:22.40–03:04:28.16  あのイグナスを下に敷いて、その上にもう一回イグナス敷いて。
H3508  03:04:22.90–03:04:28.42  あのイグナスを下に敷いて、その上にもう1回イグナス敷いて、
C3443  03:04:28.32–03:04:32.40  二段の階段にしてみたいな。
H3509  03:04:28.74–03:04:29.46  2段
H3510  03:04:30.10–03:04:30.34  の
H3511  03:04:31.14–03:04:32.66  階段にしてみたいな
C3444  03:04:33.96–03:04:35.32  あ、昨日そこまでやったか。
H3512  03:04:34.02–03:04:37.46  あ昨日そこまでやったかもう配信外なのか、
C3445  03:04:35.72–03:04:40.20  なんかもう配信外なのか配信中なのかもうどっちもごちゃごちゃでわかんねえや。
H3513  03:04:37.46–03:04:40.42  配信中なのか、もうどっちもごちゃごちゃでわかんねえや。
C3446  03:04:40.44–03:04:42.44  多分昨日配信中にやってたはず。
H3514  03:04:40.66–03:04:44.18  多分昨日配信中にやってたはず1時10分開始です。
C3447  03:04:42.60–03:04:44.04  1時10分開始です。
C3448  03:04:44.04–03:04:49.56  あと2時間で、あの、今までIGLっていうかその指示してくれてた渋春と、
H3515  03:04:44.26–03:04:46.02  あと2時間で、あの、
H3516  03:04:46.02–03:04:49.70  その今までiglっていうか、その指示してくれてた渋春と
C3449  03:04:50.04–03:04:53.56  あの、かなかな2人がいない状況で2時間で、
H3517  03:04:50.98–03:04:53.54  かなかな2人がいない状況で、2時間で。
C3450  03:04:54.20–03:04:57.08  全部俺たちが終わらせられるかっていうのがそもそもの。
H3518  03:04:54.46–03:04:56.78  全部俺たちが終わらせられるかっていうのが、
H3519  03:04:56.78–03:04:57.74  そもそもの。
C3451  03:04:58.12–03:05:01.32  いや、終わらせられるかっていうか終わらせるしかないからやろう。
H3520  03:04:58.22–03:05:01.90  いや、終わらせられるかってか、終わらせるしかないからやろう。
```

#### T03:05

```text
C3452  03:05:01.88–03:05:03.08  まず傭兵を呼びます。
H3521  03:05:02.06–03:05:03.18  まず傭兵を呼びます。
C3453  03:05:03.08–03:05:05.48  だからその時間とかをずらせるんじゃないの?
H3522  03:05:03.26–03:05:05.66  だから、その時間とかをずらせるんじゃないの、
C3454  03:05:05.48–03:05:06.84  その1時10分に撮ってる。
H3523  03:05:05.66–03:05:06.46  その1時10分
H3524  03:05:06.46–03:05:07.02  に撮ってる
C3455  03:05:07.16–03:05:07.88  まあ、
H3525  03:05:08.86–03:05:11.74  のこれずらせるのか、まあそれとも、まあ、
C3456  03:05:09.24–03:05:13.80  ずらせるのか、まあ、それとも、まあ、別にその絶対今日やんなくても、
H3526  03:05:12.06–03:05:16.06  別にその絶対今日やんなくても、俺は正直いいかなと思ってるけどね。
C3457  03:05:13.80–03:05:15.40  俺は正直いいかなと思ってるけどね。
C3458  03:05:16.92–03:05:18.68  まあ、その一応、まあ、全員は揃ってないわけじゃない、
H3527  03:05:17.02–03:05:19.18  まあ、その一応、まあ、全員は揃ってないわけじゃない今日。
C3459  03:05:18.68–03:05:19.00  今日。
C3460  03:05:19.08–03:05:21.32  まあ、でも、経験しとくのは大事だと思うよ。
H3528  03:05:19.26–03:05:23.02  まあでも経験しとくのは大事だと思うよ。
C3461  03:05:21.72–03:05:22.76  まあ、一回もやってないもんね。
C3462  03:05:23.32–03:05:24.04  まあ、まあ、確かに。
C3463  03:05:24.04–03:05:26.76  じゃあ、ちょっと待って、ボスが決めた方がいいんじゃない。
H3529  03:05:25.13–03:05:26.89  え、ちょっと待ってボスが決めた方がいいんじゃない?
C3464  03:05:26.76–03:05:28.20  いや、まあ、確かに、それはそうかも。
H3530  03:05:26.97–03:05:28.33  いや、まあ、確かにそれはそうかも
C3465  03:05:28.20–03:05:29.56  うん。
H3531  03:05:29.77–03:05:34.09  責任をってわけじゃないけど私は、あの、その何
C3466  03:05:29.96–03:05:30.52  確かに、
C3467  03:05:31.56–03:05:35.64  私は、あの、その、何、あの、やんないよりかは、
H3532  03:05:34.73–03:05:38.89  やんないよりかはやった方がいいし失敗してでもいいからやった方がいいじゃあやろうで
C3468  03:05:35.64–03:05:36.36  やった方がいい。
C3469  03:05:36.36–03:05:37.96  失敗してでもいいから、やった方がいい。
C3470  03:05:37.96–03:05:38.52  じゃあ、やろう。
C3471  03:05:38.52–03:05:39.40  で、やろう。
H3533  03:05:39.13–03:05:39.37  やろう
C3472  03:05:39.80–03:05:41.40  両辺より先にこれ。
H3534  03:05:40.57–03:05:41.45  より先にこれ
C3473  03:05:42.22–03:05:46.94  やるって決まった上で時間はずらせるのかずらせないのかをちょっと確認してほしいな
H3535  03:05:42.33–03:05:47.13  やるって決まった上で、その時間はずらせるのかずらせないのかをちょっと確認してほしいな
C3474  03:05:47.34–03:05:48.14  あはいはいはい
H3536  03:05:47.45–03:05:48.17  ああはいはいはい
C3475  03:05:49.18–03:05:55.26  時間をずらせるんだったらその分余裕ができて準備できるから後ろにねそう後ろでも
H3537  03:05:49.29–03:05:52.73  時間をずらせるんだったら、その分余裕ができて準備できるから。
H3538  03:05:53.35–03:05:54.39  後ろにね。
H3539  03:05:54.55–03:05:57.99  そう、後ろでも無理じゃね、これ1時40分、
C3476  03:05:55.90–03:06:01.02  いいじゃねこれ1時40分大型貨物入っちゃってるああもう埋まっちゃったああなるほどね
H3540  03:05:57.99–03:05:59.67  大型貨物船入っちゃってる。
H3541  03:05:59.75–03:06:01.27  ああ、もう埋まっちゃったね。
```

#### T03:06

```text
H3542  03:06:01.35–03:06:03.83  うんじゃあ、あれか本当だ、埋まっちゃった。
C3477  03:06:01.74–03:06:05.18  じゃああれか時間はずらせないそれどこが入ってる?
H3543  03:06:04.15–03:06:05.03  それどこが入
H3544  03:06:05.03–03:06:05.59  ってる?
C3478  03:06:06.14–03:06:09.34  なんとかカペラそこにさ交渉すんのはダメ?
H3545  03:06:06.23–03:06:09.75  なんとかカペラえ、そこにさ、交渉すのはダメ?
C3479  03:06:09.66–03:06:16.12  時間の交換ああ時間の交換向こうは向こうの多分事情があると思うからクレーンむずそうだな、
H3546  03:06:09.83–03:06:09.99  時間
H3547  03:06:11.67–03:06:13.27  は向こうの多分事情があると思うから
H3548  03:06:15.35–03:06:17.11  むずそうだな、それは。
C3480  03:06:16.12–03:06:16.60  それは。
C3481  03:06:18.60–03:06:21.64  シンプルに埋まってて一番最後取ったとかではないのかな?
H3549  03:06:18.95–03:06:21.83  シンプルに埋まってて、一番最後取ったとかではないのかな。
C3482  03:06:21.80–03:06:23.40  まあ一回聞いてみてもいい。
H3550  03:06:21.91–03:06:23.43  まあ、1回聞いてみてもいい。
C3483  03:06:23.96–03:06:26.68  で、これパシやるんだったら、ペッパーさんに声かけていい?
H3551  03:06:24.09–03:06:28.65  で、これパスやるんだったら、ペッパーさんに声かけていい時1時10分でいいと思う。
C3484  03:06:27.24–03:06:28.52  1時10分でいいと思う。
C3485  03:06:28.52–03:06:29.32  1時10分で。
H3552  03:06:28.73–03:06:29.77  1時10分で。
C3486  03:06:29.64–03:06:33.48  まあ一旦ペッパーに声かけてみて、時間が空いてるかどうか聞いてみる。
H3553  03:06:29.85–03:06:33.13  まあ、一旦ペパーに声かけてみて、時間空いてたとこ聞いて
C3487  03:06:33.80–03:06:34.68  ちょっと聞いてみるわ。
H3554  03:06:33.93–03:06:34.81  ちょっと聞いてみるわ。
C3488  03:06:34.68–03:06:38.52  そもそも警察だから大丈夫なのかどうかもあるから。
H3555  03:06:34.89–03:06:38.73  そもそも警察だからいい大丈夫なのかどうかもあるから。
C3489  03:06:38.52–03:06:40.36  大丈夫だと思うけどな、ペッパーさん。
C3490  03:06:40.36–03:06:43.48  いや、でもな、いや、わかんない。
H3556  03:06:40.97–03:06:43.53  あの、聞いてみるわかんない一旦聞い
C3491  03:06:44.52–03:06:45.40  一旦聞いて
H3557  03:06:44.65–03:06:45.29  一旦聞いてみる
C3492  03:06:46.92–03:06:47.24  みる。
C3493  03:06:47.48–03:06:48.68  聞いてほしいんだけど、話を。
H3558  03:06:47.61–03:06:48.41  聞いてほしいんだけど
C3494  03:06:50.22–03:06:51.58  はいもしもしこちらペッパーです
H3559  03:06:50.25–03:06:51.77  はい、もしもし、こちらペッパーです。
C3495  03:06:52.38–03:06:54.30  あっごめんちょっと待ってごめんなさいあと
H3560  03:06:52.60–03:06:54.36  あ、ごめん、ちょっと待ってごめんなさい。
H3561  03:06:54.44–03:06:55.40  あと1分後にかけます。
C3496  03:06:54.54–03:06:57.90  1分もにかけますかなえさんも自分の配置分かってるしでだから私たちの配
H3562  03:06:55.88–03:07:00.44  自分の配置わかってるしでだから私たちの配置をちゃんと金井さんが来るまでに、
C3497  03:06:58.15–03:07:01.98  置をちゃんとかなえさんが来るまでにあのみんなですり合わせして
```

#### T03:07

```text
H3563  03:07:00.44–03:07:02.12  あの、みんなですり合わせして
C3498  03:07:03.10–03:07:08.62  やっとけば私は何がさっきのメイズバンク何が遅かったのか分かってないんだよねそもそも
H3564  03:07:03.24–03:07:08.36  やっとけば、え、私は何がさっきのメイズバンク何が遅かったのか分かってないんだよね、
H3565  03:07:08.36–03:07:08.68  そもそも
C3499  03:07:09.98–03:07:14.70  座学とかをみんな40分たった時に傭兵とかも
H3566  03:07:10.20–03:07:17.16  座学とかをみんな40分経った時に傭兵とかもまだ決まってなかったから、
C3500  03:07:15.10–03:07:20.78  まだ決まってなかったからそれで決まったあとに配置が決まって座学を聞きに行って。
H3567  03:07:17.16–03:07:20.68  それで決まった後に配置が決まって座学を聞きに
C3501  03:07:20.96–03:07:23.20  ちゃったとか、その辺の話。
H3568  03:07:21.31–03:07:25.63  ちゃったとか多分その辺の話をそもそもその配置、
C3502  03:07:23.36–03:07:27.20  そもそもその配置、そのごめん、さっきの話であれなんです。
H3569  03:07:25.95–03:07:29.55  ごめん、さっきの話であれなんですけどその配置とか、
C3503  03:07:27.43–03:07:32.48  あの、その配置とか、あとはその各々のそのなんだろうな。
H3570  03:07:29.55–03:07:30.99  あとはその各々の、その
H3571  03:07:31.95–03:07:32.67  なんだろうな。
C3504  03:07:32.56–03:07:37.12  あの、いや、ここはこういう仕事をしますよっていうのを、
H3572  03:07:32.75–03:07:33.39  あの、や
H3573  03:07:34.27–03:07:37.63  ここはこういう仕事をしますよっていうのを、
C3505  03:07:37.84–03:07:42.56  あの現地でかなかなが多分一人であの結構指示してるんだよね。
H3574  03:07:37.87–03:07:40.91  あの、現地でカナカナが多分一人で、あの、
H3575  03:07:40.91–03:07:42.59  結構指示してるんだよね
C3506  03:07:42.56–03:07:43.04  その、
C3507  03:07:44.24–03:07:50.96  単純にその仕事量がそのそこで一人で指示出してるから結構遅くなっちゃってる。
H3576  03:07:44.43–03:07:47.31  単純に、その仕事量が、その、そこ
H3577  03:07:47.95–03:07:51.23  で一人で指示出してるから、結構遅くなっちゃってる。
C3508  03:07:51.98–03:07:55.26  準備できてる人は準備できてそこで準備はできてるんだけど、
H3578  03:07:52.00–03:07:55.52  その、準備できてる人は準備できて、そこで準備はできてるんだけど、
C3509  03:07:55.26–03:08:00.86  その他の人の配置だったり仕事だったりだとかもう全部その一人で指示出してたじゃん。
H3579  03:07:55.52–03:08:01.12  その他の人の配置だったり、仕事だったりだとかも全部その一人で指示出してたじゃん、
```

#### T03:08

```text
C3510  03:08:00.86–03:08:05.10  さっきのガレージもそうだし屋上配置のなんか仕事の
H3580  03:08:01.12–03:08:01.92  さっきのガレージ
H3581  03:08:02.72–03:08:08.64  もそうだし、屋上配置のなんか仕事のなんかこういうことするんだよとかもそうだし、
C3511  03:08:05.66–03:08:08.22  なんかこういうことするんだよとかもそうだし
C3512  03:08:08.86–03:08:13.02  車のさ正面さどういうなんか詰め方するんだよみたいなのもそうだし
H3582  03:08:09.04–03:08:13.52  車のさ、正面さ、どういうなんか詰め方するんだよみたいなのもそうだし、
C3513  03:08:13.50–03:08:15.58  そういうの全部一人で指示出してる結果、
H3583  03:08:13.76–03:08:14.64  そういうのを全部一人
H3584  03:08:14.64–03:08:19.52  で指示出してる結果、その時間が足りなくてみたいなことになっちゃってる。
C3514  03:08:15.58–03:08:22.06  その時間が足りなくてみたいなことになっちゃってる座学すらもやってないやつだから
H3585  03:08:19.60–03:08:22.08  座学すらもやってないやつだから。
H3586  03:08:22.69–03:08:26.53  はいはい、まあ、そのしょうがないって言っちゃったらちょっとあれだけど、
C3515  03:08:22.78–03:08:25.98  まあしょうがないって言っちゃったらちょっとあれだけど
C3516  03:08:27.26–03:08:33.42  まあ初めてもうほんとにマジでやったことなかったとこだしまあまあそれはねはいまあ確かに
H3587  03:08:27.33–03:08:28.13  まあ、初めて
H3588  03:08:28.77–03:08:30.93  もう本当にマジでやったことなかったってことだし。
H3589  03:08:31.01–03:08:33.41  まあまあそれはね、うんはいまあすみません
C3517  03:08:34.22–03:08:37.18  そうそれが誤って遅れちゃってる
H3590  03:08:35.01–03:08:37.65  が相まって、その遅れちゃってる?
H3591  03:08:37.81–03:08:38.05  うん
C3518  03:08:38.78–03:08:46.06  遅れてる問題に関してはまあいいですかはいあのすごいずっと気になってたことがあってはい
H3592  03:08:38.93–03:08:40.37  遅れてる問題に関しては。
H3593  03:08:40.45–03:08:40.61  うん
H3594  03:08:41.73–03:08:42.45  いいですか?
H3595  03:08:42.77–03:08:46.13  はい、あの、すごいずっと気になってたことがあって、
C3519  03:08:46.38–03:08:51.42  あの結構何かその無線とかほんとに私が言えたことじゃない
H3596  03:08:46.45–03:08:49.41  あの、結構なんかその無線とか
H3597  03:08:50.13–03:08:51.41  本当に私が言ったことじゃない。
C3520  03:08:51.98–03:08:54.16  んですけどなんか無線とかもそうなんだけど、
H3598  03:08:52.10–03:08:54.42  んですけど、なんか無線とかもそうなんだけど、
C3521  03:08:54.16–03:08:57.84  結構誰かが喋ってる間に誰かがかぶせて喋るとか
H3599  03:08:54.42–03:08:58.18  結構誰かが喋ってる間に誰かが被せて喋るとか、
C3522  03:08:58.16–03:09:01.76  なんか今とかもそうだけど耳たやが喋ってる時とかにみんな
H3600  03:08:58.34–03:09:01.70  なんか今とかもそうだけど、耳たやが喋ってる時とかに、
```

#### T03:09

```text
H3601  03:09:01.70–03:09:04.02  みんなじゃあこうした方がいいと思うからっていう
C3523  03:09:02.00–03:09:04.80  じゃあこうした方がいいと思うからっていう時になんかこう
H3602  03:09:04.02–03:09:08.58  時に、なんか、こう、チラチラと別のことしてる人たちがいたりとかして、
C3524  03:09:05.36–03:09:08.32  チラチラと別のことしてる人たちがいたりとかして、
C3525  03:09:08.40–03:09:11.28  後でこうなんかえ次のってなんだっけど
H3603  03:09:08.58–03:09:11.78  後でこうなんか、え、次のってなんだっけど、
H3604  03:09:11.78–03:09:15.94  どう、どうなんだっけみたいな会話が何度も発生するみたいなのがめっちゃ多い
C3526  03:09:11.92–03:09:16.40  どうなんだっけみたいな会話が何度も発生するみたいなのがめっちゃ多いなってすごい
H3605  03:09:15.94–03:09:20.26  なって、すごい思ってて、なんかそういうのとことかもすごいなんか、
C3527  03:09:16.40–03:09:19.84  思っててなんかそういうのとかもすごいなんか
H3606  03:09:20.26–03:09:22.98  こう、時間を押したりとかする原因になったりするから。
C3528  03:09:20.32–03:09:24.16  時間をしたりとかする原因になったりするからなんかせめてその
H3607  03:09:23.56–03:09:27.64  なんか、せめてそのハルくんとかなえさんと耳たが喋ってる時は、
C3529  03:09:24.58–03:09:30.02  はるくんとかなえさんと耳たやがしゃべってる時は何かかぶせないとかと
H3608  03:09:27.64–03:09:28.28  こう、なんか
H3609  03:09:29.08–03:09:31.64  被せないとか、こう、なんか、とりあえず一旦、
C3530  03:09:30.74–03:09:34.42  りあえずいったんしゃべるまで待つしゃべり終わるまで待つとか
H3610  03:09:31.64–03:09:37.40  その喋るまで待つ、喋り終わるまで待つとかなんかその統率が取れてないと、
C3531  03:09:34.66–03:09:40.26  統率が取れてないと結構厳しいそうみたいな何かこう
H3611  03:09:37.40–03:09:38.36  結構厳しい
H3612  03:09:39.00–03:09:43.40  そうみたいななんかこうなんかこう別のこと確認したいとかも、
C3532  03:09:40.98–03:09:45.94  何かこう別のこと確認したいとかも結構割とみんなあると思うんですけど何か
H3613  03:09:43.40–03:09:46.12  結構割とみんなあると思うんですけど、なんか
C3533  03:09:46.50–03:09:49.30  しゃべってる時に別の人とかに
H3614  03:09:46.76–03:09:49.48  喋ってる時に、あの、こう、別の人とかに、
H3615  03:09:49.48–03:09:52.68  こう、なんか、え、これって何だっけみたいな感じで聞いちゃうと、
C3534  03:09:50.42–03:09:51.22  これって何だっけ?
C3535  03:09:51.22–03:09:54.74  みたいな感じで聞きに行っちゃうとそれで大事なこと聞き逃して何か。
H3616  03:09:52.68–03:09:54.84  それで大事なこと聞き逃してなんか
C3536  03:09:55.08–03:09:59.64  また別で無線でこれってなんだっけみたいなので大事な無線聞き逃したりとかみたいな
H3617  03:09:55.36–03:09:57.76  また別で無線で、え、これってなんだっけみたいなので、
H3618  03:09:57.76–03:10:02.24  大事な無線聞き逃したりとかみたいなのがめっちゃ気になってて、
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 03:10–03:20

[03:10](#t0310) · [03:11](#t0311) · [03:12](#t0312) · [03:13](#t0313) · [03:14](#t0314) · [03:15](#t0315) · [03:16](#t0316) · [03:17](#t0317) · [03:18](#t0318) · [03:19](#t0319)

#### T03:10

```text
C3537  03:10:00.12–03:10:05.48  のがめっちゃ気になっててなんかそれやめたいなって思ってましたずっと
H3619  03:10:02.24–03:10:05.76  なんかそれやめたいなって思ってました、ずっと
C3538  03:10:06.76–03:10:07.80  まあそうだね
H3620  03:10:06.80–03:10:08.00  まあそうだね以上です。
C3539  03:10:08.99–03:10:11.24  フィードバックとかに関しては多分それでいい
H3621  03:10:10.48–03:10:12.64  多分それでいいと思う。
C3540  03:10:11.88–03:10:17.48  と思う何回も同じ話をしなきゃいけない場面は結構確かにある
H3622  03:10:12.80–03:10:18.64  まあ、何回も同じ話をしなきゃいけない場面は結構確かにあっから。
C3541  03:10:18.28–03:10:24.36  からやっぱりその無線が混戦しちゃう時ってどうしてもあると思うんだよねその犯罪の例えば
H3623  03:10:19.04–03:10:19.44  やっぱりその
H3624  03:10:20.40–03:10:23.04  無線が混戦しちゃうときってどうしてもあると思うんだよね、
H3625  03:10:23.12–03:10:23.92  その犯罪の。
H3626  03:10:24.29–03:10:28.29  例えば準備してる時でなんか緑橋どうとか高速道みたいな、
C3542  03:10:24.36–03:10:29.32  準備してる時でなんか緑橋どうとか高速道みたいなそういうのはまあしょうがないとして。
H3627  03:10:28.29–03:10:31.33  そういうのはまあしょうがないとして、基本的にはそういうの
C3543  03:10:30.08–03:10:34.40  基本的にはそういうのをだから大事な話をしたい人がちょっと
H3628  03:10:31.97–03:10:34.77  だから大事な話をしたい人が、まあ、ちょっと、
H3629  03:10:34.77–03:10:36.77  ちょっと、みんな1回聞けるみたいな感じで、
C3544  03:10:34.88–03:10:38.24  みんな一回聞けるみたいな感じでちょっと一回落ち着かせる
H3630  03:10:36.77–03:10:38.37  ちょっと1回落ち着かせる
C3545  03:10:39.76–03:10:39.92  のが
H3631  03:10:39.97–03:10:40.29  のが
C3546  03:10:42.40–03:10:46.40  いいのかいいねうんまあそれしかないねもう
H3632  03:10:42.53–03:10:43.89  いいのかいいね
H3633  03:10:45.57–03:10:46.69  それしかないね、もう
C3547  03:10:47.60–03:10:51.36  とりあえず時間ももう時間だからのしさんにさっきのペ
H3634  03:10:47.73–03:10:53.17  とりあえず時間ももう時間だからのせたさっきのペッパーペッパーさんに電話した結果だ
C3548  03:10:51.52–03:10:53.36  ッパーさんに電話した結果どうだったの?
C3549  03:10:53.76–03:10:59.20  えっいやあの電話した瞬間あれだったから切ったああもう一回お願いしていいっすか?
H3635  03:10:53.95–03:10:57.63  え、いや、あの、電話した瞬間、あれだったから切った。
H3636  03:10:57.71–03:10:59.31  ああ、もう一回お願いしていいすか?
C3550  03:10:59.44–03:11:04.20  多分ペッパーさんが捕まらないと多分そもそもパシャの準備できないからそうだね。
H3637  03:10:59.47–03:11:03.71  うん、多分ペッパーさんが捕まらないと、多分そもそもパシャの準備できないから、
```

#### T03:11

```text
H3638  03:11:03.79–03:11:04.19  そうだね。
C3551  03:11:04.20–03:11:08.20  まず傭兵とか呼ぶ前にペッパーさんが来れるかどうかを聞いた方がいいかも。
H3639  03:11:04.35–03:11:05.95  まず傭兵とか呼ぶ前にペッ
H3640  03:11:05.95–03:11:08.35  パーさんが来れるかどうかを聞いた方がいいかも。
C3552  03:11:08.20–03:11:14.20  ペッパーさん警察だから対応側だから立場的にきつい可能性が結構高いので、
H3641  03:11:08.43–03:11:11.71  ペッパーさん、警察だから、対応側だから、
H3642  03:11:12.11–03:11:15.63  立場的にきつい可能性が結構高いので、1回、
C3553  03:11:15.24–03:11:18.12  1回そのペッパーさんが大丈夫か大丈夫じゃないか聞いてで、
H3643  03:11:15.63–03:11:17.79  そのペッパーさんが大丈夫か大丈夫じゃないか聞
H3644  03:11:17.79–03:11:18.99  いて、で、そのけ
C3554  03:11:18.12–03:11:18.83  そのけっ。
C3555  03:11:19.64–03:11:22.68  てか大丈夫じゃなかったらパシーやるかどうかをもう1回話した方がいいかも。
H3645  03:11:19.79–03:11:21.95  が大丈夫じゃなかったら、パシーやるかどうか、
H3646  03:11:21.95–03:11:22.91  もう1回話した方がいいかも。
C3556  03:11:23.41–03:11:23.96  うん。
H3647  03:11:23.67–03:11:25.43  うん結果お願いしていいですかね。
C3557  03:11:23.96–03:11:25.24  結果お願いしていいですかね。
C3558  03:11:25.24–03:11:26.20  ちょっと聞きますわ。
H3648  03:11:25.51–03:11:26.31  ちょっと聞きますわ。
H3649  03:11:26.39–03:11:30.55  そう、まず俺たちのその大前提としてペッパーさんが出て
C3559  03:11:26.44–03:11:30.20  まず俺たちのその大前提としてペッパーさんが出て、
C3560  03:11:31.00–03:11:35.80  あのあ時間を作ってくれないと大型の準備がそもそもできない。
H3650  03:11:32.23–03:11:36.31  時間を作ってくれないと、大型の準備がそもそもできない。
H3651  03:11:36.47–03:11:39.11  そのどういう意図でこういう配置になって、
C3561  03:11:36.54–03:11:38.54  そのどういう意図でこういう配置になって、
C3562  03:11:38.94–03:11:42.22  こういう詰め方をしてるのかがわかんないじゃん。
H3652  03:11:39.11–03:11:42.39  こういう詰め方をしてるのかがわかんないじゃん。
H3653  03:11:42.47–03:11:43.99  そこの画像の通りにか、あの
C3563  03:11:42.54–03:11:45.98  この画像の通りにかあの車を詰めたとて
H3654  03:11:44.63–03:11:48.15  車を詰めたとて、どういう効果があるのか、
C3564  03:11:46.38–03:11:51.50  どういう効果があるのかどうでこのここでガレージを封鎖したから、
H3655  03:11:48.15–03:11:51.91  どうで、このここでガレージを封鎖したから、
C3565  03:11:51.82–03:11:55.02  次じゃあ警察どうしてくるよねみたいなのが俺たちわかんないから
H3656  03:11:51.91–03:11:55.03  次じゃあ警察どうしてくるよねみたいなのが俺たちわかんないから。
C3566  03:11:55.74–03:12:00.78  それを説明してくれる人がいないからペッパーさんがいないとだから昨日さあ
H3657  03:11:55.84–03:11:58.32  で、それを説明してくれる人がいないから、
H3658  03:11:58.32–03:11:59.36  ペッパーさんがいないと。
H3659  03:11:59.44–03:12:00.96  だから昨日さあ
```

#### T03:12

```text
C3567  03:12:01.50–03:12:06.30  まあしたね一応最新でだから昨日のやつと違う。
H3660  03:12:01.60–03:12:07.36  まあしたね、一応配信でいや、昨日のやつと違う?
C3568  03:12:07.18–03:12:08.70  ちょっと多分さあ
H3661  03:12:07.44–03:12:10.24  ちょっと多分さあれ違うすかいや、あの
C3569  03:12:10.06–03:12:16.78  配置も変わってるよそう配置も変わってるのとあとあのえっこれ多分違うよなあのさ
H3662  03:12:11.44–03:12:15.04  そう、配置も変わってるのと、あと、あの、
H3663  03:12:15.04–03:12:16.32  これ多分違うよな。
H3664  03:12:16.40–03:12:16.80  あのさ
C3570  03:12:17.74–03:12:19.83  2枚このさ1
H3665  03:12:17.92–03:12:20.24  2枚じゃないこのさ、1
C3571  03:12:21.90–03:12:26.30  何て言うんだ中からって書いてあるとこの画像のこのドアのとこにさ
H3666  03:12:22.00–03:12:26.40  なんて言うんだ、中からって書いてあるとこの画像のこのドアのとこにさ。
C3572  03:12:27.02–03:12:30.70  このちっこいバンみたいなの止まってるやつとかこれ知らないでしょだって多分
H3667  03:12:27.30–03:12:29.38  このちっこいバンみたいな止まってるやつとか、
H3668  03:12:29.38–03:12:31.30  これ知らないでしょ、多分。
C3573  03:12:31.74–03:12:38.14  まあ俺ちょっと中の車に関してはちょっと分からんなそうでも多分さこれも全部把握しよう
H3669  03:12:31.94–03:12:34.50  ま、俺ちょっと中の車に関してはちょっと分からんな。
H3670  03:12:34.58–03:12:36.66  え、そうでも多分さ、これも全部
H3671  03:12:37.62–03:12:41.30  把握し、昨日やってなかったし昨日、あの血絶、
C3574  03:12:39.90–03:12:47.34  昨日あの血舌これ外の門えっとねドア外の通路のところを警察が誘爆して全部爆発させたら
H3672  03:12:41.38–03:12:46.26  これ外の門、えっとね、ドア外の通路のところを警察が誘爆して、
H3673  03:12:46.26–03:12:49.62  全部爆発させたら、中のうちの、うちと裏目ちゃん
C3575  03:12:47.82–03:12:51.34  中のうちのうちと裏目ちゃんのどっちかが車を運転して
H3674  03:12:49.62–03:12:53.38  のどっちかが車を運転して、あ、バックさせて、
C3576  03:12:52.14–03:12:58.86  バックさせてこのドアを止めるっていう話なのよこれでも多分その話って聞いてないじゃん
H3675  03:12:53.38–03:12:55.70  このドアを止めるっていう話なのよ、これ。
H3676  03:12:56.58–03:12:59.38  でも多分その話って聞いてないじゃん。
H3677  03:12:59.86–03:13:00.82  あ、聞いてないですね。
C3577  03:12:59.90–03:13:03.42  聞いてないですねそうだから多分そういうのの話を知ってるのが
```

#### T03:13

```text
H3678  03:13:00.90–03:13:04.82  いやそうだから、多分そういうのの話を知ってるのが叶えさんで、
C3578  03:13:03.90–03:13:07.58  かなえさんででかなえさんが今いないからかなえさんの代わりをできる
H3679  03:13:04.82–03:13:08.58  で、金井さんが今いないから、金井さんの代わりをできるのがペッパーさん
C3579  03:13:07.74–03:13:09.98  のがペッパーさんしかいないんだよね話ができるのが。
H3680  03:13:08.58–03:13:10.10  しかいないんだよね、話ができるのが。
H3681  03:13:10.18–03:13:14.10  一緒に、こう、一緒にこれを作ったのが、そもそもペッパーさんっていう話だったから、
C3580  03:13:10.48–03:13:13.84  一緒にこれを作ったのがそもそもペッパーさんっていう話だったから、
C3581  03:13:13.84–03:13:17.36  ペッパーさんだったら意図を理解して全部説明してくれるよねっていうので、
H3682  03:13:14.10–03:13:17.78  ペッパーさんだったら意図を理解して全部説明してくれるよねっていうので、
C3582  03:13:18.00–03:13:20.72  今そのペッパーさんに連絡を取ってるんだけど、
H3683  03:13:18.10–03:13:20.58  今そのペッパーさんに連絡を取ってるんだ
H3684  03:13:20.58–03:13:23.30  けど、そもそもの配置が変わってる時点で、
C3583  03:13:20.72–03:13:22.80  そもそもの配置が変わってる時点で、
C3584  03:13:23.60–03:13:29.28  あのその配置って何どうするんだよって説明できる人が今現状うちにいないじゃん。
H3685  03:13:23.62–03:13:23.78  あの
H3686  03:13:25.12–03:13:29.84  その配置って何どうするんだよって説明できる人が今現状うちにいないじゃん。
C3585  03:13:30.72–03:13:31.04  うん。
H3687  03:13:30.80–03:13:34.48  うん、うん、な結局ね、そのなんだろう、い、
C3586  03:13:31.44–03:13:31.83  うん。
C3587  03:13:31.84–03:13:36.00  な結局ね、そのなんだろう、本当に意図がわかんないとね、
H3688  03:13:34.56–03:13:38.48  本当に意図がわかんないとねなんか強みを生かせないしっていうのはありそう
C3588  03:13:36.32–03:13:38.16  なんか強みを生かせないしっていうのあるよね。
C3589  03:13:38.16–03:13:41.36  ペッパーさん聞いてみてもらって一旦。
H3689  03:13:39.60–03:13:41.44  聞いてみてもらって、一旦
C3590  03:13:41.60–03:13:42.08  うん。
C3591  03:13:42.08–03:13:42.96  それ次第だな。
H3690  03:13:42.32–03:13:43.12  それ次第だな。
C3592  03:13:43.04–03:13:43.68  呼んでみるか。
H3691  03:13:43.20–03:13:44.00  呼んでみるか。
C3593  03:13:44.50–03:13:45.94  今、のせさんが聞いてた。
H3692  03:13:44.64–03:13:46.24  今、能勢さんが聞いてた
H3693  03:13:46.88–03:13:50.72  えっこれって中のあれですよね、このスプーチンのやつって、
C3594  03:13:46.90–03:13:50.58  え、これって中のあれですよね、このスプーチのやつって。
C3595  03:13:50.66–03:13:52.66  えっと、中のやつだけど。
H3694  03:13:50.72–03:13:52.72  えっと、中のやつだけど、
C3596  03:13:53.30–03:13:55.78  屋上のこともペッパーさんはわかるってことですか。
H3695  03:13:53.52–03:13:55.60  屋上のこともペッパーさんは分かるってことですか?
C3597  03:13:56.10–03:13:57.30  それはわからん。
H3696  03:13:56.51–03:13:57.47  それはわからん。
C3598  03:13:57.78–03:13:59.38  僕一緒にやったことがあるって。
C3599  03:13:59.78–03:14:00.82  あ、そう、だから多分。
H3697  03:13:59.87–03:14:05.15  あ、そうだから多分そうだね、この配置の人は何をやるっていうのも把握してるってこと
```

#### T03:14

```text
C3600  03:14:01.22–03:14:05.46  そうだね、この配置の人は何をやるっていうのも把握してるってことじゃないかな。
H3698  03:14:05.15–03:14:06.03  じゃないかな。
C3601  03:14:06.10–03:14:08.58  屋上はなんか昨日聞いた通りなのかなと思って。
H3699  03:14:06.27–03:14:08.75  屋上はなんか昨日聞いた通りなのかなと思って。
C3602  03:14:08.58–03:14:10.10  ごめん、とりあえず、あの。
H3700  03:14:08.91–03:14:11.87  ごめん、とりあえずあのてうん、とりあえず
C3603  03:14:11.14–03:14:14.50  うん、とりあえず聞かないと、多分中ができない時点で。
H3701  03:14:12.03–03:14:16.11  聞かないと、多分、中ができない時点で外もでき、
C3604  03:14:14.76–03:14:19.48  外もできできないわけじゃないんだけど中ができない時点でパシリ全体には関わるから
H3702  03:14:16.11–03:14:19.87  できないわけじゃないんだけど、中ができない時点でパシー全体には関わるから。
C3605  03:14:20.04–03:14:23.80  お願いします一旦電話しちゃおうかちょっと待って野瀬さんのその
H3703  03:14:20.19–03:14:20.51  お願いします
C3606  03:14:24.36–03:14:26.84  電話してもらってペッパーさんに電話していい?
H3704  03:14:24.65–03:14:25.29  電話してもらって
H3705  03:14:26.09–03:14:27.13  電話していい?
C3607  03:14:27.08–03:14:28.12  うんうんいいよ
H3706  03:14:27.21–03:14:28.41  うん、いいよ
C3608  03:14:29.40–03:14:35.80  OKじゃあ電話するねそれがまずあの電話しないことには始まらないから進まないから話が
H3707  03:14:29.53–03:14:31.13  オッケーじゃ電話するね。
H3708  03:14:31.45–03:14:34.89  それがまず、あの、電話しないことには始まらないから、
H3709  03:14:34.89–03:14:36.01  進まないから話が。
C3609  03:14:36.28–03:14:40.60  はいもしもしこちらペッパーですすいませんペッパーさん1分以上過ぎてました
H3710  03:14:36.33–03:14:38.25  はい、もしもし、こちらペッパーです。
H3711  03:14:38.33–03:14:41.21  すいません、ペッパーさん、1分以上過ぎてました。
C3610  03:14:41.48–03:14:44.20  あ大丈夫ですよどうかなさいましたかえっとですね
H3712  03:14:41.53–03:14:43.45  あ、大丈夫ですよ、どうかなさいましたか?
H3713  03:14:43.77–03:14:49.61  えっと、ですね、私たち今パシフィックを1時10分からやりたいなって話をしてて、
C3611  03:14:44.60–03:14:50.84  私たち今パシフィックを1時10分からやりたいなって話をしててはいで、
H3714  03:14:49.93–03:14:53.29  はいで、えっと、その配置を決めてくれた
C3612  03:14:50.84–03:14:53.16  えっとその配置を決めてくれたのが、
H3715  03:14:53.29–03:14:53.61  のが
C3613  03:14:54.12–03:14:58.36  あとこういう風に車を詰めたりするんだよって詰め物をあの
H3716  03:14:54.39–03:14:57.59  あと、こういう風に車を詰めたりするんだよって詰め物を、
H3717  03:14:57.75–03:14:58.55  あの、
C3614  03:14:59.40–03:15:01.72  知ってるのがかなえさんしかいないんですよ。
H3718  03:14:59.67–03:15:02.07  知ってるのがかなえさんしかいないんですよ。
```

#### T03:15

```text
C3615  03:15:02.36–03:15:02.68  はい。
H3719  03:15:02.39–03:15:06.71  はいで、その金さんが今ちょっと1時まで戻ってこれなくて、
C3616  03:15:02.76–03:15:06.36  で、そのかなえさんが今ちょっと1時まで戻ってこれなくて、
C3617  03:15:06.84–03:15:07.24  はい。
H3720  03:15:07.03–03:15:07.35  はい
H3721  03:15:07.99–03:15:11.03  で、金井さんが、あの、最後にこれ
C3618  03:15:08.04–03:15:10.68  で、かなえさんがあの最後にこれ
C3619  03:15:11.81–03:15:15.32  ペッパーさんと昔この作った配置だから、
H3722  03:15:11.99–03:15:13.27  ペッパーさんと昔
H3723  03:15:13.91–03:15:19.67  この作った配置だから、その、ペッパーさんに聞いてくれたら分かるかもみたいなのを、
C3620  03:15:16.04–03:15:21.24  そのペッパーさんに聞いてくれたらわかるかもみたいなのをこう言い残して最後に
H3724  03:15:19.67–03:15:21.43  こう、言い残して、最後に
C3621  03:15:22.12–03:15:23.16  いなくなったんですね。
H3725  03:15:22.23–03:15:23.35  いなくなったんですね。
C3622  03:15:24.00–03:15:28.72  はい、そうで、でもちょっと今ペッパーさんって警察じゃないですか?
H3726  03:15:24.25–03:15:28.97  はいはいそうででもちょっと今ペッパーさんって警察じゃないですか。
C3623  03:15:29.36–03:15:29.76  はい、
H3727  03:15:29.45–03:15:29.77  はい
H3728  03:15:30.49–03:15:30.57  こ
C3624  03:15:31.20–03:15:32.88  教えれるんですかね?
H3729  03:15:31.77–03:15:33.93  教えれるんですかね、立場的に
C3625  03:15:32.88–03:15:33.84  立場的に。
C3626  03:15:34.96–03:15:36.32  ああ、いいっすよ。
H3730  03:15:35.21–03:15:36.33  ああ、いいっすよ
C3627  03:15:37.60–03:15:38.40  大丈夫ですか?
H3731  03:15:37.93–03:15:41.93  大丈夫ですか、いや、全然本当に立場的に結構厳しそうだったら。
C3628  03:15:38.40–03:15:43.20  いや全然本当に立場的に結構厳しそうだったらあいいっすよ。
H3732  03:15:42.25–03:15:44.17  ああ、いいっすよ、全然。
C3629  03:15:43.20–03:15:45.04  全然いいんですか?
H3733  03:15:44.49–03:15:45.37  いいんですか?
C3630  03:15:45.60–03:15:46.48  はい、いいですよ。
H3734  03:15:45.69–03:15:49.29  はい、いいですよ、行きますね、足まで。
C3631  03:15:47.44–03:15:48.32  じゃ行きますね。
C3632  03:15:48.48–03:15:50.72  足まで本当にありがとうございます。
H3735  03:15:49.77–03:15:51.53  本当にありがとうございますあ、ちょっと待ってください、
C3633  03:15:50.72–03:15:51.36  あ、ちょっと待ってください。
C3634  03:15:51.36–03:15:53.52  えっといつから準備するのかも。
H3736  03:15:51.53–03:15:51.69  えっと
H3737  03:15:52.34–03:15:55.46  いつから準備するのかも多分すぐ取りかかると思うんですけど、
C3635  03:15:53.52–03:15:56.48  多分すぐ取り掛かるとは思うんですけど、ちょっともう1回電話していいですか?
H3738  03:15:55.46–03:15:56.74  ちょっともう1回電話していいですか?
C3636  03:15:56.96–03:15:58.16  準備するとき電話ください。
H3739  03:15:57.14–03:15:58.34  準備する時電話ください。
C3637  03:15:58.16–03:15:58.56  はい。
H3740  03:15:58.42–03:15:59.54  はい、わかりました。
C3638  03:15:58.88–03:15:59.28  わかりました。
C3639  03:15:59.44–03:16:00.40  ありがとうございます。
H3741  03:15:59.70–03:16:00.50  ありがとうございます。
```

#### T03:16

```text
C3640  03:16:00.40–03:16:01.28  また電話します。
H3742  03:16:00.58–03:16:01.38  また電話します。
C3641  03:16:01.28–03:16:01.60  お願いします。
H3743  03:16:10.50–03:16:12.74  500毎回500前後って感じ
C3642  03:16:13.19–03:16:15.92  えっと、ペッパーさんは教えてくれるって来た。
H3744  03:16:13.78–03:16:16.42  ペッパーさんは教えてくれるって来た。
C3643  03:16:16.33–03:16:16.64  おお。
C3644  03:16:17.60–03:16:18.48  いいですよって。
H3745  03:16:17.70–03:16:18.66  いいですよって。
C3645  03:16:18.80–03:16:19.28  今から。
H3746  03:16:18.98–03:16:19.78  今からいける。
C3646  03:16:19.52–03:16:19.84  いける。
C3647  03:16:20.32–03:16:21.68  あ、多分今からいけると思う。
H3747  03:16:20.51–03:16:21.79  あ、多分今から行けると思う。
C3648  03:16:21.68–03:16:24.48  今からパシ行きますねって言われたから、こっちが準備開始するときに、
H3748  03:16:21.87–03:16:23.39  今からパシ行きますねって言われたから、
H3749  03:16:23.39–03:16:26.35  こっちが準備開始する時にもう1回折り返しますって言った。
C3649  03:16:24.48–03:16:25.92  もう一回折り返しますって言った。
C3650  03:16:26.16–03:16:28.64  そのまま始まってもいい装備でいかない。
H3750  03:16:26.43–03:16:29.15  そのまま始まってもいい装備でいかない?
C3651  03:16:30.26–03:16:32.42  犯罪始まってもいい装備で。
H3751  03:16:30.51–03:16:32.51  犯罪始まってもいい装備で。
H3752  03:16:32.59–03:16:34.35  確かに万能がまあないとできない。
C3652  03:16:32.74–03:16:34.74  万能がまあないとできない。
H3753  03:16:34.43–03:16:34.91  10とか
C3653  03:16:35.54–03:16:38.66  万能の数的にはまあ2回はいけんじゃないですか。
H3754  03:16:35.79–03:16:38.59  万能の数的にはまあ2回はいけんじゃない
H3755  03:16:39.87–03:16:46.35  と大型カッターとか作ったりとか15分後ぐらいにパシ集合とかをまたしてもいい、
C3654  03:16:40.10–03:16:42.26  大型カッターとか作ったりとか。
C3655  03:16:42.26–03:16:46.18  15分後ぐらいにパシ集合とかをまたしてもいい。
C3656  03:16:46.18–03:16:47.46  ちょっとなんかいろいろ足りなくて。
H3756  03:16:46.35–03:16:51.39  ちょっとなんか色々足りなくてok15分後に15分後にパシ集合でok?
C3657  03:16:47.86–03:16:51.30  15分後にパシ集合でOK?
C3658  03:16:51.62–03:16:52.34  うん、OK。
H3757  03:16:52.39–03:16:52.79  オッケー
C3659  03:16:53.62–03:16:54.42  ここにいない人いないよ。
H3758  03:16:53.67–03:16:54.71  ここにいない人いないよ。
H3759  03:16:55.99–03:16:57.59  私がギミック担当だから持って。
H3760  03:16:57.99–03:17:00.79  40分40分ね、40分パッシマエ集合ね。
C3660  03:16:58.18–03:16:58.90  40分ね。
C3661  03:16:58.90–03:17:00.58  40分パシ前集合ね。
```

#### T03:17

```text
C3662  03:17:05.36–03:17:06.48  えっとはい
H3761  03:17:05.59–03:17:06.07  えっと
C3663  03:17:11.03–03:17:12.16  もしもし
H3762  03:17:13.91–03:17:14.31  はい、もし
H3763  03:17:15.91–03:17:20.95  あ、もしもし、えっと、40分にパシマエ集合でお願いできますか?
C3664  03:17:15.92–03:17:20.80  あっもしもしえっと40分にパシマイ集合でお願いできますか
C3665  03:17:21.36–03:17:24.72  すいませんほんまにありがとうございますはい、
H3764  03:17:22.05–03:17:24.13  すいません、ほんまにありがとうございます。
H3765  03:17:24.61–03:17:25.57  はい、失礼します
C3666  03:17:24.72–03:17:25.52  失礼します
C3667  03:17:29.52–03:17:34.96  OKじゃあちょっと待ってこの40あれかも傭兵も決めた方がいいかもああそうだそうだ
H3766  03:17:29.73–03:17:32.37  okじゃあちょっと待って、この40、あれかも、
H3767  03:17:32.45–03:17:34.13  傭兵も決めた方がいいかも。
H3768  03:17:34.21–03:17:35.57  あ、そうだそうだ。
H3769  03:17:36.05–03:17:37.97  多分、1回はできる、明日はできる。
C3668  03:17:36.16–03:17:40.88  1回はできる、明日はできるえっと4人か15人だから4人4人
H3770  03:17:38.05–03:17:40.61  えっと、4人か、15人だから、4人。
H3771  03:17:40.69–03:17:41.09  4人
C3669  03:17:42.32–03:17:42.56  えっと
C3670  03:17:43.92–03:17:45.28  セリにかけますとりあえず
H3772  03:17:44.05–03:17:45.33  セリにかけます、とりあえず
C3671  03:17:46.48–03:17:48.88  セリ無理セリ無理セリ無理OKですあの
H3773  03:17:46.61–03:17:48.45  セリフ、セリフセリムリオッケーです。
H3774  03:17:48.69–03:17:51.17  あの、言ったけど、警察にタイミングで入るんで。
C3672  03:17:49.12–03:17:53.52  言ったけど警察にタイミング入るんでああ警察やめたって言ってたよ、
H3775  03:17:51.66–03:17:54.62  あー、警察やめたって言ってたよ、さっき警察行くの?
C3673  03:17:53.52–03:17:55.68  さっき警察行くのって言ったらえっやめたの?
H3776  03:17:54.70–03:17:55.98  って言ったら、やめたの?
C3674  03:17:56.00–03:18:00.64  何かやめたなんとかかんとかって言ってたじゃあいったんちょっとセリ声かけてみるわ
H3777  03:17:56.06–03:17:58.38  なんかうん、やめたなとかかんとかって言ってたけど
H3778  03:17:58.78–03:18:00.86  じゃ一旦ちょっとシェリー声かけてみるわ
```

#### T03:18

```text
C3675  03:18:01.28–03:18:07.22  あざっす3人じゃないかなかな入れる計算だってねあっそうだかなえさんあっそうだわ。
H3779  03:18:02.78–03:18:03.26  人じゃない?
H3780  03:18:03.34–03:18:04.86  カナカナ入れる計算だったよね?
H3781  03:18:04.94–03:18:10.38  あ、そうだ、金井さんあ、そうだわさん来たら12か月違うでもエニーがいない
C3676  03:18:07.30–03:18:07.46  あ
C3677  03:18:09.14–03:18:09.30  っ
C3678  03:18:10.50–03:18:12.02  そう、エニちゃんがいなくなるから、あれだ。
H3782  03:18:11.10–03:18:13.10  ちゃんがいなくなるからあれだ読んであってる
C3679  03:18:12.34–03:18:12.90  読んであってる。
C3680  03:18:13.22–03:18:13.86  エニがいないのか。
C3681  03:18:15.22–03:18:15.94  お世話になっております。
H3783  03:18:15.26–03:18:15.90  お世話になっております
C3682  03:18:16.42–03:18:16.82  もしもし。
H3784  03:18:16.54–03:18:18.46  もしもし、セリ
C3683  03:18:17.22–03:18:18.66  もしもし、セリー。
H3785  03:18:19.26–03:18:19.66  はい。
C3684  03:18:19.38–03:18:19.70  はい。
C3685  03:18:19.86–03:18:23.86  あのさ、1時10分からパシフィックやるんだけど、
H3786  03:18:20.06–03:18:24.14  あのさ、1時10分からパシフィックやるんだけど、
C3686  03:18:23.94–03:18:25.70  傭兵来れたりしませんか?
H3787  03:18:24.14–03:18:26.30  傭兵来れたりしませんか?
C3687  03:18:26.82–03:18:27.62  1時10分?
H3788  03:18:26.94–03:18:27.90  1時10分?
C3688  03:18:27.78–03:18:28.58  1時10分。
H3789  03:18:27.98–03:18:28.78  1時10分
H3790  03:18:31.34–03:18:32.94  ストレスのやつでごまかしごまかしやって
C3689  03:18:34.02–03:18:35.94  ああ、いけますよ。
H3791  03:18:34.22–03:18:36.38  あー、行きますよ。
C3690  03:18:36.66–03:18:36.90  本当?
H3792  03:18:36.86–03:18:37.34  本当?
C3691  03:18:37.14–03:18:38.26  お願いしてもいい?
H3793  03:18:37.42–03:18:38.70  お願いしてもいい?
C3692  03:18:39.14–03:18:39.54  はい。
H3794  03:18:39.34–03:18:39.98  はい。
C3693  03:18:40.02–03:18:40.58  ありがとう。
H3795  03:18:40.14–03:18:40.70  ありがとう。
C3694  03:18:40.58–03:18:43.30  えっと、武器とかは全部こっち側が用意すればいいよね。
H3796  03:18:40.78–03:18:43.50  えっと、武器とかは全部こっち側が用意すればいいよね。
C3695  03:18:43.46–03:18:44.26  装備品とかを。
H3797  03:18:43.58–03:18:44.54  装備品とかを。
C3696  03:18:44.26–03:18:44.58  ああ。
H3798  03:18:44.62–03:18:47.42  ああそう。
C3697  03:18:45.06–03:18:45.30  そうだ。
C3698  03:18:46.57–03:18:46.66  はい。
C3699  03:18:46.90–03:18:47.46  お願いします。
C3700  03:18:47.46–03:18:48.10  OK、ありがとう。
H3799  03:18:47.50–03:18:48.62  okありがとう。
C3701  03:18:48.50–03:18:49.22  バイバイ。
H3800  03:18:48.70–03:18:49.26  バイバイ。
C3702  03:18:49.22–03:18:50.10  じゃあ、あとで。
H3801  03:18:49.34–03:18:50.54  じゃあ、後で。
H3802  03:18:51.18–03:18:51.42  はい。
C3703  03:18:51.22–03:18:51.46  はい。
C3704  03:18:53.06–03:18:53.38  えっと。
H3803  03:18:53.50–03:18:58.06  えっと、3来れるって1時10分
C3705  03:18:55.94–03:18:58.02  セリ来れるって1時10分。
C3706  03:18:58.75–03:18:59.69  あっ、なるほど。
H3804  03:18:58.86–03:19:03.50  あなるほどわかりましたそうかなえさんが同じ配置を一緒にやったことがあるから
```

#### T03:19

```text
C3707  03:19:00.10–03:19:03.30  そう、花江さんが同じ配置を一緒にやったことがあるから、
C3708  03:19:03.70–03:19:06.02  ペッパーさんに聞くといいよ。
H3805  03:19:04.62–03:19:07.66  ペッパーさんに聞くといいよで、ペッパーさんがオッケー、
C3709  03:19:06.02–03:19:10.02  で、ペッパーさんがOKくれて、今からパシー行こうってなってる。
H3806  03:19:07.66–03:19:08.22  今から
H3807  03:19:08.86–03:19:10.46  パシ行こうってなってる。
C3710  03:19:10.56–03:19:11.04  わかりました。
H3808  03:19:10.62–03:19:11.34  分かりました。
C3711  03:19:11.20–03:19:11.68  あと、
H3809  03:19:11.42–03:19:12.06  あと、
C3712  03:19:12.88–03:19:16.08  僕ら、あのダイヤモンドの事情を説明したら、
H3810  03:19:12.94–03:19:16.54  僕ら、あの、ダイヤモンドの事情を説明したら、
C3713  03:19:16.40–03:19:18.72  マジでダイヤモンドうちのギャングなさすぎらしくて。
H3811  03:19:16.54–03:19:19.26  マジでダイヤモンドうちのギャングなさすぎらしくて。
H3812  03:19:19.58–03:19:22.06  はいなんだそうなんだハングレ犯罪とかを
C3714  03:19:19.60–03:19:19.84  はい。
C3715  03:19:19.84–03:19:24.00  ハングレ犯罪とかをやるとめっちゃもらえるらしいんだけど、
H3813  03:19:22.72–03:19:24.24  やるとめっちゃもらえるらしいんだけど、
C3716  03:19:24.00–03:19:24.88  あと宝石店を。
H3814  03:19:24.24–03:19:28.72  あと宝石店をはいタンフレ犯罪をしっかりやんないと、
C3717  03:19:25.60–03:19:30.24  ハングレ犯罪をしっかりやんないと、このダイヤモンドないっていう
H3815  03:19:28.72–03:19:30.64  このダイヤモンドないっていう
C3718  03:19:31.28–03:19:32.40  ことになるらしいです。
H3816  03:19:31.44–03:19:32.48  ことになるらしいです。
C3719  03:19:32.40–03:19:32.72  やっぱ。
H3817  03:19:32.56–03:19:34.16  やっぱ全然やってないもんな
C3720  03:19:32.88–03:19:34.16  全然やってないもんな。
H3818  03:19:35.20–03:19:35.36  んで
C3721  03:19:36.16–03:19:38.32  40分集合だからみんなおのおの。
H3819  03:19:36.16–03:19:39.28  40分集合だから、みんな終わりましたokちょっと
H3820  03:19:41.20–03:19:47.44  準備買ってくるわ緑と黒が足んないからこれ傭兵をさああと3今一人もあれしてないよね、
C3722  03:19:41.22–03:19:41.78  準備。
C3723  03:19:43.14–03:19:47.22  これ傭兵をさ、あと三、今一人もあれしてないよね、
C3724  03:19:47.22–03:19:47.94  セリだけだよね。
H3821  03:19:47.44–03:19:49.04  セリだけだよね。
C3725  03:19:48.50–03:19:48.98  セリだけ。
C3726  03:19:48.98–03:19:50.90  セリ、いや、セリさん来れるのか、まだ。
H3822  03:19:49.12–03:19:49.60  いや、セリー
H3823  03:19:50.24–03:19:51.04  さん来れるのかまだまだ。
C3727  03:19:50.98–03:19:52.74  あ、セリ来れる、来れる、来れる、セリは来れる。
H3824  03:19:51.12–03:19:53.20  あセリフこれセリーは来れる。
C3728  03:19:53.54–03:19:54.66  ってことはあと三人だよね。
H3825  03:19:53.72–03:19:55.24  ってことは、あと3人だよね。
C3729  03:19:55.30–03:19:57.06  傭兵探し任せるわ。
H3826  03:19:55.32–03:19:57.48  うん傭兵探し任せるわ。
C3730  03:19:57.46–03:19:59.46  なんか誰がやったことある人わかんない。
H3827  03:19:57.56–03:19:59.72  なんか、誰がやったことある人かわかんない。
C3731  03:19:59.94–03:20:00.42  これ大型の。
H3828  03:19:59.96–03:20:03.32  これ大型傭兵傭兵探し自身にキネキいない?
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 03:20–03:30

[03:20](#t0320) · [03:21](#t0321) · [03:22](#t0322) · [03:23](#t0323) · [03:24](#t0324) · [03:25](#t0325) · [03:26](#t0326) · [03:27](#t0327) · [03:28](#t0328) · [03:29](#t0329)

#### T03:20

```text
C3732  03:20:00.42–03:20:03.14  傭兵、傭兵探し自信にきにきない。
C3733  03:20:03.30–03:20:03.94  大型の。
H3829  03:20:03.48–03:20:05.56  大型のビルはあるでしょ。
H3830  03:20:05.64–03:20:05.72  これ
C3734  03:20:05.78–03:20:07.38  あ、素材はないから大丈夫。
H3831  03:20:05.88–03:20:07.56  あの素材はないから大丈夫。
C3735  03:20:07.54–03:20:08.58  素材気にしないで。
H3832  03:20:07.72–03:20:08.76  素材気にしないで。
C3736  03:20:08.74–03:20:09.22  オッケー。
H3833  03:20:08.92–03:20:10.52  オッケー、あのあれだわ。
C3737  03:20:09.22–03:20:10.18  あれだわ。
C3738  03:20:10.50–03:20:11.62  ちょっとお願いしていい。
H3834  03:20:11.32–03:20:13.96  お願いしていいから傭兵あと3人分。
C3739  03:20:11.62–03:20:13.54  傭兵あと三人分。
C3740  03:20:14.22–03:20:16.62  残りの分を俺らで今後は。
H3835  03:20:14.44–03:20:17.72  残りの分を俺らで今回は地上ウルハさん
C3741  03:20:17.98–03:20:18.94  えっと、全部地上。
H3836  03:20:18.44–03:20:19.16  全部地上。
C3742  03:20:19.10–03:20:21.26  今さ、でもさ、素材が多すぎて。
H3837  03:20:19.32–03:20:21.16  今さでもさ、素材が多すぎて
C3743  03:20:21.98–03:20:22.38  自分で。
H3838  03:20:22.12–03:20:22.44  自分で
C3744  03:20:22.38–03:20:26.46  え、いなくなっちゃうから、あの、連絡取れなくなっちゃうから、
H3839  03:20:23.71–03:20:26.75  エンジンいなくなっちゃうから、あの、連絡取れなくなっちゃうから、
C3745  03:20:26.46–03:20:27.34  私が探す。
H3840  03:20:26.75–03:20:27.47  私が探すよ。
C3746  03:20:27.34–03:20:29.18  グリーンは買ってきてくれてる。
H3841  03:20:27.63–03:20:29.15  グリーンは買ってきてくれてる
C3747  03:20:29.82–03:20:30.38  コロンさんの
H3842  03:20:29.95–03:20:30.43  コロンさんの
C3748  03:20:31.58–03:20:32.30  連絡先。
H3843  03:20:31.79–03:20:36.11  連絡先持ってるわ、うちらフルなんでうちらフル持ってんのか知らないかも。
C3749  03:20:32.30–03:20:33.34  持ってるわ、うちらいふる。
C3750  03:20:33.66–03:20:34.70  なんでうちらいふる持ってんの。
C3751  03:20:35.02–03:20:36.06  知らないかも。
C3752  03:20:36.06–03:20:38.46  え、じゃ、送るんで、コロンさんとやりたい。
H3844  03:20:36.19–03:20:40.67  え、いや、送るんでコロンさんとやりルーアさん経験者がいいとかある
C3753  03:20:38.46–03:20:40.70  ルアさん、経験者がいいとかある。
C3754  03:20:41.26–03:20:41.66  何の。
H3845  03:20:41.47–03:20:42.19  何の?
H3846  03:20:42.83–03:20:43.87  え、洋平。
C3755  03:20:42.86–03:20:43.35  え、傭兵。
C3756  03:20:43.35–03:20:46.62  あ、傭兵は経験者だったら、ありがたいんじゃない。
H3847  03:20:43.95–03:20:46.83  あ、洋平は経験者だったらありがたいんじゃない?
H3848  03:20:47.23–03:20:50.19  うわ、誰が経験者かわかんねえそうなんだよね、
C3757  03:20:47.34–03:20:49.10  誰が経験者か分かんない。
C3758  03:20:49.18–03:20:50.06  そうなんだよね。
C3759  03:20:50.06–03:20:50.54  マジで。
H3849  03:20:50.19–03:20:51.63  マジでそれ電話しちゃったんで
C3760  03:20:52.78–03:20:57.02  経験者なくてもいいよって言ったら、片っ端からかけるでもいいんだけど。
H3850  03:20:52.85–03:20:54.61  あの、経験じゃなくてもいいよって言ったら、
H3851  03:20:54.61–03:20:57.09  別にもう片っ端からかけれんでもいいんだけど
C3761  03:20:58.46–03:21:00.62  できるだけ経験者は嬉しいよね。
H3852  03:20:58.77–03:20:59.97  できるだけ経験者
```

#### T03:21

```text
H3853  03:21:01.73–03:21:02.61  でも多分
C3762  03:21:01.90–03:21:02.78  たぶん。
H3854  03:21:04.05–03:21:04.77  わかんない。
C3763  03:21:04.78–03:21:07.10  空いてる場所が、この配置の。
H3855  03:21:04.93–03:21:07.33  空いてる場所がこの配置の
H3856  03:21:10.85–03:21:12.77  この空いてる場所がフレックスと
C3764  03:21:10.86–03:21:16.70  空いてる場所がフレックスと正面、あと、ゆみちゃんだから、
H3857  03:21:13.57–03:21:14.05  正面
H3858  03:21:15.01–03:21:15.25  あと
H3859  03:21:16.05–03:21:17.81  みちゃんだから、24かな。
C3765  03:21:16.78–03:21:17.50  24かな?
C3766  03:21:17.66–03:21:20.14  24屋上、23屋上。
H3860  03:21:17.89–03:21:22.37  24屋上、23屋、はしご下が開くから。
C3767  03:21:20.56–03:21:22.08  はしごしたが開くから
C3768  03:21:24.08–03:21:26.16  あっ違うこの配置あれかかなえさんが
H3861  03:21:24.29–03:21:26.53  あ、違う、この配置、あれか、金井さんが
C3769  03:21:26.96–03:21:29.93  書かれてないのか待って一回こっち来るよブリスターう
H3862  03:21:27.25–03:21:28.37  書かれてないのか。
H3863  03:21:28.45–03:21:29.89  待って、1回こっち来てた
C3770  03:21:30.31–03:21:32.48  んじゃあ僕言うからちょっと素材あるか見ていい?
H3864  03:21:30.61–03:21:32.53  ちょ僕言うから、ちょっと素材あるから見て
C3771  03:21:34.48–03:21:36.80  だからもう全部えっウルハサセリーいけます?
H3865  03:21:34.69–03:21:37.01  だからもう全部、え、ウルハさん、セリいけます?
C3772  03:21:36.80–03:21:41.60  あっうんセリーはいけるってOKですあっリストディスコードに書いとこう
H3866  03:21:37.09–03:21:38.53  あ、うん、セリーはいけるって。
H3867  03:21:38.69–03:21:39.49  オッケーです。
H3868  03:21:39.57–03:21:41.73  あ、ディスコディスコードに書いとこう
C3773  03:21:42.88–03:21:47.60  これさ傭兵決まったらディスコード書いとこううち書くわセリーはもう入りきれてるでしょ
H3869  03:21:42.93–03:21:45.41  これさ、傭兵決まったらディスコード書いとこう。
H3870  03:21:45.49–03:21:47.01  うち書くわ、セリは。
C3774  03:21:47.92–03:21:48.88  はい大型買った
H3871  03:21:47.97–03:21:48.29  はい。
H3872  03:21:49.97–03:21:53.17  あ、でも一応お客さんxさんからもらってきたから、
C3775  03:21:50.08–03:21:54.96  でも一応お客さんケイクスさんからもらってきたから次回の分もいけそうなんだよね
H3873  03:21:53.17–03:21:55.01  ま、次回の分もいけそうなんだよね。
C3776  03:21:56.24–03:21:57.84  本当に準備終わってるか?
H3874  03:21:56.34–03:21:58.50  本当に準備終わってるか?
```

#### T03:22

```text
C3777  03:22:00.96–03:22:01.44  準備は。
C3778  03:22:01.44–03:22:04.00  え、グレって22で持ってくる?
H3875  03:22:02.98–03:22:04.02  グレって22で持ってます
C3779  03:22:04.00–03:22:07.52  待って、これってさ、犯罪道具ってさ、耳たやさん持ってくるんだよ。
H3876  03:22:05.30–03:22:09.22  犯罪道具ってさ、耳屋さん持ってたんだよね今買ってきちゃった、
C3780  03:22:07.84–03:22:08.96  今買ってきちゃった。
C3781  03:22:08.96–03:22:09.52  ごめんなさい。
H3877  03:22:09.22–03:22:12.58  ごめんなさい。
C3782  03:22:12.40–03:22:15.76  ごめんなさい、私ちょっと一瞬、40分までには帰ってくるけど、
H3878  03:22:12.66–03:22:16.02  ごめんなさい、私ちょっと一瞬40分までには帰ってくるけど、
C3783  03:22:15.76–03:22:16.88  ちょっと一瞬離席します。
H3879  03:22:16.02–03:22:17.22  ちょっと一瞬に移籍します反
C3784  03:22:16.88–03:22:17.60  反応ないかも。
H3880  03:22:17.22–03:22:18.18  応ないかも。
C3785  03:22:19.52–03:22:21.60  今ってさ、犯罪道具も持ってる手元に。
H3881  03:22:19.70–03:22:21.78  今ってさ、犯罪道具も持ってる手元に。
C3786  03:22:21.92–03:22:24.72  持っといて、持ってるよ。
H3882  03:22:24.26–03:22:24.74  持ってるよ。
H3883  03:22:25.10–03:22:30.54  私は持ってるけど、あの、ギミック系は持ってないかもそう2個に分けても無理
C3787  03:22:25.67–03:22:28.24  てるけど、あのギミック系は持ってない。
C3788  03:22:28.64–03:22:30.32  そう、に、二個に分けても無理。
H3884  03:22:31.58–03:22:33.42  何もなるほどこうして
C3789  03:22:32.08–03:22:33.04  なるほど、こうして。
H3885  03:22:34.38–03:22:37.98  え、もうこれ始められる準備だよね、薬系と銃と
C3790  03:22:34.40–03:22:36.48  え、もう、これ始められる準備だよね。
C3791  03:22:36.48–03:22:37.92  薬系と銃と。
C3792  03:22:38.48–03:22:39.04  あの、
C3793  03:22:40.48–03:22:41.20  入んないね。
H3886  03:22:40.62–03:22:44.70  入んないねなんか上限2個になっちゃうカバンの中の上限が
C3794  03:22:41.20–03:22:44.56  なんか上限になっちゃう、カバンの中の上限が。
H3887  03:22:44.94–03:22:48.30  なんかでも昨日悲しさんが持ってたみたいな言ってたよね持てるみたいに言ってたよね
C3795  03:22:44.96–03:22:46.72  なんかでも、昨日金井さんが持ってたみたいな。
C3796  03:22:47.04–03:22:48.40  持てるみたいな言ってたよね。
C3797  03:22:48.64–03:22:49.12  四個。
H3888  03:22:48.86–03:22:52.22  4個うちのね持てなくねってなってたよな今日。
C3798  03:22:49.12–03:22:51.44  うちもね、み、持てなくねってなってたよな、
C3799  03:22:51.44–03:22:51.76  今日。
C3800  03:22:52.24–03:22:53.68  うん、二個しか持てないな。
H3889  03:22:52.30–03:22:52.62  うん、
H3890  03:22:52.62–03:22:54.86  2個しか持てないなあでも持てねえな。
C3801  03:22:53.84–03:22:54.64  あ、でも、持てねえな。
C3802  03:22:55.36–03:22:56.48  え、それどうやって持ったの。
H3891  03:22:55.68–03:22:57.04  体どうやってもしか入らない
C3803  03:22:57.94–03:22:59.06  えっとね、手持ちで持
H3892  03:22:58.24–03:22:59.28  ね、手持ちで持って
```

#### T03:23

```text
C3804  03:23:00.50–03:23:04.74  って、一つのスロットに2個入れる方法は2でやれるか。
H3893  03:23:01.44–03:23:04.72  1つのスロットに2個入れる方法は2でやれるから
H3894  03:23:05.60–03:23:06.00  持ってない
C3805  03:23:07.14–03:23:09.14  これ11だったら入る。
H3895  03:23:07.28–03:23:07.60  これ1
H3896  03:23:08.24–03:23:09.36  3個目が入らん。
C3806  03:23:09.62–03:23:11.30  いや、11でも入る。
H3897  03:23:09.68–03:23:12.72  いや、1日でも入る戻るわ入る、入る、多分入る。
C3807  03:23:11.38–03:23:12.42  入る入る、たぶん入る。
C3808  03:23:12.82–03:23:14.34  あ、11は入るな。
H3898  03:23:12.96–03:23:14.64  あ、11は入るな。
H3899  03:23:14.72–03:23:16.72  そう、体に2個しか入らん。
C3809  03:23:14.74–03:23:16.18  体に2個しか入らん。
C3810  03:23:17.06–03:23:19.14  確かに、どうやって22で入れたんだ、これ。
H3900  03:23:17.20–03:23:19.68  確かに、どうやって22で入れたんだこれ。
C3811  03:23:19.78–03:23:22.50  いや、それね、確かに分からん。
H3901  03:23:20.00–03:23:20.08  い
H3902  03:23:20.08–03:23:22.96  や、それね、確かにコツあんのかな。
C3812  03:23:24.50–03:23:26.02  コツとかなのか、これ。
H3903  03:23:24.76–03:23:26.28  コツコツとかなのかこれ。
C3813  03:23:26.10–03:23:28.42  入れる順番みたいな。
H3904  03:23:26.36–03:23:26.92  コツとか系
H3905  03:23:27.72–03:23:28.84  番みたいな?
C3814  03:23:29.04–03:23:30.56  左から2にしてみる。
H3906  03:23:29.32–03:23:31.08  左から2にしてみる。
C3815  03:23:32.24–03:23:34.56  これ皆さん、あのポータブルEMPをごめんなさい、
H3907  03:23:32.36–03:23:34.92  これ、皆さん、あの、ポータブルmpをごめんなさい、
C3816  03:23:34.56–03:23:37.92  この右上のテーブルで作ったんで、はい。
H3908  03:23:34.92–03:23:37.56  この右上のテーブルで作ったんで、
C3817  03:23:38.64–03:23:42.40  あの、ちょっと分けてみんなで移動させてくれません、
H3909  03:23:38.84–03:23:41.16  あの、ちょっと分けてみんなで
H3910  03:23:41.80–03:23:42.60  移動させてくれません?
C3818  03:23:42.40–03:23:43.04  スタッシュに。
H3911  03:23:42.68–03:23:43.24  スタッシュに。
C3819  03:23:43.12–03:23:43.68  あ、うちに。
C3820  03:23:44.32–03:23:45.28  あ、スタッシュ、あれか。
C3821  03:23:46.16–03:23:46.48  そう。
H3912  03:23:46.36–03:23:46.68  そう
C3822  03:23:47.28–03:23:48.48  今、スタッシュに転送した?
H3913  03:23:47.32–03:23:48.68  今スタッシュに転送した?
C3823  03:23:49.84–03:23:52.40  2個しか、うん、今もう出来上がってるんで、
H3914  03:23:52.31–03:23:56.15  てるんで、そのこのスタッシの中に入ってるんでこれ転送とかできないのか?
C3824  03:23:52.64–03:23:54.40  このスタッシュの中に入ってるんで。
C3825  03:23:54.40–03:23:55.68  これ転送とかできないのか?
C3826  03:23:56.08–03:23:57.28  転送とかじゃないんだよね。
H3915  03:23:56.39–03:23:57.51  転送とかじゃないんだよね。
C3827  03:23:57.44–03:23:59.04  あ、これ転送とかじゃないんだ。
H3916  03:23:57.59–03:23:59.51  あ、これ転送とかじゃないんだ。
H3917  03:23:59.83–03:24:01.35  転送とかじゃないんだよ。
```

#### T03:24

```text
C3828  03:24:01.98–03:24:03.34  グレは転送できるのに?
H3918  03:24:02.15–03:24:03.91  グレは転送できるのに?
C3829  03:24:06.06–03:24:08.46  グレ転送できるよ。
H3919  03:24:06.31–03:24:07.35  グレ転送でいいのこれ?
H3920  03:24:07.51–03:24:09.03  グレ転送できるよ。
C3830  03:24:09.27–03:24:09.66  ウソ。
H3921  03:24:09.35–03:24:09.51  嘘
C3831  03:24:09.90–03:24:12.46  え、ウルハさん、もう1個音下げてもいいかも。
H3922  03:24:10.23–03:24:12.55  グレはさ、もう1個音下げてもいいかも。
C3832  03:24:12.46–03:24:13.10  ラムだけ?
H3923  03:24:12.63–03:24:13.51  ラブだけ?
C3833  03:24:14.94–03:24:17.74  今もう、もう1つ下げた。
H3924  03:24:15.11–03:24:15.75  今もう
H3925  03:24:16.71–03:24:17.83  1つ下げた。
H3926  03:24:17.91–03:24:19.27  どうやって転送すんの?
C3834  03:24:18.06–03:24:19.74  どうやって転送するの?
H3927  03:24:19.27–03:24:22.39  これできるのかなえねえねえねえ、これ転送できないわ。
C3835  03:24:21.02–03:24:22.30  これ、転送できないわ。
C3836  03:24:22.70–03:24:23.58  この歌い。
H3928  03:24:23.07–03:24:29.79  このポータブルep2個と今グレ1個持ってる最悪だそうなんか違う種類22はで持てる、
C3837  03:24:23.58–03:24:26.30  ポータブルEMP2個と今、グレ1個持ってた。
C3838  03:24:27.90–03:24:29.58  違う種類22は持てる。
C3839  03:24:29.58–03:24:32.46  グレを4つ持ちたいっていう話だった、今の。
H3929  03:24:29.79–03:24:32.59  グレーを4つ持ちたいっていう話だった今の。
C3840  03:24:32.54–03:24:33.82  それは無理か?
H3930  03:24:32.91–03:24:33.95  それは無理か
H3931  03:24:34.59–03:24:38.35  でも金井さんが昨日できるって言ってて、どうやったんだろうみたいな。
C3841  03:24:34.60–03:24:36.60  でも、金井さんが昨日できるって言ってて、
C3842  03:24:36.60–03:24:37.88  どうやったんだろうみたいな。
C3843  03:24:38.20–03:24:39.32  嘘ついてんじゃない?
H3932  03:24:38.67–03:24:41.63  嘘ついてんじゃないそれが勘違いかこれ
C3844  03:24:39.32–03:24:41.00  勘違いか?
C3845  03:24:41.00–03:24:41.17  これ。
C3846  03:24:42.52–03:24:44.12  あ、これ普通にまとめてほしいの。
H3933  03:24:43.15–03:24:44.19  普通にまとめてほしいな。
C3847  03:24:44.12–03:24:45.32  私もできなかったんだよな。
H3934  03:24:44.27–03:24:45.47  私もできなかったんだよな。
C3848  03:24:45.32–03:24:46.04  わかんない、決ま
H3935  03:24:45.55–03:24:46.11  わかんない決まって
H3936  03:24:47.63–03:24:49.07  もうミミさんが今持ってるんですよね。
C3849  03:24:48.60–03:24:48.76  ってる。
C3850  03:24:49.00–03:24:51.80  これ上から2個ずつ運んでくるの超めんどくさいな。
H3937  03:24:49.15–03:24:52.43  これ上から2個ずつ運んでくの超面倒くさいな気持ちにあるってこと。
C3851  03:24:51.80–03:24:52.92  手持ちにあるってことですか?
C3852  03:24:52.92–03:24:53.72  手持ちにある。
C3853  03:24:54.12–03:24:54.68  ありがとう。
C3854  03:24:54.76–03:24:55.16  ま
C3855  03:24:57.40–03:24:58.60  とめてもいいってことですか?
H3938  03:24:58.10–03:25:01.14  もう1回、ちょっとポータブルepも全部映してもらっていいですか?
C3856  03:24:58.68–03:25:00.84  ちょっとポータブルEMPも全部映してもらっていい?
```

#### T03:25

```text
C3857  03:25:01.32–03:25:03.24  うん、今、今映してます。
H3939  03:25:01.54–03:25:03.38  うん、今映してます今してます。
C3858  03:25:03.88–03:25:05.96  気合で2個ずつ、2個ずつ映し。
H3940  03:25:03.94–03:25:06.42  気合いで、2個ずつ、2個ずつ映し。
C3859  03:25:06.76–03:25:07.72  これね、あれ。
H3941  03:25:06.82–03:25:07.62  これね、
C3860  03:25:09.48–03:25:11.88  ちょっとぐだっちゃうかもしれないから、素材関係、
H3942  03:25:09.62–03:25:12.02  ちょっとグダっちゃうかもしんないから、素材関係、
C3861  03:25:11.88–03:25:13.08  あのギミックやる
H3943  03:25:12.02–03:25:16.10  あのギミックやる人が、あの、素材管理する、
C3862  03:25:14.12–03:25:19.16  人があの素材管理するあの本当ですか使う素材は本当ですね
H3944  03:25:16.10–03:25:18.50  あの、犯罪に使う素材は
C3863  03:25:19.88–03:25:24.68  あの素材っていうかあの道具を作ったりとかするああ確かに
H3945  03:25:19.94–03:25:23.46  あの素材っていうか、あの、道具を作ったりとかはする。
H3946  03:25:23.62–03:25:23.94  ああ。
H3947  03:25:24.58–03:25:24.74  確かに
C3864  03:25:25.40–03:25:29.72  それに必要なコントロールで入れれないんだこれは集めれそうだなとかは
H3948  03:25:25.70–03:25:27.86  それに必要なコントロールで入れれないんだ。
H3949  03:25:27.94–03:25:30.02  これは集めれそうだなとかは
C3865  03:25:30.36–03:25:34.84  やっちゃったまあ多分必要なのが一番必要なのがダイヤモンドだから
H3950  03:25:31.70–03:25:35.14  まあ多分必要なのが一番必要なのがダイヤモンドだから。
C3866  03:25:37.16–03:25:42.92  ダイヤはダイヤ、ビビさん、今日なんか急ぎかなと思って寝てないです。
H3951  03:25:37.38–03:25:38.18  ダイヤは
H3952  03:25:40.50–03:25:43.22  なんか急ぎかなと思って練ってないです。
C3867  03:25:43.08–03:25:44.20  万能もやばいけど、これ。
H3953  03:25:43.38–03:25:44.50  万能もやばいけどこれ。
C3868  03:25:44.60–03:25:45.00  あ、万
H3954  03:25:44.66–03:25:45.30  あ、万能
H3955  03:25:46.82–03:25:46.90  ね
C3869  03:25:47.32–03:25:48.04  能も。
H3956  03:25:47.62–03:25:48.66  ダイヤみたいなもんだから。
C3870  03:25:48.76–03:25:53.40  そう、万能はあのダイヤで作れるから、ダイヤ取りに行けたら問題ないと思う。
H3957  03:25:48.98–03:25:53.62  そう、万能はあのダイヤで作れるから、ダイヤ取りに行けたら問題ないと思う。
C3871  03:25:54.04–03:25:55.64  ダイヤ。
H3958  03:25:54.44–03:25:54.84  ダイヤは
C3872  03:25:55.64–03:25:56.04  ダイヤ。
H3959  03:25:56.60–03:25:59.40  まだ聞いて、これそもそもさ、そのダイヤがいるって言うけどさ、
C3873  03:25:56.84–03:25:59.16  これ、そもそもさ、そのダイヤがいるって言うけどさ、
C3874  03:25:59.16–03:26:01.40  ダイヤがマジでいいんだよね、その一個。
H3960  03:25:59.40–03:26:03.32  ダイヤがマジでいいんだよね、その1個、その万能を作るにしても、
```

#### T03:26

```text
C3875  03:26:01.64–03:26:04.04  その万能を作りにしても、ダイヤがめっちゃいるの。
H3961  03:26:03.32–03:26:05.32  ダイヤがめっちゃいるの、本当に
C3876  03:26:04.76–03:26:05.16  本当に。
C3877  03:26:06.52–03:26:08.60  じゃ、そのダイヤをどうすんのかって話になるから。
H3962  03:26:06.60–03:26:09.08  で、そのダイヤをどうすんのかって話になるから、
C3878  03:26:09.06–03:26:12.98  そこまで考えないと、多分次の大型行くのにまためっちゃ時間かかっちゃうから。
H3963  03:26:09.24–03:26:13.32  そこまで考えないと、多分次の大型行くのにまためっちゃ時間かかっちゃうから。
C3879  03:26:13.14–03:26:18.34  あの、大型をやるってなったらさ、一点縛りなわけじゃん。
H3964  03:26:13.40–03:26:14.04  あの、
H3965  03:26:14.84–03:26:18.44  大型をやるってなったらさ、一点縛りなわけじゃん。
C3880  03:26:18.34–03:26:21.30  だからもうパシやるって決めたらパシしかやんないけどさ、
H3966  03:26:18.52–03:26:21.48  だから、もうパシやるって決めたら、パシしかやんないけどさ、
C3881  03:26:21.54–03:26:25.30  それを2回、1日2回とかはできないと思うから、
H3967  03:26:21.80–03:26:25.64  それを2回、1日に2回とかはできないと思うから、
C3882  03:26:25.54–03:26:31.94  その1回、あの、一番最後の犯罪をパシ、まあなんなり大型、
H3968  03:26:25.64–03:26:25.72  その
H3969  03:26:26.46–03:26:31.26  1回、あの、一番最後の犯罪をパシ、まあ、
H3970  03:26:31.26–03:26:35.10  なんなり大型のこれにするって決めたやつして、
C3883  03:26:32.82–03:26:37.46  これにするって決めたやつして、その前のに中型やるとか。
H3971  03:26:35.10–03:26:38.38  その前のに中型やるとかだから
C3884  03:26:38.18–03:26:41.44  だから宝石店とか、オイルリグじゃないわ。
H3972  03:26:38.86–03:26:44.78  宝石店とかオイルリグあじゃないわ、クルーザーかだとダイヤがめっちゃ取れるから、
C3885  03:26:41.84–03:26:42.48  クルーザーか。
C3886  03:26:42.72–03:26:44.32  だとダイヤがめっちゃ取れるから、
H3973  03:26:45.34–03:26:48.06  その中型回すとかがいいかも。
C3887  03:26:45.44–03:26:47.44  中型回すとかがいいかも。
C3888  03:26:48.24–03:26:48.56  わかった。
H3974  03:26:48.38–03:26:49.10  分かったok
C3889  03:26:48.72–03:26:49.04  OK。
C3890  03:26:49.52–03:26:50.40  それでいいんじゃないかな。
H3975  03:26:49.74–03:26:50.46  でいいんじゃないかな
C3891  03:26:50.80–03:26:54.08  宝石店パシ、クルーザーパシみたいな、なんかそういうことだよね。
H3976  03:26:51.66–03:26:53.42  パッシー、クルーザーパシーみたいな、なんか、
H3977  03:26:53.42–03:26:54.06  そういうことだよね。
C3892  03:26:54.32–03:26:56.72  結局失敗してもダイヤは絶対取れるから。
H3978  03:26:54.58–03:26:56.90  結局失敗してもダイヤは絶対取れるから。
C3893  03:26:56.72–03:26:58.16  まあまあまあまあ、確かに確かに。
H3979  03:26:56.98–03:26:59.86  まあまあまあまあ確かに、確かにemp全部映った。
C3894  03:26:58.16–03:26:59.20  EMP全部映った。
```

#### T03:27

```text
C3895  03:27:00.47–03:27:01.04  OKです。
H3980  03:27:00.50–03:27:00.90  オッケー
C3896  03:27:01.44–03:27:03.52  屋上組の人はEMP持ってばいいよね。
H3981  03:27:01.70–03:27:04.10  屋上組の人はemp持てばいいよね。
C3897  03:27:04.16–03:27:04.64  そうだね。
H3982  03:27:04.26–03:27:04.74  そうだね
C3898  03:27:05.84–03:27:07.12  一応俺も持つか。
H3983  03:27:06.10–03:27:07.30  一応俺も持つか
C3899  03:27:10.16–03:27:12.64  うわーてか、いや、アサルトだよな、さすがに。
H3984  03:27:10.18–03:27:15.14  うわてか、いや、アサルとったよな、さすがに中にクリー全部入れといたんで
C3900  03:27:17.04–03:27:17.43  ありがとう。
H3985  03:27:17.22–03:27:17.38  ありがとう
C3901  03:27:18.16–03:27:18.80  危険な状態?
H3986  03:27:18.34–03:27:21.06  危険な状態気をつけますってなるとクルーザー
C3902  03:27:19.60–03:27:24.88  ってなると、クルーザーの準備は、そんなちゃちゃっといけるもんなんか。
H3987  03:27:22.02–03:27:23.14  クルーザーの準備は。
H3988  03:27:23.94–03:27:24.98  そんなちゃちゃっといけるもんな
C3903  03:27:26.32–03:27:26.88  え、どうなんだろう?
H3989  03:27:26.58–03:27:28.58  どうなんだろうああメモリ2.
C3904  03:27:27.04–03:27:28.16  あー、メモリー2.
H3990  03:27:28.66–03:27:30.02  0と中型ドリル
C3905  03:27:28.80–03:27:29.84  0と中型ドリル。
C3906  03:27:31.44–03:27:32.80  あともう一個持っとくか。
H3991  03:27:31.62–03:27:34.34  カードもう1個持っとくか表に
C3907  03:27:33.60–03:27:34.00  表に。
C3908  03:27:37.04–03:27:37.28  いや、
H3992  03:27:38.02–03:27:38.66  全部取った。
C3909  03:27:38.56–03:27:41.36  これ、パシに詰めてる車って買うんだよな、
H3993  03:27:38.74–03:27:42.34  これパスに詰めてる車って買うんだよな多分。
C3910  03:27:41.36–03:27:41.84  たぶん。
C3911  03:27:42.56–03:27:43.44  いや、これあれか。
H3994  03:27:42.66–03:27:43.70  いや、これあれか
C3912  03:27:44.68–03:27:46.68  あっ、同じ車種じゃないのか。
H3995  03:27:45.86–03:27:47.78  同じ車種じゃないのかっぽいんだけどさ
C3913  03:27:48.05–03:27:48.20  あ、
C3914  03:27:51.56–03:27:53.24  めっちゃある、413ある。
H3996  03:27:51.70–03:27:52.98  めっちゃある413ある。
C3915  03:27:53.24–03:27:55.72  え、あとはジャーニーと作って。
H3997  03:27:54.43–03:27:55.23  あとジャーニーとして
C3916  03:27:55.72–03:27:57.16  あ、そういうことか。
H3998  03:27:56.51–03:27:57.71  そういうことか。
C3917  03:27:57.48–03:28:01.08  賞味期限か、ダウジングかじゃないの。
H3999  03:27:57.79–03:28:00.11  賞味期限かダウジングが
```

#### T03:28

```text
H4000  03:28:00.83–03:28:01.55  じゃないの?
C3918  03:28:01.48–03:28:02.92  電子キットを練るんじゃないの。
H4001  03:28:01.63–03:28:03.15  電子キット練るんじゃないの?
C3919  03:28:03.80–03:28:04.44  練るのか。
C3920  03:28:05.16–03:28:08.52  電子キット前死ぬほど練ったけど、取れない。
H4002  03:28:06.27–03:28:08.19  電子キット前死ぬほど練ったけど、
H4003  03:28:08.91–03:28:11.07  一人でやった413個
C3921  03:28:09.72–03:28:11.64  413個ないよね。
C3922  03:28:12.28–03:28:15.88  真ん中のサッシと左のサッシに電気キット入ってるよ。
H4004  03:28:12.51–03:28:12.83  真ん中
H4005  03:28:13.55–03:28:16.03  のサッシと左のサッシに電気シキット入ってるよ
C3923  03:28:18.38–03:28:18.46  め
H4006  03:28:19.71–03:28:20.03  し
C3924  03:28:20.62–03:28:25.58  ちゃくちゃあるけど俺昔のハングレ犯罪で隠し持ってたダイヤ240ぐらいあるからそれも
H4007  03:28:20.75–03:28:21.55  めちゃくちゃあると思う。
H4008  03:28:24.38–03:28:26.22  240ぐらいあるから、それも加えて。
C3925  03:28:25.58–03:28:26.06  加えて。
C3926  03:28:26.14–03:28:27.26  お前お前天才やん
H4009  03:28:26.30–03:28:27.42  お前、お前天才や
C3927  03:28:28.94–03:28:30.14  でもねもっといる。
H4010  03:28:29.10–03:28:30.78  でもね、もっといる。
C3928  03:28:32.94–03:28:34.46  他のアジトとかも見てくるわ。
H4011  03:28:33.18–03:28:34.94  他のアジトとかも見てくるわ。
C3929  03:28:34.86–03:28:35.42  ありがとう。
H4012  03:28:35.02–03:28:35.90  ありがとう。
C3930  03:28:35.98–03:28:37.66  あと何個ぐらいいるかって分かる
H4013  03:28:36.22–03:28:38.06  あと何個ぐらいいるかってわかる?
C3931  03:28:38.30–03:28:45.42  1回の大型すんのに全部使うとして全部作るとしたら1500ぐらいだと思うOKやばいね
H4014  03:28:38.54–03:28:44.54  1回の大型すんのに、全部使うとして、全部作るとしたら1500ぐらいだと思う。
H4015  03:28:44.70–03:28:45.02  オッケー
H4016  03:28:45.10–03:28:46.06  やばいね。
C3932  03:28:46.54–03:28:47.90  1500やばいね
H4017  03:28:46.86–03:28:48.46  1500やばいね。
C3933  03:28:49.40–03:28:53.16  何個って言ってたはず13001500くらい
H4018  03:28:49.58–03:28:52.62  何個って言ってたはず13001500ぐらい。
H4019  03:28:52.78–03:28:53.66  えぐい。
C3934  03:28:55.64–03:28:57.56  リサうちパシマエにジャーニー出しに行くわ。
H4020  03:28:55.81–03:28:58.37  リサうちパシマイにジャーニー出しに行くわ。
```

#### T03:29

```text
C3935  03:29:16.52–03:29:18.76  いや、セリーの武器は後ででいいや。
H4021  03:29:16.61–03:29:18.93  いや、シェリーの武器は後ででいいや。
C3936  03:29:18.76–03:29:21.08  セリーと会うのが絶対後でになるから。
H4022  03:29:19.01–03:29:21.57  セリーと会うのが絶対後でになるから。
C3937  03:29:23.68–03:29:25.68  1回ぐらいアジト帰るだろうし。
H4023  03:29:23.81–03:29:26.05  1回ぐらいアジト帰るだろうし。
C3938  03:29:28.72–03:29:31.36  さすがにパシフィックってどこでしたっけ?
H4024  03:29:29.06–03:29:29.78  さすがに
H4025  03:29:30.42–03:29:31.54  パシックってどこでしたっけ?
C3939  03:29:31.36–03:29:31.92  あそこか。
H4026  03:29:31.62–03:29:32.66  あそこか。
C3940  03:29:38.96–03:29:39.84  やばいトイレ行きたい。
H4027  03:29:39.06–03:29:40.58  やばい、トイレ行きたい。
C3941  03:29:42.24–03:29:42.88  ここじゃねえ
H4028  03:29:42.34–03:29:43.06  ここじゃねー
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 03:30–03:40

[03:30](#t0330) · [03:31](#t0331) · [03:32](#t0332) · [03:33](#t0333) · [03:34](#t0334) · [03:35](#t0335) · [03:36](#t0336) · [03:37](#t0337) · [03:38](#t0338) · [03:39](#t0339)

#### T03:30

```text
C3942  03:30:10.91–03:30:12.05  Anything for you, dog?
C3943  03:30:14.74–03:30:17.07  No, no, no, you don't want to be caught dead wearing that.
C3944  03:30:44.07–03:30:44.88  そうだよね。
H4029  03:30:44.28–03:30:45.40  そうだよね。
C3945  03:30:46.64–03:30:47.44  いや、そうだよね。
H4030  03:30:46.68–03:30:47.72  いや、そうだよね。
C3946  03:30:47.60–03:30:50.08  確かに押収されてるわ。
H4031  03:30:47.80–03:30:48.36  確かに
H4032  03:30:49.00–03:30:50.68  押収されてるわ。
C3947  03:30:56.80–03:30:57.36  あぶね。
H4033  03:30:57.08–03:30:57.96  危ね。
```

#### T03:31

```text
C3948  03:31:04.18–03:31:07.38  まあ逆にいいか直してもらってジャーニーで来ればいいだけだから。
H4034  03:31:04.31–03:31:05.27  まぁ逆にいいか。
H4035  03:31:05.35–03:31:07.91  直してもらって、ジャニーで来ればいいだけだから。
C3949  03:31:31.54–03:31:34.90  うわてかあいや今回はヘリ取ってこなくていいのか
H4036  03:31:31.82–03:31:35.58  うわ、てか、あー、いや、今回はヘリ取ってこなくていいのか。
C3950  03:31:36.02–03:31:38.42  今日サバ終わる前にヘリ取ってこないとな
H4037  03:31:36.22–03:31:39.02  今日、サバ終わる前にヘリ取ってこないとな。
H4038  03:31:46.22–03:31:47.10  意外と。
H4039  03:31:47.42–03:31:50.46  もうちょっとえここで修理ってできんだ。
C3951  03:31:47.54–03:31:53.06  えっここで修理ってできんだ一応ね一応中だとうれしいね
H4040  03:31:50.78–03:31:53.74  一応ね、一応中だと嬉しいね。
C3952  03:31:54.02–03:31:58.34  これエンジンがもういやうちもねエンジン死んでたからここで
H4041  03:31:54.22–03:31:58.22  これ、エンジンがもういや、うちもね、エンジン死んでたから、
H4042  03:31:58.22–03:32:00.94  ここであれ巻いたよ、ガムテ巻いて中に連れてった。
C3953  03:31:58.50–03:32:00.82  あれ巻いたよガム手巻いて中に連れてった
```

#### T03:32

```text
C3954  03:32:04.16–03:32:05.28  ちょっと動くようにして。
H4043  03:32:04.45–03:32:05.89  ちょっと動くようにして。
C3955  03:32:06.56–03:32:06.88  ありがとうございます。
C3956  03:32:10.40–03:32:13.28  中だとね、勝手に素材を持っててくれるんだけどね。
H4044  03:32:10.53–03:32:13.81  中だとね、勝手に素材を持っててくれるんだけどね。
C3957  03:32:13.60–03:32:14.80  ああ、そうそうそう。
H4045  03:32:13.89–03:32:15.09  ああ、そうか。
C3958  03:32:14.80–03:32:15.84  だからやりやすいっていう。
C3959  03:32:16.48–03:32:17.28  助かるんですけど。
C3960  03:32:18.81–03:32:21.75  うちもこの後、ここにジャーニーを出そうとしています。
H4046  03:32:18.93–03:32:21.89  うちもこの後ここにジャーニーを出そうとしています。
H4047  03:32:21.97–03:32:24.21  あ、了解それ多分ぶっ壊れてます。
C3961  03:32:22.00–03:32:22.32  あ、了解。
C3962  03:32:22.32–03:32:23.68  それ多分ぶっ壊れてます。
C3963  03:32:24.24–03:32:25.20  はい、確かに。
H4048  03:32:24.37–03:32:27.17  はい確かにそうだよね、誘爆してたからね。
C3964  03:32:25.44–03:32:25.92  そうだよね。
C3965  03:32:25.92–03:32:26.96  誘爆してたからね。
C3966  03:32:27.20–03:32:27.92  ああ、そうなんだ。
H4049  03:32:27.33–03:32:28.45  ああ、そうなんだ。
C3967  03:32:31.20–03:32:32.24  ダクトテープって。
H4050  03:32:31.47–03:32:34.75  ダクトテープって、裏先輩、ダクトテープってどこで手に入りますか?
C3968  03:32:32.70–03:32:34.62  売らせばダクトテープってどこで手に入るんですか?
C3969  03:32:34.70–03:32:36.46  あのメカニックさんからね、買います。
H4051  03:32:34.83–03:32:37.07  あ、あのメカニックさんからね、買います。
C3970  03:32:37.42–03:32:38.06  ああ。
H4052  03:32:37.71–03:32:39.47  ああ、売りましょうか?
C3971  03:32:38.06–03:32:38.94  じゃあ売りましょうか?
H4053  03:32:39.63–03:32:41.55  え、ちょっと一応持ってっていいですか?
C3972  03:32:39.66–03:32:41.18  え、ちょっと一応持ってっていいですか?
C3973  03:32:41.66–03:32:42.54  何個欲しいですか?
H4054  03:32:41.87–03:32:42.83  何個欲しいですか?
C3974  03:32:43.10–03:32:43.74  何個あればいいですか?
H4055  03:32:43.15–03:32:44.59  何個あればいいですかこれ。
C3975  03:32:43.74–03:32:43.98  これ。
C3976  03:32:45.90–03:32:46.70  何個あればいけんだ?
H4056  03:32:46.03–03:32:47.07  何個あればいけんだ?
C3977  03:32:47.02–03:32:48.22  うちはね、10個買ってる。
H4057  03:32:47.15–03:32:48.75  うちはね、10個買ってる。
C3978  03:32:48.94–03:32:49.50  1個5万。
H4058  03:32:49.07–03:32:49.79  1個5万
C3979  03:32:50.38–03:32:50.86  じゃあ10。
H4059  03:32:50.59–03:32:51.31  じゃ10個
C3980  03:32:53.50–03:32:54.14  迷うね。
H4060  03:32:53.71–03:32:55.79  迷うね、だいぶ迷うね。
C3981  03:32:54.30–03:32:55.26  だいぶ迷うね。
C3982  03:32:55.74–03:32:55.98  10?
H4061  03:32:55.95–03:32:56.91  10個。
C3983  03:32:56.06–03:32:56.46  10個。
C3984  03:32:56.86–03:32:57.18  わかった。
H4062  03:32:56.99–03:32:57.63  分かった。
C3985  03:32:57.58–03:32:57.90  10個。
H4063  03:32:57.71–03:32:58.43  10個。
H4064  03:32:58.51–03:32:58.99  大丈夫か
C3986  03:32:58.54–03:32:58.78  はい、10個。
```

#### T03:33

```text
C3987  03:33:00.14–03:33:01.18  えっと。
H4065  03:33:00.69–03:33:01.73  えっと、
C3988  03:33:04.62–03:33:05.26  ちょっと待ってね、これ。
H4066  03:33:05.41–03:33:05.73  これ
C3989  03:33:08.84–03:33:11.56  花房さんに1回請求を送って
H4067  03:33:09.09–03:33:11.89  花房さんに1回正規を送って。
C3990  03:33:17.16–03:33:18.84  ラクトテープを10個分
H4068  03:33:17.41–03:33:19.41  ラットテープを10個分。
C3991  03:33:20.20–03:33:20.68  よし
H4069  03:33:20.37–03:33:21.09  よし。
C3992  03:33:22.44–03:33:23.16  はいはいはい
H4070  03:33:22.53–03:33:23.41  はいはいはい。
C3993  03:33:24.20–03:33:26.44  ラクトテープが10個
H4071  03:33:24.37–03:33:25.57  ラフトテープが
H4072  03:33:26.21–03:33:27.01  10個。
C3994  03:33:28.20–03:33:33.72  はいこれでありがとうございますちょっと待ってへえ
H4073  03:33:29.49–03:33:29.97  これで
H4074  03:33:30.61–03:33:31.49  ありがとうございます
H4075  03:33:32.13–03:33:32.45  ちょっと
H4076  03:33:33.33–03:33:33.49  え
C3995  03:33:35.08–03:33:35.24  だ
C3996  03:33:36.36–03:33:36.68  きた!
H4077  03:33:36.61–03:33:36.69  汚
C3997  03:33:37.54–03:33:38.18  汚くない?
H4078  03:33:37.97–03:33:38.61  くないこれ
C3998  03:33:38.18–03:33:40.58  これこれホントにこれすいません、
H4079  03:33:39.25–03:33:40.13  本当にこれ。
H4080  03:33:40.21–03:33:42.77  すいません、ちょっとずらしてもらうこと可能です、
C3999  03:33:40.66–03:33:44.58  ちょっとずらしてもらうこと可能ですかこれあっありがとうすいません、
H4081  03:33:42.77–03:33:43.09  これ。
H4082  03:33:43.17–03:33:44.29  あ、ありがとう。
H4083  03:33:44.37–03:33:45.49  すいません、ありがとうございました。
C4000  03:33:44.58–03:33:48.02  ありがとうございましたはいまたはいまたよいしょ
H4084  03:33:45.81–03:33:47.01  また、はい、また
C4001  03:33:50.98–03:33:51.62  ああまた
H4085  03:33:51.17–03:33:52.29  ああまた。
C4002  03:33:53.46–03:33:58.34  これあっここでやってもらえますかはいありがとうございます
H4086  03:33:53.57–03:33:56.05  これは、あ、ここでやってもらえますか?
H4087  03:33:57.20–03:33:58.72  わあ、ありがとうございます。
```

#### T03:34

```text
H4088  03:34:00.00–03:34:02.16  ま、ここ混み合ってたりするとね、
C4003  03:34:00.02–03:34:01.38  ここ混み合ってたりするとね
C4004  03:34:02.50–03:34:02.90  確かに
H4089  03:34:03.04–03:34:06.08  持っててほしいなって感じがするけど、ありがたい。
C4005  03:34:04.90–03:34:05.54  ありがたい
C4006  03:34:07.54–03:34:09.38  ウルハさん傭兵とか探してないですか?
H4090  03:34:07.68–03:34:09.84  ロルハさん、傭兵とか探してないですか?
C4007  03:34:10.00–03:34:12.16  傭兵ああ今どうなんだろう
H4091  03:34:10.16–03:34:10.88  傭兵。
H4092  03:34:10.96–03:34:12.64  あ、今どうなんだろう。
C4008  03:34:13.84–03:34:18.08  やりたいんですか傭兵そうやりたいみんなにこうやってかけてるのに誰一人、
H4093  03:34:13.92–03:34:15.12  やりたいんですか、洋平。
H4094  03:34:15.20–03:34:16.00  そう、やりたい。
H4095  03:34:16.32–03:34:18.32  これ、みんなに声かけてきてるのに、誰一人、
C4009  03:34:18.32–03:34:20.00  あの折り返してくれなくてはい
H4096  03:34:18.32–03:34:19.76  あの、折り返してくれなくて。
H4097  03:34:19.84–03:34:20.48  はい。
C4010  03:34:22.00–03:34:27.52  ずっと街の状態なんでもしよければねさせてもらえたらうれしいな腕前自信できですか
H4098  03:34:22.08–03:34:25.04  ずっと待ちの状態なんで、もしよければね、
H4099  03:34:25.04–03:34:26.16  誘ってもらえたら嬉しいな。
H4100  03:34:26.24–03:34:27.52  腕前自身だけですか?
C4011  03:34:27.84–03:34:30.00  いや全然ないですすいませんあっないです
H4101  03:34:28.16–03:34:28.88  え、全然ないです。
H4102  03:34:28.96–03:34:29.44  すいません。
H4103  03:34:29.52–03:34:30.08  あ、ない
C4012  03:34:31.04–03:34:34.24  すいませんそれだけはあっそれだけはちょっと
H4104  03:34:31.36–03:34:32.96  すいません、それだけは。
H4105  03:34:33.12–03:34:37.12  あ、それだけはちょっとえ、でも本当にめっちゃパシフィックの傭兵、
C4013  03:34:34.40–03:34:39.12  えっでもほんとにめっちゃパシフィックの傭兵多分まだ空いてますけど空いてる?
H4106  03:34:37.12–03:34:39.60  多分まだ開いてますけど、開いてる?
H4107  03:34:40.32–03:34:41.20  え、じゃあ行こうかな
C4014  03:34:40.34–03:34:41.06  え、じゃあ行こうかな。
C4015  03:34:41.06–03:34:43.94  傭兵って決まった?
H4108  03:34:42.48–03:34:44.08  傭兵って決まった?
C4016  03:34:44.02–03:34:44.50  決まってない?
H4109  03:34:44.16–03:34:45.76  決まってない、まだ探してる?
C4017  03:34:44.50–03:34:45.22  まだ探してる?
C4018  03:34:46.58–03:34:49.06  えっと、今、エニーが連絡してくれてるんで、
H4110  03:34:46.72–03:34:49.28  えっと、今、エニーが連絡してくれてるんで、
C4019  03:34:49.06–03:34:52.10  あ、してくれたところから3人は来ますね。
H4111  03:34:49.28–03:34:52.72  あ、してくれたところから3人は来ますね。
C4020  03:34:53.38–03:34:55.94  誰が来るかはまだちょっと共有されてないんで。
H4112  03:34:53.52–03:34:56.00  誰が来るかはまだちょっと共有されてないんで。
C4021  03:34:56.18–03:34:56.82  あ、ありがとう。
H4113  03:34:56.37–03:34:57.01  あ、ありがとう。
C4022  03:34:56.82–03:34:58.18  じゃあ埋まったってことだよね。
H4114  03:34:57.09–03:34:58.53  じゃ埋まったってことだよね。
C4023  03:34:58.42–03:34:59.14  はい、埋まりました。
H4115  03:34:58.61–03:34:59.57  はい、埋まりました。
C4024  03:34:59.46–03:35:00.34  すいません、ロゼピンさん。
H4116  03:34:59.65–03:35:01.73  すいません、ロゼピーさん、埋まっちゃったっぽいです。
```

#### T03:35

```text
C4025  03:35:00.34–03:35:01.62  埋まっちゃったっぽいです。
C4026  03:35:01.62–03:35:02.66  いや、全然全然全然。
H4117  03:35:01.81–03:35:02.93  いや、全然全然全然
C4027  03:35:03.78–03:35:04.18  大丈夫です。
H4118  03:35:03.89–03:35:07.57  大丈夫です、またなんかまた、あ、はい、また足りない時あれば、
C4028  03:35:04.18–03:35:04.66  またなんか。
C4029  03:35:05.38–03:35:06.26  また、はい。
C4030  03:35:06.26–03:35:07.46  また足りない時あれば。
C4031  03:35:07.46–03:35:08.98  だから足りない時は多分いつだってあるんで、
H4119  03:35:07.57–03:35:09.17  だから足りない時は、多分いつだってあるんで、
C4032  03:35:09.06–03:35:09.70  大型とかも。
H4120  03:35:09.17–03:35:09.89  大型とかも。
C4033  03:35:09.86–03:35:10.18  あ、ほんと?
H4121  03:35:09.97–03:35:10.85  あ、本当?
C4034  03:35:11.78–03:35:12.34  助かります。
H4122  03:35:11.97–03:35:12.37  助かります
C4035  03:35:12.98–03:35:13.46  待ってます。
H4123  03:35:13.01–03:35:13.89  待ってます。
C4036  03:35:15.22–03:35:16.26  よし、終わりました。
H4124  03:35:15.33–03:35:16.69  よし、終わりました。
C4037  03:35:17.86–03:35:18.98  ありがとうございます。
H4125  03:35:18.13–03:35:19.01  ありがとうございます
C4038  03:35:19.70–03:35:20.18  また。
H4126  03:35:19.97–03:35:20.77  また。
C4039  03:35:21.46–03:35:22.82  また呼びます。
H4127  03:35:21.73–03:35:23.09  また呼びます。
C4040  03:35:23.06–03:35:24.10  はい、待ってます。
H4128  03:35:23.25–03:35:24.29  はい、待ってます。
C4041  03:35:24.34–03:35:25.14  ありがとうございました。
H4129  03:35:24.61–03:35:25.49  ありがとうございました。
C4042  03:35:25.62–03:35:26.74  あとは気をつけてください。
H4130  03:35:25.65–03:35:27.17  あとは気をつけてください。
C4043  03:35:27.30–03:35:27.54  はい。
H4131  03:35:27.33–03:35:27.57  はい。
H4132  03:35:51.64–03:35:55.48  ま、メイズはマジで傭兵いなかったねってか。
C4044  03:35:51.70–03:35:54.34  メイズはマジで傭兵いなかったね。
C4045  03:35:54.50–03:35:54.82  てか
C4046  03:35:59.78–03:36:00.34  うちらな
```

#### T03:36

```text
C4047  03:36:02.50–03:36:04.10  経験値的な意味で
C4048  03:36:05.70–03:36:12.26  大体の大型犯罪の配置だのを知ってますよがかなえさんしかいないのがなかなえさんへの
H4133  03:36:05.86–03:36:12.42  大体の大型犯罪の配置だの知ってますよが金井さんしかいないのがな金井さんへの
C4049  03:36:12.82–03:36:14.18  負担もでかいのと
H4134  03:36:13.06–03:36:14.66  負担もでかいのと、
C4050  03:36:15.54–03:36:19.38  別に他の人たちがカバーできることが他人に聞くしかないぐらいなのが。
H4135  03:36:15.62–03:36:20.02  別に他の人たちがカバーできることが他人に聞くしかないぐらいなのが。
C4051  03:36:31.94–03:36:35.14  お手屋さん、俺、あの正面入り口いるっすわ。
H4136  03:36:32.12–03:36:35.72  お手屋さん、俺、あの、正面入り口いるっすわ。
C4052  03:36:36.18–03:36:36.74  了解。
H4137  03:36:36.36–03:36:38.60  了解、今朝から向かいます。
C4053  03:36:36.82–03:36:38.10  今、明日から向かいます。
C4054  03:36:38.42–03:36:38.90  はい、了解。
H4138  03:36:38.76–03:36:39.24  了解。
C4055  03:36:39.78–03:36:41.70  ペッパーさん、現地役でございます。
H4139  03:36:40.04–03:36:42.04  ペッパーさん、現着でございます。
C4056  03:36:42.42–03:36:43.22  ペッパーさん。
H4140  03:36:42.68–03:36:43.08  ペッパーさん
C4057  03:36:44.02–03:36:44.90  ペッパーさん、来たよ。
H4141  03:36:44.20–03:36:45.32  ペッパーさん来たよ
C4058  03:36:45.94–03:36:50.02  あの、今から、あのスプレッドシートのやれる送るので。
H4142  03:36:47.24–03:36:50.76  今から、あの、スペットシートのurl送るので、
C4059  03:36:50.74–03:36:51.14  はい。
C4060  03:36:51.54–03:36:54.34  あのそこのそのままお願いできますか?
H4143  03:36:51.56–03:36:52.28  あの、そこの
H4144  03:36:52.92–03:36:54.52  そのままお願いできますか?
C4061  03:36:54.66–03:36:55.14  いいっすよ。
H4145  03:36:54.84–03:36:56.28  いいですよ、送りますね。
C4062  03:36:55.38–03:36:56.26  送りますね。
C4063  03:36:56.50–03:36:57.06  いえいえいえ。
H4146  03:36:56.60–03:36:58.68  いえいえありがとうございます。
C4064  03:36:57.06–03:36:57.54  ありがとうございます。
C4065  03:36:58.50–03:37:01.62  今車修理してるので終わり次第行きます。
H4147  03:36:58.76–03:37:01.56  今、車修理してるので、終わり次第行きます。
```

#### T03:37

```text
C4066  03:37:01.70–03:37:02.34  詰め物を。
H4148  03:37:01.98–03:37:05.18  詰め物だってまだ時間あるっすよね、多分。
C4067  03:37:02.50–03:37:04.58  だってまだ時間あるっすよね、多分。
C4068  03:37:05.62–03:37:08.02  1時10分っすね、開始が。
H4149  03:37:05.90–03:37:06.54  1時10分
H4150  03:37:07.50–03:37:09.58  1時10分か、あ、じゃあ時間ないな。
C4069  03:37:08.02–03:37:09.06  ああ、じゃあ時間ないな。
C4070  03:37:09.62–03:37:10.26  OKっす、OKっす。
H4151  03:37:09.66–03:37:10.38  オッケー、オッケー。
C4071  03:37:10.26–03:37:12.34  じゃあ正面の。
H4152  03:37:10.54–03:37:13.10  じゃあ正面の送りました
C4072  03:37:12.58–03:37:12.98  送りました。
C4073  03:37:13.70–03:37:14.18  OKっす。
H4153  03:37:13.90–03:37:16.46  オッケー正面多分詰めると思うんで、なんか
C4074  03:37:14.34–03:37:19.38  正面多分詰めると思うんで、なんか、それだけ誰かお願いしてもいいですか?
H4154  03:37:17.10–03:37:19.42  それだけ誰かお願いしてもいいですか?
C4075  03:37:19.38–03:37:21.14  正面担当、あれするか?
H4155  03:37:19.66–03:37:21.18  正面担当、あれするか?
C4076  03:37:21.14–03:37:21.62  正面担当。
H4156  03:37:21.26–03:37:26.70  正面担当一旦イグナスをオッケー、オッケー、
C4077  03:37:21.86–03:37:24.02  一旦イグナスを大丈夫です。
C4078  03:37:26.58–03:37:27.62  イグナスは2台?
H4157  03:37:26.70–03:37:27.98  イグナス2台?
C4079  03:37:28.66–03:37:30.74  2段作るんだ階段を
H4158  03:37:28.94–03:37:31.02  2段作るんだ、階段を。
C4080  03:37:33.22–03:37:35.30  よける神経がやったやつ
C4081  03:37:36.82–03:37:36.98  だ
C4082  03:37:40.98–03:37:42.74  これこれ乗っとかないといけないんだよね確か
H4159  03:37:41.21–03:37:43.05  これ乗っとかないといけないんだよね、確か。
C4083  03:37:45.22–03:37:50.90  ごめんなさい何か車が引火しちゃったんでちょっと遅れますあっここに
H4160  03:37:45.85–03:37:48.41  ごめんなさい、なんか車が引火しちゃったんで、
H4161  03:37:48.41–03:37:49.45  ちょっと遅れます。
H4162  03:37:50.09–03:37:51.53  あ、ここにやろうか
C4084  03:37:53.06–03:37:54.90  あれ誰がパラゴン詰めるの?
H4163  03:37:53.13–03:37:55.45  これ、誰のパラパラゴン詰めるの?
C4085  03:37:56.38–03:38:01.42  これ誰のパラゴン詰めるかでこのここやる人決めよう担当あってか私
H4164  03:37:56.41–03:37:59.45  これ、誰のパラゴン詰めるかで、このここやる人決めよう、
H4165  03:37:59.45–03:37:59.93  担当。
```

#### T03:38

```text
H4166  03:38:00.88–03:38:03.60  てか、私、あ、私、あれなんで、あの、使わないんで、
C4086  03:38:01.74–03:38:04.62  私あれなんであの使わないんでパラゴン持ってきますわ
H4167  03:38:03.68–03:38:04.64  パラゴン戻りますわ。
H4168  03:38:04.72–03:38:08.72  あ、じゃあ、正面の詰め物の車はミミちゃんにやってもらおうか。
C4087  03:38:04.78–03:38:08.14  じゃあ正面の詰め物の車はミミちゃんにやってもらおうか
C4088  03:38:12.14–03:38:12.30  はい
H4169  03:38:12.24–03:38:14.56  はい、了解
C4089  03:38:13.82–03:38:14.38  はい了解
C4090  03:38:17.82–03:38:20.86  もうこれごたつきにくいように詰め物も当番制でいい?
H4170  03:38:17.92–03:38:21.36  もうこれ、ごたつきにくいように、詰め物も当番制でいい?
C4091  03:38:22.30–03:38:27.58  うんいいと思うじゃあちょっと正面ミミちゃんのパラゴン詰めてもらうから正面ミミちゃん
H4171  03:38:24.00–03:38:27.12  じゃあ、ちょっと正面みみちゃんのパラゴン詰めてもらうから、
H4172  03:38:27.12–03:38:28.56  正面みちゃんにするね。
C4092  03:38:27.58–03:38:28.06  にするね
C4093  03:38:31.04–03:38:33.60  ガレージ詰めるやつは私とのせちゃんで集める
H4173  03:38:31.35–03:38:34.07  ガレージ詰めるやつは私とのせちゃんで集める?
C4094  03:38:36.56–03:38:39.60  これもうそれでもいいかもう一台イグナスの人来て
H4174  03:38:36.79–03:38:39.91  これ、ガレージ側にもう1台イグナスの人来て。
C4095  03:38:40.48–03:38:43.36  奥出した方がいいかイグナスも来てほしいオッケー
H4175  03:38:40.55–03:38:41.35  僕出した方がいいか。
H4176  03:38:41.43–03:38:42.87  イグナスもokしてほしい。
H4177  03:38:43.03–03:38:43.75  オッケー。
H4178  03:38:44.39–03:38:45.99  お1台出しとくか。
C4096  03:38:44.48–03:38:45.12  もう一台出し
C4097  03:38:47.28–03:38:47.52  とく
C4098  03:38:49.20–03:38:49.36  か
C4099  03:38:52.56–03:38:56.24  すいませんここうんそのままお願い横に、横に止めればいいかこの
H4179  03:38:52.71–03:38:53.51  すいません、ここ
H4180  03:38:54.47–03:38:56.39  そのまま横に横に止めればいいかこの
H4181  03:38:57.67–03:38:58.47  いや、えっとね。
C4100  03:38:57.68–03:38:58.56  いや、えっとね
C4101  03:38:59.88–03:39:01.32  一段上です。
```

#### T03:39

```text
C4102  03:39:02.04–03:39:02.76  あっ、ここに行けた。
C4103  03:39:05.00–03:39:06.28  で、そういえば、あれ?
H4182  03:39:06.21–03:39:06.53  あれ
C4104  03:39:07.16–03:39:11.48  パシの開幕って、確かガレージ回収あるんですけど、
H4183  03:39:07.33–03:39:08.61  パシの開幕って
H4184  03:39:09.25–03:39:11.17  確かガレージ回収あるんですけど
C4105  03:39:12.60–03:39:13.96  位置ってどの辺でしたっけ?
H4185  03:39:12.77–03:39:15.41  1ってどの辺でしたっけ、回収場所。
C4106  03:39:14.60–03:39:15.24  回収場所。
C4107  03:39:16.84–03:39:20.52  全然回収、パシの回収したことないか分かんねえな。
H4186  03:39:17.17–03:39:21.17  全然回収パスの回収したことないかわかんねえな。
C4108  03:39:22.28–03:39:23.72  ガレージ回収あったっけ?
H4187  03:39:22.61–03:39:24.93  ガレージ回収あったっけ、ちょっと待って。
C4109  03:39:23.80–03:39:24.36  ちょっと待って。
C4110  03:39:25.16–03:39:29.08  ペッパーさん、このガレージからの通路に埋まってる車って、
H4188  03:39:25.25–03:39:29.33  ペッパーさん、このガレージからの通路に埋まってる車って、
C4111  03:39:29.08–03:39:31.16  これ買ってるやつですよね、たぶん。
H4189  03:39:29.33–03:39:30.21  これ買ってるやつですよね。
H4190  03:39:31.02–03:39:31.34  多分。
H4191  03:39:31.42–03:39:34.46  いや、もう今全部適当に集めましたよ、npc車両。
C4112  03:39:31.58–03:39:35.50  もう今全部適当に集めましたよNPC車両早っありがとうございます
H4192  03:39:34.54–03:39:35.50  早っありがとうございます
C4113  03:39:35.90–03:39:39.02  ありがとうございますあっもう適当でいいんだこれああもう適当っす
H4193  03:39:36.62–03:39:37.90  あ、もう適当でいいんだ、これ。
H4194  03:39:38.06–03:39:43.58  ああ、もう適当っす、えっと、パントパント入れた方がいいかな、
C4114  03:39:40.06–03:39:44.70  で最初えっとパントパント入れた方がいいかな一番最初ああ
H4195  03:39:43.58–03:39:44.46  一番最初。
H4196  03:39:44.54–03:39:44.70  ああ
C4115  03:39:46.62–03:39:53.10  ペパありがとね何だっけあのハムハムポルカみたいなやつじゃなくていいんだ
H4197  03:39:46.70–03:39:48.14  やっぱありがとうね。
H4198  03:39:48.30–03:39:48.70  なんだっけ
H4199  03:39:50.38–03:39:53.66  ハムハムボルカみたいなやつじゃなくていいんだ。
C4116  03:39:58.46–03:40:03.02  あれ何か回収パントって何あっあれかこのドアの前のちっこいやつか
H4200  03:39:58.46–03:40:00.38  あれ、なんか回復パントって何?
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 03:40–03:50

[03:40](#t0340) · [03:41](#t0341) · [03:42](#t0342) · [03:43](#t0343) · [03:44](#t0344) · [03:45](#t0345) · [03:46](#t0346) · [03:47](#t0347) · [03:48](#t0348) · [03:49](#t0349)

#### T03:40

```text
H4201  03:40:00.46–03:40:02.30  あ、あれか、このドアの前の。
H4202  03:40:02.59–03:40:03.71  濃いやつか。
C4117  03:40:03.78–03:40:09.86  そうちっこいのをこれ待ってこの石に詰めなきゃいけないほんまにこのちっこい車は何?
H4203  03:40:04.03–03:40:05.79  そう、ちっこいのを。
H4204  03:40:06.11–03:40:08.51  これ待って、この車いっぱい集めてくればいい。
H4205  03:40:08.67–03:40:10.35  ほんまにこのちっこい車は何?
C4118  03:40:10.34–03:40:12.02  これうちが持ってるやつで合ってんのかこれ
H4206  03:40:10.43–03:40:12.67  これ、うちが持ってるやつあってんの、これ。
C4119  03:40:14.66–03:40:15.62  ここもバッグか
H4207  03:40:14.91–03:40:16.19  ここもバッグか。
C4120  03:40:21.86–03:40:22.10  えっ
H4208  03:40:21.95–03:40:29.39  え、これ無線にいないから、
C4121  03:40:28.10–03:40:29.62  これ無線にいないからあれだな
H4209  03:40:29.39–03:40:30.27  あれだな。
C4122  03:40:31.54–03:40:35.62  ペッパーさんこの前に詰めてる1個だけこのパンパント?
H4210  03:40:31.83–03:40:34.79  フッパーさん、この前に詰めてる1個だけ、
H4211  03:40:34.79–03:40:35.59  このパン、パント
C4123  03:40:36.36–03:40:38.28  はあれですよね。
H4212  03:40:36.39–03:40:36.71  は
H4213  03:40:37.83–03:40:40.63  あれですよね、持ってる、持ってるやつですよね。
C4124  03:40:39.00–03:40:40.20  持ってるやつですよね。
C4125  03:40:40.76–03:40:45.56  そう、あれ持ってるやつかえっとどこだろう。
H4214  03:40:40.87–03:40:42.95  そう、あれ、え、持ってるやつか。
H4215  03:40:43.27–03:40:44.39  えっと、
H4216  03:40:45.19–03:40:45.75  どこだろう。
C4126  03:40:45.72–03:40:48.92  車の種類がガチわからんのですけど、
H4217  03:40:46.07–03:40:49.91  車の種類がガチわからんのですけど、あの、
C4127  03:40:49.32–03:40:54.44  あの今こいつにめっちゃ似てる形のやつ1台持ってきて見せていいですか?
H4218  03:40:49.91–03:40:54.87  今こいつにめっちゃ似てる形のやつ、1台持ってきて見せていいですか?
C4128  03:40:55.00–03:40:57.16  あ、どうぞお願いします。
H4219  03:40:55.03–03:40:56.15  あ、どうぞ。
H4220  03:40:56.63–03:40:56.95  お願い
H4221  03:40:56.95–03:40:57.59  します。
C4129  03:40:59.72–03:41:01.08  ガレージ遠い。
H4222  03:40:59.99–03:41:01.35  ガレージ遠い。
```

#### T03:41

```text
C4130  03:41:09.36–03:41:12.08  ペッパーさんが3人は欲しい今
H4223  03:41:09.50–03:41:12.06  よくあるペッパーさんが3人は欲しい。
H4224  03:41:12.14–03:41:12.70  今。
C4131  03:41:20.64–03:41:22.24  パンタはもっとちっちゃいやつ。
H4225  03:41:20.86–03:41:22.70  ファンタもっとちっちゃいやつ?
C4132  03:41:24.32–03:41:26.16  このゲーム車ありすぎだろ
H4226  03:41:24.62–03:41:26.70  このゲーム車ありすぎだろ。
H4227  03:41:27.50–03:41:29.26  え、でもこれも行けそうなんだけどな。
C4133  03:41:27.52–03:41:33.28  えっでもこれもいけそうなんだけどなあそこの隙間に入れさえすればめっちゃトラック
H4228  03:41:29.34–03:41:31.66  あそこの隙間に入れさえすれば。
H4229  03:41:32.96–03:41:33.60  ストラック
C4134  03:41:35.76–03:41:36.88  とか言ってる場合ではないよ。
H4230  03:41:35.84–03:41:37.60  とか言ってる場合ではないよ。
C4135  03:41:40.00–03:41:43.20  ケツがケツがでも斜めやなこいつ
H4231  03:41:40.32–03:41:43.68  ケツが、ケツがでも斜めやな、こいつ。
C4136  03:41:45.12–03:41:45.76  こいつは?
H4232  03:41:45.28–03:41:46.24  こいつは?
C4137  03:41:46.88–03:41:51.36  あっワンチャンいけるかもこいついけるかも1回貸してもらっていいですかはい
H4233  03:41:47.04–03:41:48.80  あ、ワンチャン行けるかも。
H4234  03:41:48.96–03:41:49.68  こいついけるかも。
H4235  03:41:49.92–03:41:51.12  1回貸してもらっていいですか?
H4236  03:41:51.20–03:41:51.36  はい。
H4237  03:41:51.44–03:41:51.60  待って。
H4238  03:41:51.68–03:41:52.64  行けそうこれ。
H4239  03:41:52.72–03:41:53.68  あ、これ。
H4240  03:41:55.60–03:41:57.60  あ、でもこいつそこは通れますよ。
C4138  03:41:55.68–03:42:02.72  でもこいつそこは通れますよ中までいった実績はあります1回リモセン前前出て1回最初
H4241  03:41:57.92–03:41:59.68  中まで行った実績はあります。
```

#### T03:42

```text
H4242  03:42:00.00–03:42:01.36  1回リモ線前出て
H4243  03:42:02.09–03:42:02.81  1回前で
C4139  03:42:04.16–03:42:07.28  前出て1回下ろしちゃって下ろしちゃって下ろしちゃってる
H4244  03:42:04.33–03:42:06.17  前出て、1回下ろしちゃ、下ろしちゃって、
H4245  03:42:06.17–03:42:06.57  下ろしちゃって
C4140  03:42:14.32–03:42:15.52  俺ブレーキ踏むっすわこれ
H4246  03:42:14.41–03:42:16.17  俺、ブレーキ踏むっすわ、これ。
C4141  03:42:16.86–03:42:17.90  大丈夫ですよ、多分これ。
H4247  03:42:17.45–03:42:17.93  多分、これ。
C4142  03:42:17.90–03:42:18.86  大丈夫ですよ、多分いける。
H4248  03:42:18.01–03:42:19.93  大丈夫、多分いけるオッケー。
C4143  03:42:28.14–03:42:30.06  ごめん、りさちゃん、りさちゃんのパラゴン、
H4249  03:42:28.33–03:42:31.13  ごめん、リサちゃん、リサちゃんのパラグをちょっと避けてもらっていいか?
C4144  03:42:30.06–03:42:31.02  ちょっとよけてもらっていいか。
C4145  03:42:31.90–03:42:33.18  あ、それ運転できるよ。
H4250  03:42:32.11–03:42:33.39  あ、それ運転できるよ。
C4146  03:42:33.18–03:42:35.26  なんかさ、鍵とそれ、後ろに。
H4251  03:42:33.47–03:42:35.71  誰かが髪とそれ後ろに行く。
C4147  03:42:35.66–03:42:37.58  ラムチ、ラムチ、ラムチやんないで、ラムチやんないで。
H4252  03:42:36.43–03:42:38.19  ラメてやんないで、ラメてやんないで。
C4148  03:42:39.26–03:42:42.22  ペツパーさん、あの、車種を言ってもらえば、
H4253  03:42:39.47–03:42:40.67  ペツパーさん、あの
H4254  03:42:41.31–03:42:43.63  車種を言ってもらえば買ってきます私。
C4149  03:42:42.22–03:42:43.26  買ってきます、私。
H4255  03:42:44.91–03:42:46.27  パントってやつです、パント。
C4150  03:42:44.94–03:42:46.14  パントってやつです、パント。
C4151  03:42:46.22–03:42:47.82  もうただのパントってやつですか。
H4256  03:42:46.35–03:42:48.19  もうただのパントってやつですか?
C4152  03:42:49.58–03:42:50.86  パントを買ってきます。
H4257  03:42:49.79–03:42:51.23  パントを買ってきます。
C4153  03:42:52.22–03:42:53.58  ただのパンと
H4258  03:42:52.35–03:42:53.31  ただのパント
C4154  03:42:55.18–03:42:58.62  誰かあっうちパラゴンあるわパントパントを買ってきますただの
H4259  03:42:55.31–03:42:56.99  誰か、あ、うちパラモンあるわ。
H4260  03:42:57.07–03:42:58.35  パンとパンとを買ってきます。
H4261  03:42:58.43–03:42:59.23  ただの。
```

#### T03:43

```text
C4155  03:43:04.38–03:43:06.62  伊達さんそれパント俺も買いに行こうか
H4262  03:43:04.74–03:43:07.22  せさん、それパンと俺も買いに行こうか?
C4156  03:43:09.18–03:43:11.82  いや1台で大丈夫だと思う今回使うの
H4263  03:43:09.30–03:43:12.02  いや、1台で大丈夫だと思う、今回使うの。
H4264  03:43:12.34–03:43:12.50  了解
C4157  03:43:14.22–03:43:16.94  あっいや分かんないペッパーさんに聞ける1台でいいかどうか
H4265  03:43:14.26–03:43:15.06  あ、いやわかんない。
H4266  03:43:15.14–03:43:15.86  ペパさんに聞ける。
H4267  03:43:15.94–03:43:17.46  1台でいいかどうか。
C4158  03:43:21.74–03:43:26.44  1台でいいらしいわOKよしパントを探せパントってどこにあるの?
H4268  03:43:21.78–03:43:23.14  パンツ1台でいいらしいわ。
H4269  03:43:23.22–03:43:23.94  オッケー。
H4270  03:43:24.10–03:43:25.62  よし、パントを探せ。
H4271  03:43:25.70–03:43:26.58  パントってどこにあるの?
C4159  03:43:26.44–03:43:27.56  コンパクトにあるのか?
H4272  03:43:26.66–03:43:28.02  コンパクトにあるのか?
C4160  03:43:30.92–03:43:32.20  すいません、自分落ちます。
H4273  03:43:31.11–03:43:32.39  すいません、自分落ちます。
C4161  03:43:32.20–03:43:33.08  お疲れ様です。
H4274  03:43:32.47–03:43:33.19  お疲れ様です。
C4162  03:43:33.08–03:43:33.64  お疲れ様
H4275  03:43:33.27–03:43:33.91  お疲れ様です
C4163  03:43:34.92–03:43:35.08  です。
C4164  03:43:35.08–03:43:35.40  はいはい。
H4276  03:43:35.11–03:43:35.91  はいはい。
C4165  03:43:35.88–03:43:37.08  あっ、はい。
H4277  03:43:36.07–03:43:37.59  あ、はい。
C4166  03:43:37.96–03:43:39.08  あっ、売るわ。
H4278  03:43:38.07–03:43:39.27  あ、売るわ。
C4167  03:43:39.32–03:43:39.72  うん。
H4279  03:43:39.43–03:43:39.83  うん。
C4168  03:43:39.88–03:43:40.28  パン粉。
H4280  03:43:39.99–03:43:40.39  パン粉。
C4169  03:43:40.44–03:43:40.84  あっ、売るわ。
H4281  03:43:40.47–03:43:42.87  あ、うるわ行け行けない。
C4170  03:43:40.84–03:43:42.28  あの、いけない。
C4171  03:43:43.08–03:43:43.80  いけなくなった。
H4282  03:43:43.19–03:43:43.91  行けなくなった。
C4172  03:43:43.96–03:43:44.60  あ、いけなくなった?
H4283  03:43:43.99–03:43:45.27  あ、行けなくなった?
C4173  03:43:45.56–03:43:45.96  そう。
H4284  03:43:45.75–03:43:47.11  そう、あ、うん、分
C4174  03:43:46.12–03:43:47.48  あっ、うん、分かった、分かった。
H4285  03:43:47.11–03:43:47.67  かった、わかった。
C4175  03:43:47.48–03:43:48.04  大丈夫。
H4286  03:43:47.75–03:43:49.19  大丈夫、ありがとうね。
C4176  03:43:48.04–03:43:48.76  ありがとうね。
C4177  03:43:49.16–03:43:49.80  ごめんね。
H4287  03:43:49.35–03:43:49.91  ごめんね。
C4178  03:43:49.80–03:43:50.84  またお願いします。
H4288  03:43:49.99–03:43:51.27  またお願いします。
C4179  03:43:51.48–03:43:51.88  ほーい。
H4289  03:43:51.75–03:43:52.07  ほい。
C4180  03:43:52.04–03:43:53.24  はい、じゃあね。
H4290  03:43:52.23–03:43:53.51  はい、じゃあね。
C4181  03:43:56.39–03:43:59.78  あのセリーが行けなくなったみたいなのであと1傭兵必要です傭
H4291  03:43:56.39–03:43:58.63  あのセリーが行けなくなったみたいなんで、
H4292  03:43:58.63–03:44:00.23  あと1位必要です。
```

#### T03:44

```text
C4182  03:44:03.78–03:44:06.10  兵声かけてみるけど何が必要?
H4293  03:44:04.01–03:44:06.25  傭兵、声かけてみるけど、何が必要?
C4183  03:44:06.10–03:44:10.58  ヘリ車地上って傭兵ちょっと待ってやるきたパント
H4294  03:44:06.33–03:44:09.13  ヘリクルーマー地上傭兵、ちょっと待って、
H4295  03:44:09.13–03:44:09.77  やる!
H4296  03:44:09.93–03:44:11.21  来た、パント。
C4184  03:44:11.62–03:44:12.18  ピンクでいいか
H4297  03:44:11.77–03:44:12.89  ピンクでいいか。
C4185  03:44:13.78–03:44:17.14  これだよねパントってパントって書いてあるよね待ってパント
H4298  03:44:13.85–03:44:16.41  これだよね、パントって、パントって書いてあるよね。
H4299  03:44:16.49–03:44:17.37  待って、パンと
C4186  03:44:18.18–03:44:20.26  パント2パント3みたいなのあったらどうしよう
H4300  03:44:18.33–03:44:20.89  パント2、パンと3みたいなあったらどうしよう。
C4187  03:44:23.14–03:44:23.94  いやこれだよな
H4301  03:44:23.29–03:44:24.57  いや、これだよな。
C4188  03:44:30.16–03:44:30.48  高
H4302  03:44:30.33–03:44:30.49  高
C4189  03:44:36.96–03:44:37.36  っちっちゃ
H4303  03:44:37.22–03:44:37.54  ちっちゃ
C4190  03:44:44.24–03:44:44.88  かわい
H4304  03:44:44.58–03:44:45.46  可愛い。
C4191  03:44:48.32–03:44:49.52  いうちのパラゴンが。
H4305  03:44:48.66–03:44:49.86  うちのパラゴンが
C4192  03:44:58.98–03:45:01.14  これマジでマジでちっちゃいんだけど
H4306  03:44:59.38–03:45:01.78  マジでマジでちっちゃいんだけど。
```

#### T03:45

```text
C4193  03:45:03.06–03:45:04.34  あ危ないごめん
H4307  03:45:03.36–03:45:04.64  ああ危ないごめん
C4194  03:45:10.50–03:45:10.74  あれ?
H4308  03:45:10.56–03:45:11.12  あれになる
C4195  03:45:11.54–03:45:11.94  なるように
H4309  03:45:11.92–03:45:12.24  ように
C4196  03:45:13.70–03:45:20.18  ああそうっすああなるほどねで止めてああそうそうそうそうでで片方閉まってなくね
H4310  03:45:13.84–03:45:16.64  あ、そうっすなるほどねで止めて。
H4311  03:45:16.72–03:45:18.96  ああ、そうそうそうそうで。
H4312  03:45:19.36–03:45:20.80  片方閉まってなくね?
H4313  03:45:20.96–03:45:23.68  あ、これ多分ずれてる、あ、でも俺の画面だと大丈夫なんで、
C4197  03:45:20.98–03:45:25.14  あっこれ多分ずれてるあっでも俺の画面だと大丈夫なんでうんそれで大丈夫っすよ前前にず
H4314  03:45:23.68–03:45:24.64  うん、それで大丈夫ですよ。
H4315  03:45:24.72–03:45:25.84  前前にずらしちゃって大
C4198  03:45:25.14–03:45:28.26  らしちゃって大丈夫っすよ亀田さんそれでじゃあそれでワンチャン大丈夫かも?
H4316  03:45:25.84–03:45:26.88  丈夫ですよ、亀さんそれで。
H4317  03:45:26.96–03:45:28.56  じゃあそれでワンチャン大丈夫。
C4199  03:45:28.54–03:45:29.66  あ、え、パント買ってきました。
H4318  03:45:28.64–03:45:30.24  あ、え、パンと買ってきました。
C4200  03:45:31.02–03:45:31.98  あ、じゃあ、パントでいける。
H4319  03:45:31.34–03:45:32.06  あ、じゃあパントできる。
C4201  03:45:31.98–03:45:33.10  これ何で埋めてんの、これ。
H4320  03:45:32.14–03:45:33.66  これ何で埋めてんのこれ?
C4202  03:45:33.90–03:45:34.30  ゴーカート。
H4321  03:45:33.98–03:45:36.30  ゴーカートああゴーカートね。
C4203  03:45:34.30–03:45:36.06  ああ、ゴーカートね。
H4322  03:45:36.38–03:45:39.58  うん、開かなきゃ何でもいいみたいな。
C4204  03:45:37.65–03:45:39.26  まあ、開かなきゃ何でもいいみたいな。
C4205  03:45:39.50–03:45:40.78  はいはいはいはい。
H4323  03:45:39.66–03:45:40.46  はいはいはいはい。
H4324  03:45:40.54–03:45:41.26  話ではある。
H4325  03:45:41.34–03:45:41.98  うん。
C4206  03:45:42.70–03:45:44.06  開かなきゃ何でもいいらしいね。
H4326  03:45:42.94–03:45:44.70  開かなきゃ何でもいいらしいね。
C4207  03:45:59.10–03:46:00.22  パンパン詰めてくんか。
```

#### T03:46

```text
C4208  03:46:09.54–03:46:13.86  なるほどなるほどでこれバックで止めるってことねはい
H4327  03:46:09.70–03:46:11.30  なるほど、なるほど。
H4328  03:46:11.38–03:46:13.38  で、これバックで止めるってことね。
H4329  03:46:13.70–03:46:14.34  はい。
C4209  03:46:14.42–03:46:21.46  はいであとはえっと野良のえっとひも先輩これ上につけといて
H4330  03:46:14.50–03:46:15.06  はい。
H4331  03:46:15.14–03:46:20.74  で、あとは、えっと、野良の、えっと、紐せないこれ上につけと
H4332  03:46:20.82–03:46:25.62  いて、みんなでどんどん車を中に詰めてくはーい
C4210  03:46:22.18–03:46:26.26  みんなでどんどん車を中に詰めてくとはーいはい
C4211  03:46:26.98–03:46:30.74  私車何台も持ってるから持ってきちゃおうかな出して
H4333  03:46:27.22–03:46:29.06  私車何台も持ってるからもう。
H4334  03:46:29.47–03:46:30.51  できちゃうかな。
H4335  03:46:30.59–03:46:31.47  出して。
C4212  03:46:32.98–03:46:37.46  で1台1回目俺これいっていいですか1個目うんはいお願いします。
H4336  03:46:33.07–03:46:35.47  で、1台目、1回目、俺行っていいですか?
H4337  03:46:35.55–03:46:36.43  1個目の詰めるの。
H4338  03:46:36.51–03:46:36.75  うん。
H4339  03:46:36.91–03:46:37.71  はい、お願いします。
C4213  03:46:37.62–03:46:38.74  はいお願いします。
H4340  03:46:37.79–03:46:38.99  はい、お願いします。
C4214  03:46:39.14–03:46:39.38  はい。
H4341  03:46:39.31–03:46:39.71  はい。
C4215  03:46:39.78–03:46:40.58  じゃあじゃあこいつ
C4216  03:46:48.98–03:46:49.14  あ
C4217  03:46:56.74–03:46:59.30  あワンちゃんああオッケーオッケーいや俺奥のやつやるっすわ
H4342  03:46:57.07–03:46:57.47  ワンチャン。
H4343  03:46:57.86–03:46:59.54  ok ok、いや、俺奥のやつやるっすわ
```

#### T03:47

```text
C4218  03:47:01.46–03:47:02.90  ああいつが乗らなかったのか。
H4344  03:47:01.78–03:47:03.22  あいつは乗らなかったのか
C4219  03:47:04.98–03:47:08.74  待って、うちのモルカーを詰めようとしてない。
H4345  03:47:06.18–03:47:08.98  うちのモルカーを詰めようとしてない?
C4220  03:47:08.90–03:47:09.70  これ詰めたやばい。
H4346  03:47:09.06–03:47:10.18  これ詰めたやばい?
C4221  03:47:10.26–03:47:11.37  ええ、まあ、別にやばくはない。
H4347  03:47:10.26–03:47:12.18  え、ま、別にやばくはない。
C4222  03:47:11.37–03:47:13.14  ええ、これ詰めない。
H4348  03:47:12.34–03:47:13.62  え、これ詰めない?
C4223  03:47:13.94–03:47:15.06  いや、詰めてもいいよ。
H4349  03:47:13.94–03:47:15.54  いや、詰めてもいいよ。
C4224  03:47:15.54–03:47:16.02  詰めてもいい。
H4350  03:47:15.62–03:47:16.18  集めてもいい?
C4225  03:47:16.18–03:47:16.98  うん、詰めてもいい。
H4351  03:47:16.26–03:47:17.54  うん、詰めてもいい。
C4226  03:47:17.54–03:47:18.26  乗りやすそうじゃね。
C4227  03:47:27.22–03:47:28.98  ああ、はいはい、そのまま行って。
H4352  03:47:27.51–03:47:29.43  ああ、はいはい、そのまま行って。
C4228  03:47:29.22–03:47:30.34  乗りやすい車。
C4229  03:47:32.58–03:47:34.02  大変そうやな、これ。
H4353  03:47:32.79–03:47:34.55  大変そうやな、これ。
C4230  03:47:35.38–03:47:36.50  この作業やばいね。
H4354  03:47:35.67–03:47:37.11  この作業やばいね。
C4231  03:47:47.56–03:47:51.32  え、これはあとただ適当にもうとりあえず式詰めるだけ。
H4355  03:47:47.67–03:47:51.67  え、これはあとた、ただ適当にもうとりあえず敷き詰めるだけ?
C4232  03:47:52.28–03:47:53.24  そう、そう、
H4356  03:47:52.47–03:47:54.23  そう、そう、いつか詰めて。
C4233  03:47:54.44–03:47:56.36  その車ね、乗らないかも、これに。
H4357  03:47:54.55–03:47:56.87  その車ね、乗らないかも、これに、あの
C4234  03:47:56.60–03:47:57.08  あの。
```

#### T03:48

```text
C4235  03:48:01.56–03:48:01.88  うん。
H4358  03:48:01.78–03:48:02.50  うん。
C4236  03:48:08.20–03:48:08.84  動かへん。
H4359  03:48:08.42–03:48:10.50  動かへん動いた。
C4237  03:48:09.40–03:48:09.72  動いた。
C4238  03:48:12.52–03:48:12.84  これは。
H4360  03:48:12.74–03:48:13.38  これは?
H4361  03:48:13.46–03:48:14.74  これ違うか。
C4239  03:48:18.42–03:48:19.94  乗せんのむずそうすぎんこれ。
H4362  03:48:18.58–03:48:20.02  乗せんのむずそうすぎん、これ。
C4240  03:48:19.94–03:48:22.10  だからバックで乗せんのがあれなのか
H4363  03:48:20.10–03:48:22.74  だからこれバックで乗せんのがあれなのか。
C4241  03:48:25.94–03:48:29.78  じゃあ裏目さ、それ車誰かに任せた方がいいかもいったんオッケー
H4364  03:48:25.94–03:48:28.82  ちょ、裏でさ、それ車誰かに任し、任した方がいいかも。
H4365  03:48:29.66–03:48:30.06  オッケー
C4242  03:48:31.86–03:48:35.86  裏目さん車持ってうわ待っていけそうあっ今あるある1である1である
H4366  03:48:32.14–03:48:34.22  ラムさん車うわ、待って、行けそう。
H4367  03:48:34.46–03:48:34.86  今ある
C4243  03:48:36.66–03:48:38.50  誰かそれをかけ詰めるわじゃあうん
H4368  03:48:37.82–03:48:38.06  わじゃあ
C4244  03:48:40.18–03:48:42.10  もうちょっとちゃんと正面からの角度で。
H4369  03:48:40.46–03:48:42.70  もうちょっとちゃんと正面からの角度で。
C4245  03:48:42.82–03:48:43.62  っていうことは?
H4370  03:48:43.02–03:48:43.74  っていうことは
C4246  03:48:45.40–03:48:47.16  むずそうでくさ
H4371  03:48:45.82–03:48:47.10  むずそうで草
C4247  03:48:48.60–03:48:50.12  これうまい人いるうまいと思うの
H4372  03:48:49.10–03:48:54.94  うまい人いるよね、多分無理かも、これうちの無理入んないかも、
C4248  03:48:51.56–03:48:54.20  せのほう多分無理かもこれこれうちの無理?
H4373  03:48:54.94–03:48:56.30  高さが拾ったけど
C4249  03:48:57.72–03:49:00.28  これ無理か1Cはいける1Cは多分いける
H4374  03:48:57.90–03:48:59.50  これ無理かイッシーはいける。
H4375  03:48:59.58–03:49:00.38  イッシーは多分いける。
```

#### T03:49

```text
C4250  03:49:00.84–03:49:03.80  やばいやばいジャーニーに吸われてこいつをどかせられない
H4376  03:49:01.27–03:49:04.47  やばい、やばい、ジャーニーに吸われて、こいつをどかせられない。
C4251  03:49:04.60–03:49:10.36  ダメだろこれいったん任せてもいいけどうちらもう運転サーバーでこの詰める練習だけをする
H4377  03:49:04.79–03:49:07.67  だめだろ、これ、ま、一旦任せてもいいけど、
H4378  03:49:07.67–03:49:10.95  うちらも運転サーバーでこの詰める練習だけをする。
H4379  03:49:13.67–03:49:15.67  いや、でも、これもう1回これ再トライするわ、
C4252  03:49:13.72–03:49:15.96  いやでもこれうちもう一回これ再トライするわこいつで
H4380  03:49:15.67–03:49:16.07  こいつで
C4253  03:49:16.92–03:49:18.76  こいつだけちょっと一回トライしてもいい?
H4381  03:49:17.11–03:49:18.95  こいつだけちょっと1回トライしてもいい?
C4254  03:49:18.80–03:49:19.36  それいけそう。
H4382  03:49:19.03–03:49:22.79  それ行けそう、はい、どうぞ。
C4255  03:49:21.28–03:49:22.08  それ、はい、どうぞ。
C4256  03:49:22.08–03:49:24.00  た、多分、いいよ、いい。
H4383  03:49:23.03–03:49:24.07  多分、うん、いいよいい
C4257  03:49:30.08–03:49:30.80  あ、すみません、すみません。
H4384  03:49:30.13–03:49:30.93  あ、すいませんすいません。
C4258  03:49:30.80–03:49:31.52  すみません、すみません。
H4385  03:49:31.01–03:49:32.05  すいません、すいません。
C4259  03:49:35.04–03:49:37.44  あの、その、あ、いけたわ、ちょっと待って。
H4386  03:49:35.25–03:49:38.05  あの、その、あ、行けたわ、ちょっと待って。
C4260  03:49:38.48–03:49:39.36  パカって開いてると。
H4387  03:49:38.69–03:49:39.57  パカって開いてると。
H4388  03:49:40.69–03:49:45.17  これ、無理かも、ペパさん、
C4261  03:49:42.64–03:49:43.44  え、無理かも。
C4262  03:49:44.16–03:49:44.72  ペパさん。
C4263  03:49:45.68–03:49:47.92  ちょっと、ちょっとペパさん、一回お願いします。
H4389  03:49:45.81–03:49:45.97  ちょっと
H4390  03:49:46.61–03:49:48.29  ペパさん、1回お願いします。
C4264  03:49:51.60–03:49:52.08  待って、これ。
H4391  03:49:51.65–03:49:53.49  待って、これ、乗せんのむずくない?
C4265  03:49:52.26–03:49:56.18  のせんのむずくないめっちゃいやこれは今日終わったら
H4392  03:49:53.57–03:49:54.05  めっちゃ。
H4393  03:49:54.13–03:49:56.13  いや、これは今日終わったら
C4266  03:49:56.82–03:50:03.62  やろうこれ詰める練習これ詰める詰める練習今はちょっと時間がないからこうやってお
H4394  03:49:57.09–03:49:57.81  やろうこれ。
H4395  03:49:58.42–03:49:59.86  詰める練習。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 03:50–04:00

[03:50](#t0350) · [03:51](#t0351) · [03:52](#t0352) · [03:53](#t0353) · [03:54](#t0354) · [03:55](#t0355) · [03:56](#t0356) · [03:57](#t0357) · [03:58](#t0358) · [03:59](#t0359)

#### T03:50

```text
H4396  03:50:00.42–03:50:01.46  詰める、詰める練習。
H4397  03:50:01.54–03:50:05.54  うん、今はちょっと時間がないから、こうやっておちょお願いしますってやってるけど、
C4267  03:50:04.02–03:50:07.54  願いしますってやってるけどこれもう配信が終わったらもう
H4398  03:50:05.54–03:50:07.78  これもう配信が終わったらもう
C4268  03:50:08.66–03:50:13.22  3時以降もずっとこれこれの練習永遠これ?
H4399  03:50:08.90–03:50:10.58  3時以降もずっとこれ。
H4400  03:50:11.06–03:50:12.18  これの練習。
H4401  03:50:12.74–03:50:15.54  永遠にこれもう永遠にこれ、朝までこれ。
C4269  03:50:13.30–03:50:15.22  もう永遠にこれ朝までこれ
C4270  03:50:17.46–03:50:18.26  石無理?
H4402  03:50:18.90–03:50:21.62  うん、石多分入んないかもしれないですね。
C4271  03:50:19.06–03:50:22.90  石多分入んないかもしれないですねこれ車買ってきた方がいいなんか
H4403  03:50:21.94–03:50:24.18  これ車買ってきた方がいいなんか適当に。
H4404  03:50:24.26–03:50:27.14  いや、いや、車と取ってくるか、その辺のやつ。
C4272  03:50:24.40–03:50:29.36  いや車取ってくるかその辺のやつえっNPC車でもいけるの?
H4405  03:50:27.88–03:50:29.64  え、え、npc車でも行けんの?
C4273  03:50:29.52–03:50:31.92  NPC車でもいけるらしいえっ
H4406  03:50:29.72–03:50:31.64  npc車でも行けるらしい。
H4407  03:50:34.68–03:50:36.36  え、これ無理なんじゃない、やっぱり
C4274  03:50:34.72–03:50:36.32  これ無理なんじゃないやっぱり
C4275  03:50:41.36–03:50:46.56  これも無理なやつだあっこれ無理なんだ待って待ってこれどういう車だったらいけるの?
H4408  03:50:41.48–03:50:42.36  これも無理なやつだ。
H4409  03:50:42.44–03:50:43.96  あ、これも無理なんだ。
H4410  03:50:44.12–03:50:47.00  待って待って、これどういう車だったら行けるの?
H4411  03:50:50.12–03:50:52.04  なんかちょっと、ちょっと高いやつ。
C4276  03:50:52.08–03:50:57.44  ちょっと高いやつ車高ちょっと高いやつイグナスもう煙吹いてきてるからさ変えた方がいいわ
H4412  03:50:52.28–03:50:54.36  ちょっと高いやつ、車高ちょっと高いやつ。
H4413  03:50:55.08–03:50:57.64  もうなんか煙吹いてきてるからさ、変えた方がいいわ。
C4277  03:50:57.98–03:50:59.10  どうやってみんなこれ詰めるの?
H4414  03:50:59.04–03:51:01.52  あじゃあ僕のいるメカニックいるよ、メカニックいるよ、
C4278  03:50:59.10–03:51:00.62  あ、じゃあ奥の、いや、あの、メカニックいるよ、
```

#### T03:51

```text
C4279  03:51:00.62–03:51:01.42  メカニックいるよ、今。
H4415  03:51:01.52–03:51:01.76  今
H4416  03:51:02.88–03:51:06.88  ガレージにもこれさ、乗る、乗る車買った方が早くね?
C4280  03:51:03.66–03:51:06.70  これさ、乗る、乗る車買った方が早くね?
C4281  03:51:06.94–03:51:07.66  買えるやつで。
H4417  03:51:07.12–03:51:07.76  買えるやつで。
C4282  03:51:07.66–03:51:08.54  まあ、早いかも。
H4418  03:51:07.84–03:51:08.64  ああ、早いかも
C4283  03:51:09.50–03:51:10.38  だよね、多分。
H4419  03:51:09.68–03:51:10.88  だよね、多分。
C4284  03:51:11.26–03:51:12.30  買った方が早そうだね。
H4420  03:51:11.36–03:51:12.88  買った方が早そうだね、ないかも。
C4285  03:51:12.86–03:51:13.90  ちょっと待って、聞いてみよう。
H4421  03:51:12.96–03:51:14.16  ちょっと待って、聞いてみよう。
C4286  03:51:14.46–03:51:15.42  これ詰めちゃって大丈夫?
H4422  03:51:14.56–03:51:15.68  これ詰めちゃって大丈夫?
C4287  03:51:15.82–03:51:16.22  ねえねえ。
H4423  03:51:17.52–03:51:19.28  okペッパーさんちょっと待って、待って、
C4288  03:51:17.90–03:51:18.54  ペッパーさん。
C4289  03:51:18.62–03:51:19.82  待って待って待って、ペッパーさん。
H4424  03:51:19.28–03:51:22.56  待って、ペッパーさん今ね、ここのこれ直してもらってるから、
C4290  03:51:19.82–03:51:22.30  あの、今ね、この、これ直してもらってるから、
C4291  03:51:22.38–03:51:23.02  ちょっと待ってほしい。
H4425  03:51:22.56–03:51:25.60  ちょっと待ってほしいプッパさん、これ確実に乗る車って、
C4292  03:51:23.26–03:51:25.82  ペッパーさん、これ確実に乗る車って、ちなみ
H4426  03:51:25.60–03:51:28.48  ちなみに何ですかともう確実に乗せれる車を今
C4293  03:51:26.94–03:51:28.54  に何ですか?
C4294  03:51:28.76–03:51:29.88  買ってこようみたいな。
H4427  03:51:29.06–03:51:30.10  買ってこようみたいな。
C4295  03:51:30.68–03:51:32.68  でもね、でもね、多分ね、あと一台。
H4428  03:51:30.90–03:51:32.98  でもねでもね、多分ね、あと1台
C4296  03:51:35.88–03:51:37.32  あと一台でいいの。
H4429  03:51:36.02–03:51:37.62  あと1台でいいの
C4297  03:51:42.20–03:51:44.60  やばい、あ、でも今救急隊がちょうど。
H4430  03:51:42.26–03:51:44.66  やばい、あーでも今救急隊がちょうど
C4298  03:51:44.67–03:51:45.24  すいません。
C4299  03:51:45.24–03:51:45.72  すいません。
H4431  03:51:45.54–03:51:46.18  すいません。
C4300  03:51:46.68–03:51:47.64  これ、これ、これ。
H4432  03:51:46.90–03:51:49.38  これ、これ、これ、それ、それありがとうございます
C4301  03:51:47.72–03:51:48.92  それ、それ、それ、それ。
C4302  03:51:48.92–03:51:49.24  ありがとうございます。
C4303  03:51:49.24–03:51:49.40  あ
C4304  03:51:50.76–03:51:51.72  あ、やばい。
C4305  03:51:51.72–03:51:52.20  やばい。
H4433  03:51:51.94–03:51:54.18  やばい、ちょっと待って。
C4306  03:51:52.84–03:51:53.64  ちょっと待って。
C4307  03:51:55.40–03:51:57.80  すっごいのよ、ここ、ありがとうございます。
H4434  03:51:55.78–03:51:57.94  すっごいのよ、ここ、ありがとうございます。
C4308  03:51:58.84–03:52:00.28  もう一回南から来い。
H4435  03:51:59.23–03:52:00.51  もう1回南から来い
```

#### T03:52

```text
C4309  03:52:02.68–03:52:03.32  いや、来ない。
H4436  03:52:02.83–03:52:03.87  や、来ない。
C4310  03:52:04.36–03:52:04.92  大丈夫ですか?
H4437  03:52:04.51–03:52:05.23  大丈夫ですか?
C4311  03:52:05.08–03:52:05.72  殴りましょうか?
H4438  03:52:05.31–03:52:05.95  殴りましょうか?
C4312  03:52:05.80–03:52:06.84  私に請求しといて。
H4439  03:52:06.03–03:52:06.99  私に設計してて
C4313  03:52:10.28–03:52:13.72  ちょっと待って、死にたくないって言いながら消えてったんだけど。
H4440  03:52:11.63–03:52:14.35  死にたくないって言いながら消えてったんだけど。
C4314  03:52:15.64–03:52:16.04  すいません。
H4441  03:52:15.87–03:52:17.95  すいません、もう1人でお願いします
C4315  03:52:16.68–03:52:17.88  もう一人お願いします。
C4316  03:52:18.60–03:52:19.32  アイテムルームか。
H4442  03:52:20.99–03:52:22.03  ありがとうございます。
C4317  03:52:22.12–03:52:23.32  ありがとう、パルさん。
H4443  03:52:22.35–03:52:23.63  ありがとう、パルさん。
C4318  03:52:24.20–03:52:27.24  車高高い車、車高高い車を捕まえろ。
H4444  03:52:24.43–03:52:27.31  車高高い車、車高高い車を3捕まえろ。
C4319  03:52:28.84–03:52:30.28  え、これは、これいけるんじゃない?
H4445  03:52:28.95–03:52:30.47  え、これはこれいけるんじゃない?
C4320  03:52:30.36–03:52:30.92  これ無理?
H4446  03:52:30.55–03:52:31.43  これ無理?
C4321  03:52:30.92–03:52:33.08  これいけるか?
C4322  03:52:36.06–03:52:37.90  ちょっと待って、次は武器構えるのが早いね、
H4447  03:52:36.15–03:52:38.23  ちょっと待って、違う武器構えのが早いね、
C4323  03:52:37.90–03:52:38.22  これ。
H4448  03:52:38.23–03:52:38.79  これ。
C4324  03:52:39.34–03:52:40.38  一回止めてからだね。
H4449  03:52:39.43–03:52:40.87  1回止めてからだね。
H4450  03:52:40.95–03:52:41.59  ありがとうございます
C4325  03:52:42.78–03:52:45.82  待って、ごめん、パルさん、ごめん、回復してもらってもいいかな。
H4451  03:52:42.87–03:52:46.31  待って、ごめん、パルさん、ごめん、回復してもらってもいいかな、
C4326  03:52:45.98–03:52:47.02  本当にすいません。
H4452  03:52:46.31–03:52:47.35  本当にすいません。
H4453  03:52:52.23–03:52:54.07  それ連絡しようと思ってて。
C4327  03:52:58.22–03:52:59.26  ありがとうございます。
H4454  03:52:58.44–03:52:59.32  ありがとうございます
```

#### T03:53

```text
C4328  03:53:00.06–03:53:01.58  ディスコード消して。
H4455  03:53:00.52–03:53:01.64  ディスコード消して
H4456  03:53:03.16–03:53:04.60  もいいありがとうございます。
C4329  03:53:03.66–03:53:04.46  ありがとうございます。
H4457  03:53:04.68–03:53:05.48  大丈夫?
C4330  03:53:13.08–03:53:15.08  いやこれは多分ダメだと思う低いかな。
H4458  03:53:13.16–03:53:14.60  いや、これは多分ダメだと思う。
H4459  03:53:14.68–03:53:15.64  低いかな。
C4331  03:53:15.96–03:53:16.84  低いんだ。
H4460  03:53:16.28–03:53:17.32  低いんだ。
C4332  03:53:20.76–03:53:28.44  大丈夫大丈夫直前に集まって傭兵の人に伝えると二度手間になっちゃって余計に時間かか
H4461  03:53:21.00–03:53:22.68  大丈夫大丈夫。
H4462  03:53:25.00–03:53:27.24  傭兵の人に伝えると二度手間になっちゃって
H4463  03:53:27.62–03:53:29.22  で、余計に時間かかっちゃうから
C4333  03:53:28.44–03:53:29.96  っちゃうからスーパーさん
C4334  03:53:32.28–03:53:32.52  えっ?
C4335  03:53:32.52–03:53:33.72  スーパーさんって言ってもらっていいですか。
H4464  03:53:33.14–03:53:33.86  って言ってもらっていいですか?
C4336  03:53:33.72–03:53:35.56  パラゴンどうですかってうん
H4465  03:53:33.94–03:53:35.06  パラゴンどうですかって
C4337  03:53:39.78–03:53:42.66  待って待って待って待ってえ待って待って
H4466  03:53:39.94–03:53:42.18  待って、待って待って、待って待って、えー、
H4467  03:53:42.18–03:53:42.74  待って待って
H4468  03:53:44.82–03:53:45.54  くそはいはい
C4338  03:53:46.82–03:53:53.22  待ってこのゲームって車止めるの実はやっぱむずいんじゃねもう修理してほしい車ないか?
H4469  03:53:47.22–03:53:50.90  待って、このゲームって車止めんの実はやっぱむずいんじゃね?
H4470  03:53:51.54–03:53:53.70  もう修理してほしい車ないか。
C4339  03:53:57.49–03:53:59.17  もうメカニックさん帰りますよ。
H4471  03:53:57.54–03:53:58.98  もうメカニックさん帰ります。
```

#### T03:54

```text
C4340  03:54:00.21–03:54:01.17  はいありがとう
H4472  03:54:00.47–03:54:01.27  はい、ありがとう
H4473  03:54:03.75–03:54:03.91  ございます
C4341  03:54:04.61–03:54:06.13  OKOK1台入れた1台入れた
H4474  03:54:04.71–03:54:06.47  okok1台入れた1台入れた
C4342  03:54:08.84–03:54:12.44  待って、うちが1個ガチャで当てたやつ持ってきてみようかな。
H4475  03:54:08.95–03:54:13.03  待って、うちが1個ガチャで当てたやつ持ってきてみようかな。
C4343  03:54:13.16–03:54:15.08  確かに、あれ乗るんちゃうかワンちゃんあ
H4476  03:54:13.35–03:54:15.51  確かにあれ乗るんちゃうかワンチャン。
C4344  03:54:21.24–03:54:21.64  りがとうございます
H4477  03:54:21.27–03:54:21.67  ありがとうございます
C4345  03:54:23.64–03:54:24.12  一応置いと
C4346  03:54:25.72–03:54:26.92  くいらなかったら返して
C4347  03:54:34.36–03:54:36.04  ウルハさんラムがさ
H4478  03:54:34.53–03:54:36.05  ウルハさん、ラムがさあ
H4479  03:54:36.69–03:54:38.93  うん、持ってる青い車あるじゃないですか、
C4348  03:54:37.16–03:54:38.68  持ってる青い車あるじゃないですか。
C4349  03:54:38.68–03:54:39.40  車高高い。
H4480  03:54:38.93–03:54:39.89  車高高いあれは
C4350  03:54:39.40–03:54:39.72  あれは?
C4351  03:54:40.34–03:54:42.26  一回前まで持ってきてもいいかも。
H4481  03:54:40.53–03:54:42.45  1回も前まで持ってきてもいいかも。
C4352  03:54:42.26–03:54:44.82  うちも今一台持ってきてみようかなと思って走ってる。
H4482  03:54:42.53–03:54:45.01  うちも今1台持ってきてみようかなと思って走ってる
C4353  03:54:45.70–03:54:46.74  オッケー、持ってくる。
H4483  03:54:45.81–03:54:46.93  ok持ってくる
C4354  03:54:48.18–03:54:48.50  何?
H4484  03:54:48.37–03:54:49.89  何なんか走るの遅くね?
C4355  03:54:48.58–03:54:49.62  なんか走るの遅くね?
C4356  03:54:49.86–03:54:50.66  そんなことない?
H4485  03:54:49.97–03:54:50.69  そんなことない
```

#### T03:55

```text
C4357  03:55:06.34–03:55:08.58  車詰めもう大丈夫だって、ガレージの方。
H4486  03:55:06.63–03:55:08.87  車詰めもう大丈夫だってガレージの方。
C4358  03:55:08.82–03:55:09.22  あ、本当?
H4487  03:55:08.95–03:55:09.91  あ、本当?
H4488  03:55:10.23–03:55:10.39  はい
C4359  03:55:10.26–03:55:10.58  ナイス。
C4360  03:55:11.22–03:55:11.94  あとジャーニーか?
H4489  03:55:11.27–03:55:12.47  あとジャーニーか?
H4490  03:55:12.79–03:55:13.75  あとジャーニーok
C4361  03:55:12.84–03:55:13.72  あとじゃあねオッケー。
C4362  03:55:15.72–03:55:16.84  もう怪我してるわけではない。
H4491  03:55:15.91–03:55:17.11  怪我してるわけではない
C4363  03:55:18.20–03:55:19.08  なんか遅くね。
H4492  03:55:18.23–03:55:19.67  なんか遅くね?
C4364  03:55:28.28–03:55:29.56  今これはスタミナ切れてる。
H4493  03:55:28.31–03:55:29.75  今、これはスタミナ切れてる。
C4365  03:55:31.00–03:55:31.32  あ、
H4494  03:55:39.32–03:55:42.36  あ、傭兵の方4人呼んで今から来れるそうなので、
C4366  03:55:39.40–03:55:42.12  傭兵の方四人呼んで今から来れるそうなので、
C4367  03:55:42.12–03:55:44.12  もう少ししたら正面入り口に来てもらいます。
H4495  03:55:42.36–03:55:44.60  もう少ししたら正面入り口に来てもらいます。
C4368  03:55:44.52–03:55:45.32  ありがとう。
H4496  03:55:44.68–03:55:45.40  okありがとう
C4369  03:55:45.32–03:55:45.96  ありがとう。
C4370  03:55:47.00–03:55:47.24  ありがとう。
```

#### T03:56

```text
C4371  03:56:06.28–03:56:07.32  おー。
H4497  03:56:06.73–03:56:07.37  おお
C4372  03:56:12.44–03:56:12.92  待って。
H4498  03:56:12.65–03:56:13.45  待って、
C4373  03:56:15.16–03:56:16.12  これ2代目
H4499  03:56:15.29–03:56:16.33  これ2台目
C4374  03:56:22.84–03:56:26.84  あっお手をお願いします2代目は左から
H4500  03:56:23.05–03:56:25.21  あ、5点お願いします。
H4501  03:56:25.85–03:56:27.13  2台目は左から
C4375  03:56:29.40–03:56:35.08  2代目これ普通にあっ右から普通に入って左に切って決めあれにすんのか。
H4502  03:56:29.69–03:56:30.57  2台目これ。
H4503  03:56:31.47–03:56:34.51  普通、あ、右から普通に入って、左に切って決め、
H4504  03:56:34.51–03:56:35.23  あれにするのか。
C4376  03:56:35.08–03:56:39.32  ガチでもうガチでこれ詰める練習しよういやほんとにうちもうガチでやるようち今日
H4505  03:56:35.31–03:56:37.71  ガチでもうガチで、これ詰める練習しようか。
H4506  03:56:37.79–03:56:38.99  いや、本当にうちもうガチでやる。
H4507  03:56:39.07–03:56:42.99  うち今日今日から毎日3時間詰める練習するわ。
C4377  03:56:39.64–03:56:42.28  今日から毎日3時間詰める練習するわ
H4508  03:56:44.91–03:56:46.51  ああ、ごめんなさい。
C4378  03:56:44.92–03:56:45.64  あごめんなさい。
H4509  03:56:46.67–03:56:50.67  でも、あれでしょ、あの、え、他方さなんか一点集中ってさ、
C4379  03:56:46.68–03:56:50.12  でもあれでしょあのえっ小方さなんか一点集中ってさ、
C4380  03:56:50.52–03:56:51.64  何するかまだ決まってない。
H4510  03:56:50.67–03:56:51.87  何するかまだ決まってないの?
C4381  03:56:51.88–03:56:53.40  まあ決まってないけど。
H4511  03:56:51.95–03:56:52.83  ま、決まってない
H4512  03:56:52.83–03:56:59.63  けど。
C4382  03:56:59.16–03:56:59.72  むずそう。
C4383  03:56:59.96–03:57:01.00  なんかむずそう。
```

#### T03:57

```text
H4513  03:57:00.32–03:57:01.12  なんかむずそう
H4514  03:57:01.76–03:57:02.24  車ね。
H4515  03:57:02.32–03:57:04.64  うん、これ、これ、そこの後ろにある
C4384  03:57:02.36–03:57:04.44  これこれ、そこの後ろにある。
C4385  03:57:06.84–03:57:09.16  あの黒い車で押してほしいかも、俺の車で。
H4516  03:57:06.96–03:57:09.44  あの黒い車で押してほしいかも、俺の車で。
C4386  03:57:09.40–03:57:09.64  わかった。
H4517  03:57:09.52–03:57:10.00  わかった。
C4387  03:57:09.64–03:57:10.76  アタック強いから。
H4518  03:57:10.08–03:57:11.28  アタック強いから。
C4388  03:57:12.60–03:57:13.72  待って、ラムチ。
H4519  03:57:12.72–03:57:13.68  待って、ダムち
C4389  03:57:14.52–03:57:17.00  ペパさんの車でアタックしてほしいって言われた。
H4520  03:57:14.64–03:57:17.44  ペパホンの車でアタックしてほしいって言われた。
H4521  03:57:19.68–03:57:20.32  あ、これじゃない?
H4522  03:57:20.40–03:57:21.04  両兵で入ります。
H4523  03:57:21.12–03:57:21.20  お願い
C4390  03:57:21.32–03:57:22.04  あ、これ
H4524  03:57:22.00–03:57:22.48  これだよね。
H4525  03:57:22.88–03:57:27.92  お願いします。
C4391  03:57:25.80–03:57:25.96  じゃない。
H4526  03:57:28.80–03:57:29.52  お願いします。
H4527  03:57:30.27–03:57:30.75  おはようございます
H4528  03:57:46.75–03:57:48.59  89振りかけになったね。
C4392  03:57:52.72–03:57:56.08  こいつを次は変わったっぽいね。
H4529  03:57:52.91–03:57:54.59  こいつを次は
H4530  03:57:55.39–03:57:56.11  変わったっぽいね
C4393  03:57:57.44–03:57:59.36  まあ俺らの実力がちょっと開けた方がいいかも。
H4531  03:57:58.51–03:57:59.47  ちょっと開けた方がいいかも。
C4394  03:57:59.36–03:58:00.08  ここ危ないよ。
H4532  03:57:59.55–03:58:00.67  ここ危ないよ。
```

#### T03:58

```text
C4395  03:58:00.80–03:58:01.04  はい。
H4533  03:58:00.83–03:58:01.23  はい。
C4396  03:58:03.52–03:58:03.84  失礼します。
H4534  03:58:03.68–03:58:04.64  失礼します。
C4397  03:58:18.08–03:58:18.56  やば。
H4535  03:58:18.40–03:58:19.12  やば。
H4536  03:58:20.08–03:58:22.48  え、これジャーニーこれ乗せたんすか?
C4398  03:58:20.16–03:58:22.08  え、これジャーニーこれ乗せたんすか?
C4399  03:58:22.40–03:58:22.88  うん。
H4537  03:58:22.56–03:58:23.28  うん。
C4400  03:58:23.44–03:58:27.12  ジャーニー乗せてくれたイグナスでジャーニー乗りますよ
H4538  03:58:23.44–03:58:25.04  でもジャーニー乗せてくれた。
H4539  03:58:25.12–03:58:26.16  イグナスで?
H4540  03:58:26.32–03:58:27.84  ジャーニー乗りますよ。
C4401  03:58:29.28–03:58:31.04  やっぱケガしてるわ、うち、いつの間に
H4541  03:58:29.44–03:58:31.36  やっぱ怪我してるわ、うち、いつの間に?
H4542  03:58:33.56–03:58:35.00  いいんだよな、この車。
C4402  03:58:40.64–03:58:40.96  おお
H4543  03:58:40.92–03:58:41.40  おお
C4403  03:58:42.72–03:58:43.12  あっ来た
H4544  03:58:42.84–03:58:43.80  あ、来た。
C4404  03:58:45.12–03:58:46.08  すごい
H4545  03:58:45.56–03:58:46.52  すごい。
C4405  03:58:47.52–03:58:50.88  パンクしてる、このジャーニーでこれ後ろに下げればいいか
H4546  03:58:47.96–03:58:49.56  パンクしてるこのチャーニー。
H4547  03:58:49.72–03:58:51.56  ここで後ろに下げればいいか。
C4406  03:58:57.18–03:58:59.18  買った車って消えないからいいな。
H4548  03:58:57.32–03:58:59.72  買った車って消えないからいいな。
C4407  03:58:59.66–03:59:00.14  確かに。
H4549  03:58:59.88–03:59:00.68  確かに。
```

#### T03:59

```text
C4408  03:59:01.02–03:59:02.94  カレージがこれで終わりか。
H4550  03:59:01.36–03:59:03.12  ガレージがこれで終わりか。
C4409  03:59:03.02–03:59:03.82  これ詰めて終わりか。
H4551  03:59:03.20–03:59:04.56  これ詰めて終わりか。
H4552  03:59:05.36–03:59:07.12  オゲありがとうございます。
C4410  03:59:05.74–03:59:06.54  ありがとうございます。
C4411  03:59:06.86–03:59:07.90  ありがとうございます。
H4553  03:59:07.20–03:59:08.00  ありがとうございます。
C4412  03:59:08.46–03:59:08.54  はい。
H4554  03:59:08.88–03:59:11.84  はーい、もう4台ぐらい詰めちゃえばいいんだ。
C4413  03:59:09.81–03:59:11.66  あ、もう四台ぐらい詰めちゃえばいいんだ。
H4555  03:59:11.92–03:59:12.24  これ。
C4414  03:59:12.70–03:59:14.06  あとはどういう意図があるのか。
H4556  03:59:13.20–03:59:14.64  どういう意図があるのか。
C4415  03:59:18.38–03:59:19.90  ちょっと待って、走るの遅すぎて。
H4557  03:59:18.48–03:59:20.08  ちょっと待って、走んの遅すぎて
C4416  03:59:21.26–03:59:21.74  病院行こう。
H4558  03:59:21.36–03:59:22.08  病院行こう
C4417  03:59:25.74–03:59:26.38  やべえ、これ。
H4559  03:59:25.92–03:59:27.04  やべえこれ。
C4418  03:59:28.40–03:59:29.60  いやこいつで移動すればいいんだ
H4560  03:59:28.48–03:59:29.84  いや、こいつで移動すればいいんだ。
H4561  03:59:29.92–03:59:30.56  ここ。
C4419  03:59:33.52–03:59:34.80  うまっケツ振るの
H4562  03:59:33.85–03:59:35.45  うまケツ振るの。
C4420  03:59:37.28–03:59:39.52  これでうまっこれで多分終わりですお願いします。
H4563  03:59:37.45–03:59:38.49  これで馬。
H4564  03:59:38.57–03:59:39.37  これで多分終わりです。
H4565  03:59:39.45–03:59:40.09  お願いします。
C4421  03:59:39.92–03:59:40.24  はい。
H4566  03:59:40.17–03:59:40.73  はい。
C4422  03:59:40.72–03:59:41.20  ありがとうございます。
H4567  03:59:40.81–03:59:41.21  ありがとうございます。
H4568  03:59:41.29–03:59:41.93  これで終わりです。
C4423  03:59:41.60–03:59:42.88  よろしくお願いします。
H4569  03:59:42.41–03:59:43.61  よろしくお願いします。
H4570  03:59:44.09–03:59:44.97  お願いします。
C4424  03:59:44.72–03:59:45.12  お願いします。
C4425  03:59:45.28–03:59:51.20  多分これで詰め物終わりです全部はいペッパーさんトラック言うてトラック
H4571  03:59:45.37–03:59:46.97  多分これで詰め物終わりです。
H4572  03:59:47.05–03:59:47.69  全部。
H4573  03:59:47.85–03:59:48.09  はい。
H4574  03:59:48.41–03:59:49.45  金井さん入って15人
H4575  03:59:50.17–03:59:51.29  トラック言うてトラック
C4426  03:59:51.92–03:59:55.04  うんトラックを最後ここに置いても
H4576  03:59:51.93–03:59:55.53  うん、トラックを最後ここに置いても。
H4577  03:59:57.45–03:59:57.69  はい。
C4427  03:59:57.70–03:59:59.06  置いてもいいし、置かなくてもいいのこれ。
H4578  03:59:57.85–03:59:59.85  置いてもいいし、置かなくてもいいのこれ。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 04:00–04:10

[04:00](#t0400) · [04:01](#t0401) · [04:02](#t0402) · [04:03](#t0403) · [04:04](#t0404) · [04:05](#t0405) · [04:06](#t0406) · [04:07](#t0407) · [04:08](#t0408) · [04:09](#t0409)

#### T04:00

```text
C4428  04:00:00.42–04:00:04.26  あとトラックをここに横付けでこれラグいの早いわ
H4579  04:00:00.65–04:00:03.05  あとトラックをここに横付けで。
H4580  04:00:03.45–04:00:03.85  これラグ
H4581  04:00:04.73–04:00:05.05  に。
C4429  04:00:06.35–04:00:06.74  1
H4582  04:00:12.46–04:00:14.78  1個目、確かここが回収なはず。
C4430  04:00:12.58–04:00:14.26  個目確かここが回収なはず
C4431  04:00:15.38–04:00:15.78  ほんとに?
H4583  04:00:15.58–04:00:15.90  本当に
C4432  04:00:16.90–04:00:18.90  傭兵の皆さんの発注なんですけど
H4584  04:00:17.10–04:00:19.10  傭兵の皆さんのハチなんですけど、
H4585  04:00:19.90–04:00:25.10  なんかコロンさんが中で、それ以外の3人屋上行ってもらおうかと思ってるんで、
C4433  04:00:20.34–04:00:25.54  コロンさんが中でそれ以外の3人屋上行ってもらおうかと思ってるんでよろしくお願いします。
H4586  04:00:25.10–04:00:25.66  よろしくお願いします。
C4434  04:00:25.54–04:00:27.46  あとで詳細伝えますじゃあ
H4587  04:00:25.74–04:00:27.02  後で詳細伝えます。
H4588  04:00:27.34–04:00:27.42  じゃあ
C4435  04:00:28.56–04:00:30.56  いや、ワンチャン多分ないっぽいですね。
H4589  04:00:29.34–04:00:31.02  ワンチャン多分ないっぽいっすね。
C4436  04:00:30.96–04:00:34.00  だから、これじゃあもうこのままで。
H4590  04:00:31.18–04:00:34.30  だから、これじゃあもうこのままで。
C4437  04:00:34.96–04:00:36.32  多分ないかな。
H4591  04:00:35.22–04:00:36.58  多分ないかな。
C4438  04:00:36.48–04:00:36.72  はい。
H4592  04:00:36.66–04:00:37.22  はい。
C4439  04:00:37.20–04:00:39.36  じゃあ、あとここにトラック詰めれば終わりです。
H4593  04:00:37.30–04:00:39.46  じゃあ、あとここにトラック詰めれば終わりっす
C4440  04:00:40.00–04:00:40.24  はい。
C4441  04:00:40.80–04:00:43.12  ちょっと他の人の経験とか。
H4594  04:00:40.98–04:00:43.78  ちょっと他の人が入り口を塞げばいいってことですか?
C4442  04:00:44.00–04:00:45.84  入り口を塞ぐ感じですね。
H4595  04:00:44.18–04:00:46.26  入り口を塞ぐ感じですね。
C4443  04:00:46.48–04:00:48.16  あ、うちが見えないだけか、これじゃあに。
H4596  04:00:46.50–04:00:48.74  あ、うちが見えないだけか、これジャーニー。
C4444  04:00:52.39–04:00:53.84  なんかバグり散らかしてるな。
H4597  04:00:52.42–04:00:54.42  なんかバグり散らかしてるな。
```

#### T04:01

```text
C4445  04:01:00.92–04:01:01.56  ペッパーさん。
H4598  04:01:01.06–04:01:01.78  ペッパさん。
C4446  04:01:01.56–04:01:01.64  はい
C4447  04:01:04.36–04:01:04.68  はいはい。
H4599  04:01:04.58–04:01:05.14  はいはいはい
C4448  04:01:05.72–04:01:07.56  あの詰め物ありがとうございました。
H4600  04:01:06.34–04:01:07.94  詰め物ありがとうございました。
C4449  04:01:07.56–04:01:08.20  ありがとうございました。
C4450  04:01:08.44–04:01:09.24  そして。
H4601  04:01:08.66–04:01:09.46  そして、
C4451  04:01:10.20–04:01:13.08  あのこの各々の配置が。
H4602  04:01:10.26–04:01:13.14  あの、この各々の配置が
C4452  04:01:14.12–04:01:17.32  何するのかみたいなのって教えてもらえますか。
H4603  04:01:14.42–04:01:17.78  何するのかみたいなのって教えてもらえますか?
C4453  04:01:19.88–04:01:21.16  各々の配置ですか。
H4604  04:01:19.94–04:01:21.30  各々の配置ですか?
C4454  04:01:21.24–04:01:23.88  僕たち本当にポンコツに何やったらいいのかわかんなくて。
H4605  04:01:21.38–04:01:24.02  僕たち本当にポンコツに何やったらいいのかわかんなくて。
C4455  04:01:23.96–04:01:24.76  そうなんですよ。
H4606  04:01:24.18–04:01:24.66  そうなんですよ
C4456  04:01:27.72–04:01:30.36  かなえさんがこの配置にしてる糸を。
H4607  04:01:28.82–04:01:34.26  この配置にしてる意図を、あのペッパーさんだったら汲み取れんじゃないかっていう。
C4457  04:01:30.66–04:01:33.94  あのペッパーさんだったらくみ取れんじゃないかっていう
C4458  04:01:36.18–04:01:39.30  うちちょっとバグってるんで再起いてあいたたたたたた
H4608  04:01:36.36–04:01:38.20  うちちょっとバグってるんで、最近行って、
H4609  04:01:38.20–04:01:38.60  あーいた
C4459  04:01:45.94–04:01:49.14  すいませんちょっとGTAバグってるんで再起ってきますはい了
H4610  04:01:46.12–04:01:47.88  すいません、ちょっとgtaバグってるんで、
H4611  04:01:47.88–04:01:48.84  先行ってきます。
H4612  04:01:48.92–04:01:50.28  はい、了解です。
C4460  04:01:49.78–04:01:52.42  解ですいってらっしゃいえっと
H4613  04:01:50.36–04:01:50.92  はい、いらっしゃい
```

#### T04:02

```text
C4461  04:02:26.90–04:02:32.34  うちは昨日の配置記念しとくわみたいな金井さんが最後言ってたじゃん。
H4614  04:02:27.09–04:02:32.85  うちは昨日の配置駅弁しとくわみたいな金井さんが最後言ってたじゃん。
C4462  04:02:33.26–04:02:39.42  の時にその自分のとこの役回りはあの大体は分かっておきたいから、
H4615  04:02:33.54–04:02:37.22  の時に、その自分のとこの役回りは、あの、
H4616  04:02:37.86–04:02:43.54  大体は分かっておきたいから、配置と何すんのか大まかに教えてって言ったから、
C4463  04:02:39.42–04:02:43.26  配置と何すんのか大まかに教えてって言ったから。
C4464  04:02:43.26–04:02:44.78  まあ一応は知ってる。
H4617  04:02:43.54–04:02:45.30  まあ、一応は知ってる。
C4465  04:02:45.66–04:02:49.10  うちはガレージ前のあのパントのところで、
H4618  04:02:45.78–04:02:49.62  うちはガレージ前の、あのパントのところでもう
C4466  04:02:49.42–04:02:52.06  もうあそこでずっと弾打つ係。
H4619  04:02:49.86–04:02:52.66  あそこでずっと弾打つ係。
```

#### T04:03

```text
C4467  04:03:00.62–04:03:00.78  でも。
H4620  04:03:00.66–04:03:00.82  でも
C4468  04:03:08.72–04:03:13.44  まあ今日こうなったのは色々あるけど、なんか色々ある
H4621  04:03:08.97–04:03:13.53  まあ、今日こうなったのは色々あるけど、なんか色々ある
C4469  04:03:14.48–04:03:16.72  から全部仕方なくはないんだけど、
H4622  04:03:14.49–04:03:19.93  から、全部仕方なくはないんだけど、でもその色々を全てまとめて言うと、
C4470  04:03:17.12–04:03:22.00  でもその色々を全てまとめて言うと結構仕方ないになっちゃうんだよな。
H4623  04:03:19.93–04:03:25.53  結構仕方ないになっちゃうんだよな、その教えれる人が足りてなくて。
C4471  04:03:22.00–04:03:25.04  その教えれる人が足りてなくて、
C4472  04:03:28.80–04:03:30.00  うちのギャングって
H4624  04:03:29.05–04:03:30.41  うちのギャングって。
C4473  04:03:33.20–04:03:34.88  足りてなくてというか。
H4625  04:03:33.50–04:03:35.26  足りてなくてというか、
C4474  04:03:35.70–04:03:41.46  多分そのまあやったら結構もうGTAってさストグラとかめっちゃやってる
H4626  04:03:35.90–04:03:40.46  多分、その、ま、やったら結構もうgtaってさ、
H4627  04:03:40.46–04:03:43.82  ストグラとかめっちゃやってる人がどこの陣営にもいるじゃん。
C4475  04:03:41.62–04:03:43.22  人がどこの陣営にもいるじゃん。
C4476  04:03:44.02–04:03:47.70  で、その人たちが結構主体的に教えてくれてるんだけど
H4628  04:03:44.06–04:03:47.50  で、その人たちが結構主体的に教えてくれてるんだ
H4629  04:03:47.50–04:03:51.34  けど、そう、それが叶えさんぐらいしかいないから、
C4477  04:03:47.94–04:03:51.06  それがかなえさんぐらいしかいないから
H4630  04:03:51.98–04:03:54.78  そう、どうしてもしわ寄せが行っちゃうんだよね。
C4478  04:03:52.10–04:03:54.34  どうしてもしわ寄せがいっちゃうんだよね。
```

#### T04:04

```text
C4479  04:04:07.12–04:04:09.76  そうなんかそうなんよな
H4631  04:04:07.46–04:04:08.66  そうなんか
H4632  04:04:09.30–04:04:10.34  そうなんよな。
C4480  04:04:10.88–04:04:11.60  バグ直ったわ
H4633  04:04:10.98–04:04:12.18  うまく治ったわ。
C4481  04:04:29.99–04:04:31.60  これ野瀬
H4634  04:04:30.63–04:04:33.83  野瀬さんとネルさんって今パシフィック
C4482  04:04:32.72–04:04:33.04  さん
C4483  04:04:34.72–04:04:35.84  トラック探しに行く系?
H4635  04:04:34.79–04:04:35.99  さんトラック探しに行く系
C4484  04:04:36.96–04:04:39.04  あっ違う今ねバグってて再起動いてた
H4636  04:04:37.35–04:04:39.35  違う、今ね、バグってて再起動言ってた。
C4485  04:04:40.24–04:04:41.52  今みんなトラック探しに行ってるの?
H4637  04:04:40.31–04:04:41.75  今みんなトラック探しに行ってんの?
C4486  04:04:42.24–04:04:46.24  あの中組以外はトラック探しに行ってるあっオッケーこれ中組は?
H4638  04:04:42.39–04:04:44.95  あの、中組以外はトラック探しに行ってる。
H4639  04:04:45.03–04:04:46.39  あ、これ中組は?
H4640  04:04:46.47–04:04:48.31  うん中組は今ペッパーさんの
C4487  04:04:47.12–04:04:48.31  中組は今ペッパーさんの
C4488  04:04:49.92–04:04:53.12  話を聞いてるオッケー中にいるのかじゃあ
H4641  04:04:50.07–04:04:51.35  話を聞いてる。
H4642  04:04:51.43–04:04:51.67  ok
H4643  04:04:52.39–04:04:53.75  中にいるのかじゃあ。
C4489  04:04:55.04–04:04:55.36  えっと
C4490  04:04:56.73–04:05:00.88  まあほんとに違うあのジャンプジャンプあのスライディングじゃなくて
H4644  04:04:58.15–04:04:59.99  違う、あの、あの、ジャンプ、ジャンプ、あの、
H4645  04:04:59.99–04:05:00.95  スライディングじゃなくて。
```

#### T04:05

```text
C4491  04:05:01.04–04:05:04.48  パルクルとさスライディング同じボタンに入っててさ
H4646  04:05:01.35–04:05:04.55  パルクルとさ、スライディング同じボタンに入っててさ
C4492  04:05:05.28–04:05:09.92  あっそうなのすいませんさっきから帰ってきました今中の説明ですよねじゃあパルクル
H4647  04:05:05.35–04:05:06.39  あそうなの?
H4648  04:05:06.47–04:05:07.91  すいません、さっきから帰ってきました。
H4649  04:05:07.99–04:05:09.19  今中の説明ですよね。
H4650  04:05:09.35–04:05:10.87  じゃあパルパルガレージ
C4493  04:05:10.40–04:05:14.32  ガレージはまだじゃあラムチは下かなコロンさん上いけます?
H4651  04:05:11.51–04:05:13.27  あのラムチは下かな。
H4652  04:05:13.35–04:05:14.63  コロンさん、上行けます?
H4653  04:05:14.87–04:05:16.15  はい、了解です。
C4494  04:05:17.84–04:05:24.32  で上の仕事はえっとまあ中の正面突破された時もそうなんですけどガレージから
H4654  04:05:18.07–04:05:23.59  で、上の仕事は、えっと、まあ、中の正面突破された時もそうなんですけど、
H4655  04:05:23.59–04:05:26.55  ガレージから相手が入ってきた時も見えるんすよ、
C4495  04:05:24.72–04:05:29.92  相手が入ってきた時も見えるんですよギリギリ頭頭1個ぐらい頭いや胸ぐらいから
H4656  04:05:26.55–04:05:29.99  ギリギリ頭1個ぐらい、頭、いや、胸ぐらいから。
C4496  04:05:30.88–04:05:33.44  なんでそこも両方打てるみたいな感じですねここは
H4657  04:05:31.03–04:05:33.27  なんでそこも両方打てるみたいな感じですね、
H4658  04:05:33.27–04:05:34.07  ここは。
C4497  04:05:34.00–04:05:39.12  トラック探す人誰か隣乗れたりするちょっと遠くに探しに行きたいあ間違えた
H4659  04:05:34.23–04:05:36.79  トラック探す人、誰か隣乗れたりする?
H4660  04:05:36.87–04:05:38.47  ちょっと遠くに探しに行きたい。
H4661  04:05:38.87–04:05:39.51  間違えたはい
C4498  04:05:39.28–04:05:40.24  移動するってなったら
C4499  04:05:41.36–04:05:43.20  一応同じことしてますね
C4500  04:05:44.08–04:05:49.92  上は上は多分基本移動しないですここ一番コロンさん、
H4662  04:05:44.23–04:05:47.03  上は、上は多分基本移動しないです。
H4663  04:05:47.11–04:05:48.87  ここ1うん、ここ一番
C4501  04:05:49.92–04:05:53.76  すみません、サウさんとチェンジで屋上行ってもらうんで、
H4664  04:05:50.79–04:05:54.15  すいません、タウさんとチェンジで屋上行ってもらうんで、
C4502  04:05:54.16–04:05:55.84  ちょっと説明聞いてもらって申し訳ないんですけど、
H4665  04:05:54.31–04:05:55.99  ちょっと説明聞く途中申し訳ないんですけど、
C4503  04:05:55.84–04:05:56.88  チェンジでお願いします。
H4666  04:05:56.07–04:05:56.87  チェンジでお願いします
C4504  04:05:57.44–04:06:01.12  ってことで、たぶん今来てる予選で、たぶん僕の役割今終わりました。
H4667  04:05:57.51–04:05:58.15  ってことで。
H4668  04:05:58.97–04:06:01.29  一人路線で、多分僕の役割今終わりました
```

#### T04:06

```text
C4505  04:06:06.56–04:06:07.12  了解しました。
H4669  04:06:06.73–04:06:07.45  了解しました
C4506  04:06:08.88–04:06:09.68  地下じゃない金庫。
H4670  04:06:09.05–04:06:10.01  しかじゃない金庫。
C4507  04:06:09.92–04:06:13.92  やばい、でも、のんちゃんが、のんちゃんがパルクールできるか問題もある。
H4671  04:06:10.09–04:06:14.57  やばい、でものんちゃんが、のんちゃんがパルクールできるか問題もある。
C4508  04:06:15.92–04:06:17.60  僕もこっちのタイプはあんまやったことない。
C4509  04:06:19.96–04:06:20.76  ああここに
H4672  04:06:20.17–04:06:21.45  ああ、ここに、
C4510  04:06:22.04–04:06:23.08  ここに乗るんだ
H4673  04:06:22.25–04:06:23.29  ここに乗るんだ
H4674  04:06:24.25–04:06:25.29  てか、乗れんだ。
C4511  04:06:24.28–04:06:25.00  てか乗れんだ
C4512  04:06:27.64–04:06:28.36  のんちゃん?
H4675  04:06:27.85–04:06:28.73  のんちゃん。
C4513  04:06:29.40–04:06:31.48  はいいるよパルクールできる?
H4676  04:06:29.65–04:06:30.45  はい、いるよ。
H4677  04:06:31.01–04:06:32.21  パルクールできる?
C4514  04:06:34.28–04:06:35.24  キャラコン得意?
H4678  04:06:34.45–04:06:35.33  キャラコン得意?
C4515  04:06:35.24–04:06:36.20  キャラコン得意?
H4679  04:06:35.49–04:06:36.37  キャラコン得意?
C4516  04:06:37.48–04:06:37.88  のんちゃん
C4517  04:06:38.92–04:06:39.24  これから
C4518  04:06:41.24–04:06:46.52  これ貨物船どっかのギャングやるかもしれんが気をつけてパルクールできる?
H4680  04:06:41.41–04:06:44.61  これ貨物船どっかのギャングやるかもしれんから気をつけて。
C4519  04:06:47.00–04:06:48.60  あってかトラック探してる人
H4681  04:06:47.89–04:06:49.17  トラック探してる人。
C4520  04:06:53.20–04:06:54.56  ああパワーパワーパワー
H4682  04:06:53.65–04:06:54.53  パワーパーパー
C4521  04:06:55.60–04:06:56.72  すごっこれで
H4683  04:06:55.81–04:06:56.93  すごこれで
C4522  04:06:57.92–04:07:01.44  ああもうそこ降りないですずっとえっこれNPCじゃない?
H4684  04:06:58.25–04:06:59.85  あ、もうそこ降りないです、ずっと。
H4685  04:06:59.93–04:07:01.85  え、これnpcじゃない?
```

#### T04:07

```text
C4523  04:07:01.84–04:07:06.24  誰こいつNPCに引かれて死んだじゃあ湧くときゃんでこの中で
H4686  04:07:02.01–04:07:02.73  誰こいつ?
H4687  04:07:02.97–04:07:06.81  npcに引っかかって死んだじゃ湧く時あんねこん中で。
C4524  04:07:07.52–04:07:10.00  ああでああもう全然一回いや試してもいい、
H4688  04:07:07.69–04:07:10.25  あ、で、あ、もう全然、1回いや、試し試してもいい、
C4525  04:07:10.00–04:07:12.88  試してもいいかもパルクの練習ではい
H4689  04:07:10.25–04:07:10.97  試してもいいかも。
H4690  04:07:11.05–04:07:12.41  バルクの練習で。
H4691  04:07:12.73–04:07:13.37  はい。
C4526  04:07:15.36–04:07:16.00  どこ?
H4692  04:07:15.53–04:07:16.57  どこどこ?
C4527  04:07:16.72–04:07:17.12  どこ?
H4693  04:07:16.89–04:07:18.01  どこいうのは?
C4528  04:07:17.12–04:07:17.44  っていうのは
C4529  04:07:19.28–04:07:20.32  一回降りていいっすよ
H4694  04:07:19.29–04:07:20.41  1回降りていいですよ
C4530  04:07:23.98–04:07:24.70  これか、これ、これ、
H4695  04:07:24.09–04:07:25.93  これかバルクールあそう。
H4696  04:07:26.01–04:07:26.57  できた?
H4697  04:07:27.50–04:07:28.54  うん、できた
C4531  04:07:29.02–04:07:29.66  これ、これ、
H4698  04:07:29.18–04:07:30.38  これ登れる?
C4532  04:07:30.86–04:07:31.02  これ、
H4699  04:07:31.90–04:07:33.18  のんちゃん登れる?
C4533  04:07:32.38–04:07:32.45  これ、
C4534  04:07:35.82–04:07:36.06  これ、
H4700  04:07:36.14–04:07:38.14  ちょっと待ってね、ちょっと待ってマイクこれさ、
C4535  04:07:37.34–04:07:39.98  これさ、黄色が傭兵だよね、たぶん。
H4701  04:07:38.46–04:07:40.46  黄色が傭兵だよね、多分。
C4536  04:07:40.94–04:07:44.86  えっと、えっ、えっ、任せるんだけど、中の守り方は。
H4702  04:07:41.02–04:07:41.90  えっと、
H4703  04:07:43.42–04:07:45.50  任せるんだけど、中の守り方は。
C4537  04:07:47.02–04:07:50.86  正面入り口2枚で、ガレージ2枚って配置っぽいのね。
H4704  04:07:47.26–04:07:51.34  正面入り口2枚でガレージ2枚って配置っぽいのね。
H4705  04:07:51.58–04:07:53.74  で、だから風神雷神でもいいし、
C4538  04:07:51.74–04:07:53.34  だから、風神雷神でもいいし。
C4539  04:07:54.56–04:07:57.44  その中でもいいんだけど、風神雷神がいいかやっぱ。
H4706  04:07:54.70–04:07:57.90  その中でもいいんだけど、風神雷神がいいかやっぱ。
C4540  04:07:58.00–04:08:00.08  いや、こっちいらない、こっちあんま強くないから。
H4707  04:07:58.70–04:08:00.22  こっちいらない、こっちあんま強くないから。
```

#### T04:08

```text
C4541  04:08:00.08–04:08:02.88  ああ、こっちだけか、こっち一人置いて、あともう一人そっちか。
H4708  04:08:00.30–04:08:03.98  あ、こっちだけか、こっち1人置いて、あともうちょいそっちかないってことで、
C4542  04:08:03.68–04:08:05.52  で、正面に置いて。
H4709  04:08:04.06–04:08:04.14  正
H4710  04:08:04.78–04:08:05.98  面に置いて、
C4543  04:08:06.64–04:08:08.72  で、ガレージ側ツー。
H4711  04:08:06.78–04:08:08.86  で、ガレージ側2
C4544  04:08:08.72–04:08:09.52  ありがとう。
C4545  04:08:09.68–04:08:11.28  ああ、で、そしたら。
H4712  04:08:10.62–04:08:11.26  そしたら
C4546  04:08:12.48–04:08:14.80  ラムチここ登れないって言ってた。
H4713  04:08:12.62–04:08:14.14  ラムチここ登れないって言ってた。
C4547  04:08:15.44–04:08:16.64  確かに緑ね。
H4714  04:08:16.62–04:08:20.30  パルクール単体のキーが設定されてないって言ってたから、
C4548  04:08:16.64–04:08:19.84  パルクール単体のキーが設定されてないって言ってたから。
C4549  04:08:20.32–04:08:23.04  正面は割と打ち合いできる人を置いた方がいい。
H4715  04:08:20.46–04:08:23.58  正面は割と打ち合いできる人を置いた方がいい。
C4550  04:08:23.68–04:08:24.40  体力減った。
H4716  04:08:23.82–04:08:25.10  体力減ったなるほどなるほど
C4551  04:08:24.40–04:08:25.04  なるほど、なるほど。
C4552  04:08:25.68–04:08:26.08  だから。
C4553  04:08:27.24–04:08:28.92  飲む余裕あんまない気はする。
H4717  04:08:27.56–04:08:29.00  飲む余裕あんまない気がする。
C4554  04:08:29.32–04:08:30.76  ラムチ正面の、はいはいはいはい。
H4718  04:08:29.48–04:08:31.56  ラムチ正面の、はいはいはいはいちょっと
C4555  04:08:31.32–04:08:33.64  ちょっとあの、人チェンジかもなんか。
H4719  04:08:33.00–04:08:33.96  チェンジかもなんか
C4556  04:08:34.92–04:08:36.36  えっと、どこがチェンジしたの?
H4720  04:08:35.56–04:08:37.48  どこがチェンジし、ちょっと待って、ちょっと待ってね
C4557  04:08:36.36–04:08:37.40  ちょっと待って、ちょっと待ってね。
C4558  04:08:38.20–04:08:40.68  えっとね、俺ね、パルクール、パルクールの設定、
H4721  04:08:38.20–04:08:40.76  えっとね、俺ね、パルクールパルクールの設定
C4559  04:08:41.32–04:08:43.24  あの、設定の方法を送りますわ。
H4722  04:08:41.80–04:08:44.12  設定の方法を送りますわ、ちょっと待ってくださいね。
C4560  04:08:43.24–04:08:43.88  ちょっと待ってくださいね。
C4561  04:08:45.72–04:08:49.48  えっと、パルクール継続って出てきたら、パルクールってことなんだよね。
H4723  04:08:47.00–04:08:49.48  パルクール継続って出てきたらパルクールってことなんだよね
C4562  04:08:50.20–04:08:52.76  そしたら、カノンさんをここに任
H4724  04:08:50.28–04:08:53.64  そしたら、カノンさんをここに任せて大丈夫?
C4563  04:08:55.48–04:08:56.52  せて大丈夫?
C4564  04:08:56.52–04:08:56.84  えっと、
H4725  04:08:56.60–04:09:01.00  えっと、でもこれ多分これ見る感じ、
C4565  04:08:57.96–04:09:00.70  でも、これ多分、これ見る感じ、
```

#### T04:09

```text
C4566  04:09:01.82–04:09:08.54  ハテナが1個赤である、赤のところで、かなえさんの名前がないから、
H4726  04:09:01.96–04:09:06.92  はてなが1個赤である赤のところで、かえさんの
H4727  04:09:07.56–04:09:10.52  名前がないから、多分傭兵の人次第
C4567  04:09:08.85–04:09:11.26  たぶん傭兵の人しだい。
C4568  04:09:11.26–04:09:11.82  フレックス、
H4728  04:09:11.32–04:09:11.96  フレックス
C4569  04:09:12.94–04:09:13.90  左のフレックス。
H4729  04:09:13.08–04:09:14.36  左のフレックス。
C4570  04:09:14.38–04:09:15.26  左のフレックス?
H4730  04:09:14.52–04:09:17.72  左のフレックスだったら、えっと、23と
C4571  04:09:15.26–04:09:21.58  だったら、えっと、2、3と、はしご下に傭兵の方かな?
H4731  04:09:18.68–04:09:20.12  梯子下に
H4732  04:09:20.76–04:09:23.56  傭兵の方かな、多分この今24の
C4572  04:09:21.74–04:09:25.98  たぶん、この今、2、4のエニさんって方も今いないんで、
H4733  04:09:24.20–04:09:26.12  エニさんって方も今いないんで。
H4734  04:09:26.81–04:09:30.01  ああ屋上2324はしご下入ってもらうんだよね、
C4573  04:09:27.18–04:09:29.74  屋上2、3、2、4、はしご下入ってもらうんだよね、
C4574  04:09:29.74–04:09:30.14  傭兵。
H4735  04:09:30.01–04:09:30.65  傭兵。
C4575  04:09:30.62–04:09:31.50  あー、なるほど。
H4736  04:09:30.73–04:09:32.01  ああ、なるほど。
H4737  04:09:32.25–04:09:36.01  で、正面はるちゃんもいないから、正面もう1人追加。
C4576  04:09:32.28–04:09:38.36  正面はるちゃんもいないから正面もう一人追加確かにそうかあなるほど
H4738  04:09:36.17–04:09:37.45  確かに、そうか。
H4739  04:09:37.53–04:09:38.33  ああ、なる
H4740  04:09:38.33–04:09:38.89  ほど。
C4577  04:09:39.96–04:09:44.20  来ないのあれかアイテムルームしちゃおうかなうんかけてるってことかじゃあ
H4741  04:09:40.01–04:09:41.13  来ないあれか。
H4742  04:09:41.29–04:09:42.89  アイテムルームしちゃおうかな。
H4743  04:09:42.97–04:09:43.29  うん。
H4744  04:09:43.37–04:09:44.09  かけてるってことか。
H4745  04:09:44.17–04:09:44.25  じゃあ
C4578  04:09:45.24–04:09:49.96  そうなんですよねあっなるほど4人傭兵来てもらってて今
H4746  04:09:45.61–04:09:46.49  そうなんすよね。
H4747  04:09:46.57–04:09:50.57  あ、なるほど4人傭兵来てもらってて、今。
C4579  04:09:51.08–04:09:51.40  うん
H4748  04:09:51.21–04:09:51.93  うん。
C4580  04:09:53.08–04:10:00.92  じゃあ4人傭兵だったらじゃあ1人柴原さんのところを傭兵に
H4749  04:09:53.21–04:09:53.53  じゃあ
H4750  04:09:54.65–04:09:56.97  4人4兵だったら、じゃ1人
H4751  04:09:58.68–04:10:03.16  柴原さんところを傭兵に誰か入ってもらって、
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 04:10–04:20

[04:10](#t0410) · [04:11](#t0411) · [04:12](#t0412) · [04:13](#t0413) · [04:14](#t0414) · [04:15](#t0415) · [04:16](#t0416) · [04:17](#t0417) · [04:18](#t0418) · [04:19](#t0419)

#### T04:10

```text
C4581  04:10:01.24–04:10:03.00  誰か入ってもらって
C4582  04:10:04.12–04:10:06.20  でかなえさんは帰ってくるんですよねうん
H4752  04:10:04.12–04:10:05.88  で、金井さん帰ってくるんですよね。
H4753  04:10:06.20–04:10:07.16  そううん
C4583  04:10:07.96–04:10:14.36  じゃあ正面こうラムチが守って傭兵の方誰かが上乗ってもらって
H4754  04:10:08.12–04:10:09.16  じゃあ正面
H4755  04:10:09.80–04:10:14.68  ラムチが守って、傭兵の方誰かが上乗ってもらって、
C4584  04:10:14.92–04:10:21.16  でいきますかいったん正面はそれがいいと思いますで他の傭兵の方はえっと屋上では
H4756  04:10:15.00–04:10:15.72  で行きますか?
H4757  04:10:15.80–04:10:16.76  一旦正面は。
H4758  04:10:16.84–04:10:18.04  それがいいと思います。
H4759  04:10:18.36–04:10:21.64  で、他の傭兵の方は、えっと、屋上で、
C4585  04:10:22.28–04:10:26.04  い屋上の方配置ライ君そこは何かいろいろ
H4760  04:10:22.44–04:10:22.60  はい
H4761  04:10:23.24–04:10:26.12  屋上の方配置、ライ、ライ君、そのそこはなんか色々。
C4586  04:10:26.68–04:10:32.20  ちょっと登れる人でお願いしますパルクールで登れる人お願いしますここすいません
H4762  04:10:27.41–04:10:31.49  はい、登れる人でお願いします、パルクールで登れる人お願いします、
H4763  04:10:31.49–04:10:32.77  ここ、すいません。
C4587  04:10:33.08–04:10:37.56  行ける人いますか傭兵の方で登れる人どこから登るんですか?
H4764  04:10:33.25–04:10:35.33  行ける人いますか、傭兵の方で。
H4765  04:10:35.41–04:10:36.13  登れる人
H4766  04:10:36.77–04:10:38.21  から登れるんですか、ここは。
C4588  04:10:38.18–04:10:41.54  あの今ラムチがいるとこあそうここからここから
H4767  04:10:38.29–04:10:39.97  あの、今ラムチがいるとこ。
H4768  04:10:40.05–04:10:41.73  あ、そう、ここから、ここから
C4589  04:10:42.02–04:10:45.86  ジャンプジャンプ乗って走りながらすぐパルクール開
H4769  04:10:42.69–04:10:43.89  ジャンプでラムチはもう
H4770  04:10:44.61–04:10:46.61  走りながらすぐパルクール設定ができて
C4590  04:10:46.66–04:10:50.34  始してあっそうそうそうそうあっオッケー
H4771  04:10:49.57–04:10:49.81  オッケー
H4772  04:10:50.45–04:10:51.73  乗れる乗れる?
C4591  04:10:51.86–04:10:56.02  オッケーじゃあサウさんでいいんじゃないですかサウさんでお願いします
H4773  04:10:51.89–04:10:53.89  オッケー、オッケーじゃあいいんじゃないですか?
H4774  04:10:54.13–04:10:56.29  33でお願いします。
C4592  04:10:57.06–04:10:59.46  でそこあのすべてが丸く収まった
H4775  04:10:57.38–04:10:59.54  で、そこ、あの、全てが丸く収まった
```

#### T04:11

```text
C4593  04:11:00.98–04:11:07.46  はいでで続き説明しますねでえっとじゃあラムチはここで
H4776  04:11:01.14–04:11:04.34  はいで、で、えっと、続き説明しますね。
H4777  04:11:04.42–04:11:06.66  で、えっと、じゃあラムチは
H4778  04:11:07.30–04:11:07.70  ここで
C4594  04:11:08.90–04:11:14.22  ここで見てほしいんだけど本当にありません夜だから通ってないんじゃないかな。
H4779  04:11:09.06–04:11:10.82  ここで見てほしいんだけど、
H4780  04:11:11.78–04:11:12.42  帰ってくるの。
H4781  04:11:12.66–04:11:14.50  夜だから通ってないんじゃないかな。
C4595  04:11:14.38–04:11:20.14  ここで見て、まあ結構戦う感じで、でやばくなったらどんどんこっち側に下がってOK。
H4782  04:11:14.58–04:11:18.82  ここで見て、ま、結構戦う感じで、で、やばくなったらどんどんこっ、
H4783  04:11:18.90–04:11:20.42  こっち側に下がってオッケー。
H4784  04:11:20.50–04:11:20.66  ここ
C4596  04:11:20.62–04:11:21.18  はいはいはい。
C4597  04:11:21.26–04:11:23.26  なるとここ上と下2段になるから、多分。
H4785  04:11:21.38–04:11:23.54  になると、ここ上と下2段になるから、多分。
C4598  04:11:23.26–04:11:23.42  うん。
C4599  04:11:24.70–04:11:25.02  うん。
H4786  04:11:25.14–04:11:26.34  どんどん戦う感じ。
C4600  04:11:25.26–04:11:25.74  うん。
C4601  04:11:26.07–04:11:26.54  うん。
C4602  04:11:27.42–04:11:28.62  強く2段なの。
C4603  04:11:29.18–04:11:31.58  ここの覚えておいてほしいのは、ここのガラス?
H4787  04:11:29.33–04:11:31.65  ここの覚えておいて欲しいのは、ここのガラス
C4604  04:11:31.90–04:11:33.26  これ、これ抜けないから。
H4788  04:11:32.69–04:11:33.81  これ抜けないから、絶対に
C4605  04:11:34.38–04:11:35.82  あ、へぇー。
C4606  04:11:35.82–04:11:37.82  抜けないから、別に無理に最初から。
H4789  04:11:35.97–04:11:37.81  抜けないから、別に無理に最初から
C4607  04:11:38.94–04:11:42.78  今、なんかこの辺でこうどんどんガラスうまく使いながらこう見る感じ。
H4790  04:11:39.09–04:11:42.37  今行きますこの辺で、こう、どんどんガラスうまく使いながら、
H4791  04:11:42.37–04:11:43.17  こう見る感じ。
C4608  04:11:43.34–04:11:43.98  はいはいはい。
H4792  04:11:43.49–04:11:44.37  はいはいはい。
C4609  04:11:44.30–04:11:44.54  うん。
H4793  04:11:44.45–04:11:44.85  うん
C4610  04:11:45.96–04:11:48.52  でいいかな一旦了解
H4794  04:11:45.97–04:11:47.97  でいいかな、一旦。
H4795  04:11:48.29–04:11:49.01  了解。
C4611  04:11:49.56–04:11:54.44  で一旦正面これでさやさんはこれ上から入ってくるの見てもらう感じで乗れたら
H4796  04:11:49.65–04:11:54.21  で、一旦正面これで、ささんはこれ上から入ってくるの見てもらう感じで、
H4797  04:11:54.21–04:11:54.77  乗れたら
C4612  04:11:55.88–04:12:00.52  でえっとガレージのノーセットグレ定点は?
H4798  04:11:55.89–04:11:57.81  で、えっと、ガレージの
H4799  04:11:58.67–04:12:00.99  のせるとグレテーテンは?
```

#### T04:12

```text
C4613  04:12:00.92–04:12:04.84  グレ定点ここあるんだけどうわどうしようかなここだよね
H4800  04:12:01.15–04:12:04.19  グレテーテンここあるんだけど、どうしよっかな。
H4801  04:12:04.27–04:12:06.51  ここだよね、こ、ここでしょ?
C4614  04:12:05.80–04:12:10.04  ここでしょただこれ9で張り付いて投げないと
H4802  04:12:07.39–04:12:10.19  ごめん、ただこれ9で張り付いて投げないと
C4615  04:12:11.00–04:12:14.68  投げんのきついからあっそうなんだうん
H4803  04:12:11.15–04:12:12.59  投げるのきついから。
H4804  04:12:12.91–04:12:14.11  あ、そうなんだ。
H4805  04:12:14.43–04:12:14.83  うん
C4616  04:12:16.78–04:12:18.38  しゃがまないといけないってこと?
H4806  04:12:17.07–04:12:18.75  しゃがまないといけないってこと?
C4617  04:12:18.78–04:12:20.62  いや、しゃがまなくてもここに9で貼り付ける。
H4807  04:12:18.83–04:12:20.75  いや、しゃがまなくてもここに9で貼り付ける。
C4618  04:12:20.62–04:12:21.82  こいつガッツやばい、マジで。
H4808  04:12:21.39–04:12:22.19  やばいマジで。
H4809  04:12:22.27–04:12:24.35  うんプリッツさん、ワンチャンジーム行ける。
C4619  04:12:22.54–04:12:24.22  これ、プリッツさん、ワンチャン10向けない。
C4620  04:12:24.22–04:12:25.34  しゃがまなくてもいい?
H4810  04:12:24.51–04:12:25.71  しゃがまなくてもいい。
C4621  04:12:25.74–04:12:26.54  しゃがまなくていい。
H4811  04:12:25.95–04:12:27.87  しゃがまなくていいで、グレ持って
C4622  04:12:27.26–04:12:28.46  で、グレ持って、
H4812  04:12:28.39–04:12:28.95  で、
C4623  04:12:29.50–04:12:31.90  あの、えっと、
H4813  04:12:29.75–04:12:32.15  あの、えっと、
C4624  04:12:33.34–04:12:37.82  この奥から持ってくるところ、この電気の下の右のブロック、
H4814  04:12:33.43–04:12:33.59  この
H4815  04:12:34.47–04:12:38.07  合わせてるところ、この電気の下の右のブロック、
C4625  04:12:37.98–04:12:40.86  右の四角い長方形型のブロックがあるんだけど、
H4816  04:12:38.07–04:12:41.35  右の四角い長方形型のブロックがあるんだけど、
C4626  04:12:41.18–04:12:41.58  長い
H4817  04:12:41.51–04:12:41.59  はい
C4627  04:12:42.62–04:12:46.78  の上側なんだけど、これ、多分投げるときにずれるから。
H4818  04:12:42.71–04:12:44.47  の上側なんだけど、これ
H4819  04:12:45.75–04:12:46.79  投げる時にずれるから
C4628  04:12:48.50–04:12:49.14  えっと、下
H4820  04:12:50.63–04:12:54.07  上にずれちゃうから、下側の方のリンで合わせて
C4629  04:12:51.86–04:12:53.78  側の方のラインで合わせて
C4630  04:12:55.30–04:12:56.02  投げれば
H4821  04:12:55.51–04:12:55.99  投げれば
C4631  04:12:57.86–04:13:00.26  うまく入るけど、ただ難しかったら別に
H4822  04:12:58.17–04:13:03.21  うまく入るけど、ただ難しかったら別に無理ですよねそもそもここ10で打つの強いから、
```

#### T04:13

```text
C4632  04:13:01.30–04:13:03.54  そもそもここ銃で撃つの強いから左壁で
H4823  04:13:03.21–04:13:03.85  左壁で
C4633  04:13:04.34–04:13:08.82  無理に銃のグレのこと考えずに普通に銃で戦って大丈夫銃でも
H4824  04:13:04.49–04:13:05.05  無理に10
H4825  04:13:06.01–04:13:08.57  のこと考えずに、普通に10で戦って大丈夫。
H4826  04:13:08.65–04:13:09.05  10で
C4634  04:13:10.34–04:13:14.58  うやりきるフィーリンググレやめた方がいいミスるフィーリングフィーリンググレは絶対や
H4827  04:13:10.49–04:13:11.29  もうやりきるがいい。
H4828  04:13:11.45–04:13:13.21  フィーリンググレやめた方がいいミスる。
H4829  04:13:13.29–04:13:15.29  フィーリング、フィーリングぐらいは絶対やめた方がいい。
C4635  04:13:14.58–04:13:16.34  めた方がいいああオッケーオッケーうん
H4830  04:13:15.37–04:13:16.17  ああ、オッケー、オッケー。
H4831  04:13:16.25–04:13:16.57  うん。
C4636  04:13:16.58–04:13:20.26  フィーリンググレ投げるぐらいだったら銃の方がオッケーいいと思う
H4832  04:13:16.65–04:13:18.89  フィーリンググレ投げるぐらいだったら、10の方がオッケー。
H4833  04:13:19.05–04:13:19.29  いいと。
H4834  04:13:19.37–04:13:20.09  了解。
H4835  04:13:20.17–04:13:22.49  うんで、ガレージ
C4637  04:13:21.46–04:13:22.84  でガレージ側は
H4836  04:13:22.49–04:13:23.61  側は、はい
C4638  04:13:24.76–04:13:26.60  これは結構仕事があって
H4837  04:13:24.89–04:13:26.81  これは結構仕事があって。
C4639  04:13:28.20–04:13:32.77  これ警察がもしガレージ側来るってなったらグレーで投げてきてどんどんバンバンバンバン
H4838  04:13:28.37–04:13:30.85  これ、警察がもしガレージ側来るってなったら、
H4839  04:13:30.85–04:13:33.25  グレーで投げて、どんどんバンバンバンバンバンって、
C4640  04:13:32.77–04:13:37.24  バンってこれ廊下のやつが誘爆するんですようんうんうんうんってなったら
H4840  04:13:33.25–04:13:34.85  これ廊下のやつが誘爆するんですよ。
H4841  04:13:35.17–04:13:40.37  うんうんうんうんってなったら、もしドアがこれでこっち側向いた
C4641  04:13:37.72–04:13:43.96  もしドアがこれでこっち側向いたらちゃんとドアを打ち返して
H4842  04:13:40.37–04:13:41.73  ら、ちゃんとドアを
H4843  04:13:42.69–04:13:43.97  あの打ち返して
C4642  04:13:45.48–04:13:49.16  奥に開いてもいいんでこうなる可能性があるんですよ誘爆で
H4844  04:13:45.65–04:13:48.77  奥に、奥に、奥に開いてもいいんで、こうなる可能性があるんですよ、
H4845  04:13:48.85–04:13:49.81  誘爆で。
H4846  04:13:51.17–04:13:52.85  今、今見えてないもん。
C4643  04:13:51.96–04:13:55.64  今見えてないもん多分見えてない多分ドアがずれてるああオッケーオッケードアずれてるな
H4847  04:13:52.93–04:13:54.45  多分見えてないと思う。
H4848  04:13:54.53–04:13:55.81  ああオッケー、どっずれてるな。
C4644  04:13:56.96–04:14:01.84  これてかこれワンチャン2個あんだったら1個目ゴーカートにして
H4849  04:13:57.14–04:13:59.86  これてか、これワンチャンこう2個あんだったら、
```

#### T04:14

```text
H4850  04:14:00.18–04:14:02.02  1個目ゴーカートにして、
C4645  04:14:03.60–04:14:07.36  1個目ゴーカートにしてでゴーカート爆発したらどうせずれるから
H4851  04:14:03.78–04:14:07.86  1個目ゴーカートにして、で、ゴーカート爆発したらどうせずれるから、
C4646  04:14:08.56–04:14:10.24  ずれたところ埋めるでもいいかも
H4852  04:14:08.82–04:14:10.82  ずれたところ埋めるでもいいかも。
C4647  04:14:16.80–04:14:18.56  2人の立ち位置ってここ?
H4853  04:14:16.90–04:14:19.06  2人の立ち位置ってここ?
C4648  04:14:19.04–04:14:22.80  うんうちが多分左側かなこっち側
H4854  04:14:19.22–04:14:20.02  うん、うち
H4855  04:14:20.66–04:14:23.06  が多分左側かな、こっち側
C4649  04:14:24.00–04:14:25.04  でラメちゃん逆側かな
H4856  04:14:24.58–04:14:24.66  が
H4857  04:14:25.54–04:14:27.54  シャウトでさ、喋ってみて。
C4650  04:14:28.00–04:14:28.80  はいはいはいああ
H4858  04:14:28.13–04:14:29.17  はい、はい、はい、あーあ
C4651  04:14:30.16–04:14:30.80  あああ
H4859  04:14:30.61–04:14:30.77  ー
C4652  04:14:32.30–04:14:32.94  こんぐらい
H4860  04:14:32.53–04:14:32.85  こんぐらい
C4653  04:14:35.18–04:14:37.58  めっちゃ余裕で聞こえるわ余裕で聞こえる?
H4861  04:14:35.41–04:14:36.85  めっちゃ余裕で聞こえるわ。
H4862  04:14:36.93–04:14:38.13  あ、で聞こえる?
C4654  04:14:38.06–04:14:38.46  うん
H4863  04:14:38.29–04:14:39.01  うん。
C4655  04:14:41.82–04:14:42.62  右壁か
H4864  04:14:42.05–04:14:43.25  右壁か。
C4656  04:14:48.14–04:14:49.10  でここでやって
H4865  04:14:48.37–04:14:49.57  で、ここでやって
C4657  04:14:50.62–04:14:57.42  で1人は絶対にえっとここでこう見とくんだけどでもぶっちゃけ最初絶対来ないから
H4866  04:14:51.01–04:14:57.49  1人は絶対に、えっと、ここでこう見とくんだけどでもぶっちゃけ最初絶対来ないから。
C4658  04:14:57.82–04:15:00.78  うんなんならもう車これ乗って待機でもいい
H4867  04:14:58.21–04:15:01.33  うんならもう車これ乗って待機でもいい。
```

#### T04:15

```text
C4659  04:15:04.06–04:15:09.98  車乗って待機して爆発したタイミングで全部爆発しきったなってタイミングでこう下がって
H4868  04:15:04.21–04:15:10.37  車乗って待機して、爆発したタイミングで全部爆発しきったなってタイミングでこう下がって、
C4660  04:15:10.46–04:15:12.14  ドア前に詰めるみたいな
H4869  04:15:10.61–04:15:14.45  ドア前に詰めるみたいなうん感じでも強い
C4661  04:15:13.26–04:15:14.30  感じでも強い。
C4662  04:15:15.18–04:15:21.50  てかこれがいいかなこれゴーカート最初にもう置いといてで警察が誘爆させたらパンとね
H4870  04:15:15.25–04:15:16.05  ってかこれがいいかな。
H4871  04:15:16.21–04:15:22.05  これゴーカート最初にもう置いといて、で警察が誘爆させたらパントね。
C4663  04:15:22.30–04:15:24.94  ああそうそうそうで来なかったらおいし
H4872  04:15:22.37–04:15:23.41  あ、そうそうそう。
H4873  04:15:23.49–04:15:25.41  うんで来なかったら美味しい。
C4664  04:15:25.50–04:15:30.38  いうんうん1人はここでカバーするのかじゃあこれ恨めちゃんにパンとお願いするかもう
H4874  04:15:25.57–04:15:26.21  ああ、なるほど。
H4875  04:15:26.75–04:15:27.87  1人はここでカバーすのか。
H4876  04:15:27.95–04:15:30.67  じゃあ、これ、うらめちゃんにパントお願いするかも。
C4665  04:15:30.62–04:15:36.00  ちが右から左から見るからうんでパンと詰め終わったらうん
H4877  04:15:30.75–04:15:32.75  うちが右から左から見るから。
H4878  04:15:32.83–04:15:33.07  うん
H4879  04:15:33.79–04:15:40.59  で、パンと詰め終わったら、うん、こことでもあり
C4666  04:15:39.44–04:15:44.48  こことかでもありああなるほどみんな屋上いるかも
H4880  04:15:41.87–04:15:42.59  なるほど。
H4881  04:15:42.67–04:15:44.43  みんな屋上に張り付いて、あとは
C4667  04:15:45.20–04:15:48.56  もう打つでいいかも入ってくる人トラック持ってきたよ
H4882  04:15:45.39–04:15:46.59  もう打つでいいかも。
H4883  04:15:46.67–04:15:47.55  入ってくる人。
H4884  04:15:47.63–04:15:51.39  トラック持ってきたよ okじゃあ私パンと詰めたら、
C4668  04:15:49.28–04:15:56.32  えっじゃあ私パンと詰めたらここから置いとくねってことだねであと左壁のこっちかうんThank
H4885  04:15:51.39–04:15:53.15  ここから置いとくねってことだね。
H4886  04:15:53.23–04:15:55.39  で、あと左壁のこっちか。
C4669  04:15:56.32–04:15:56.40  you
C4670  04:15:58.72–04:16:02.56  えっこれ屋上の説明してる今でいいかもねああでえっとこれ
H4887  04:15:58.76–04:16:00.04  え、これ屋上の説明してる?
```

#### T04:16

```text
H4888  04:16:00.12–04:16:00.36  今。
H4889  04:16:00.52–04:16:01.00  でいいかもね。
H4890  04:16:01.08–04:16:05.40  あ、で、えっと、これ、ちょっとランプちょっと難しくなんねんだけど、
C4671  04:16:03.36–04:16:06.88  ちょっと難しくなるんだけどワンチャン正面が
H4891  04:16:05.72–04:16:09.80  ワンチャン正面が、仮にここでこう守ってて突破されそうになったら
C4672  04:16:07.74–04:16:11.42  ここでこう守ってて突破されそうになったらこっちじゃなくて
H4892  04:16:10.52–04:16:14.84  こっちじゃなくて、あれするか、こっち側にスライディングして、
C4673  04:16:12.14–04:16:14.46  あれするかこっち側にスライディングして
C4674  04:16:15.82–04:16:17.26  ここで守るかこうやって
H4893  04:16:15.96–04:16:17.88  ここで守るか、こうやって。
C4675  04:16:18.78–04:16:20.38  こういう感じかな守るの
H4894  04:16:19.00–04:16:21.08  こういう感じかな、守るの。
H4895  04:16:22.28–04:16:22.68  死んだ
H4896  04:16:23.32–04:16:25.16  しんわ死んだ。
H4897  04:16:25.24–04:16:27.16  え、ここは通らない?
C4676  04:16:25.34–04:16:26.62  ここは通らない?
C4677  04:16:26.62–04:16:28.38  通らなそう
H4898  04:16:30.23–04:16:33.99  うんこうやって守って、あ、やばい、これちょっと一人じゃ守れないってなったら、
C4678  04:16:30.70–04:16:35.10  こうやって守ってあっやばいこれちょっと1人じゃ守れないってなったらこっち通ってあっ
H4899  04:16:33.99–04:16:35.83  こっち通って、あ、これで行こう。
C4679  04:16:35.10–04:16:40.54  これでいこうこっちの方が安全だあなるほど確かにここ全部通んない?
H4900  04:16:35.91–04:16:36.95  こっちの方が安全だ。
H4901  04:16:37.83–04:16:39.59  ああ、なるほど確かに。
H4902  04:16:39.91–04:16:40.79  ここ全部取んない。
C4680  04:16:40.76–04:16:42.04  こっちの方が良さそうだ。
H4903  04:16:40.95–04:16:42.23  こっちの方が良いからそうだ。
H4904  04:16:42.31–04:16:44.15  うん、ここでこうやろう。
C4681  04:16:42.44–04:16:43.56  ここでこうやろう。
C4682  04:16:44.28–04:16:44.44  はい。
H4905  04:16:44.47–04:16:44.79  はい
C4683  04:16:45.16–04:16:45.56  うんうん。
C4684  04:16:46.36–04:16:47.08  って感じかな。
H4906  04:16:46.47–04:16:47.67  って感じかな。
H4907  04:16:48.47–04:16:49.59  で、ガレージも
C4685  04:16:48.52–04:16:49.32  で、ガレージも。
H4908  04:16:50.39–04:16:51.03  クロス組む
C4686  04:16:53.00–04:16:53.24  うん。
C4687  04:16:53.48–04:16:54.12  サウさん。
C4688  04:16:55.16–04:16:56.60  なんかそこ上からだと。
H4909  04:16:55.19–04:16:59.59  なんかそこ上からだといいのかな。
C4689  04:16:56.76–04:16:57.32  ここだったらいいの。
C4690  04:16:58.84–04:16:59.56  ペッパーさん。
C4691  04:16:59.96–04:17:00.28  あのさ。
```

#### T04:17

```text
C4692  04:17:00.28–04:17:00.76  はい、どうしました。
H4910  04:17:00.49–04:17:00.89  はいどうしました
C4693  04:17:01.24–04:17:01.80  このゲームさ。
C4694  04:17:02.44–04:17:03.72  この辺から見えて死にそう。
C4695  04:17:04.04–04:17:04.60  生きてて。
C4696  04:17:05.00–04:17:05.88  ラムも生きてて。
C4697  04:17:06.36–04:17:07.96  ガレージが突破されて。
H4911  04:17:06.49–04:17:10.01  ガレージが突破されて死ぬとするじゃん。
C4698  04:17:08.52–04:17:09.80  死ぬとするじゃん。
C4699  04:17:10.76–04:17:11.72  その場合って。
H4912  04:17:10.97–04:17:15.69  その場合って正面だけ守り切るのと、1日で配置するのどっちがいいの?
C4700  04:17:11.96–04:17:15.16  正面だけ守りきんのと11で配置するのどっちがいいの?
C4701  04:17:16.76–04:17:18.52  ああガレージが突破されたら?
C4702  04:17:18.92–04:17:26.12  ってかこれあの正直に言いますとおかしいって屋上次第なんであっそうなんだ
H4913  04:17:19.05–04:17:22.01  てか、これ、あの、正直に言いますと、
H4914  04:17:22.73–04:17:24.89  あの、屋上次第なんで。
H4915  04:17:25.53–04:17:26.25  あ、そうなんだ
C4703  04:17:27.96–04:17:35.80  屋上がやってくれると信じて多分これ見てる感じ屋上ガチガチっぽいからうんあいちが
H4916  04:17:28.84–04:17:31.96  やってくれると信じて、多分これ見てる感じ
H4917  04:17:32.60–04:17:34.36  屋上ガチガチっぽいから、
H4918  04:17:35.48–04:17:36.12  あいつが
C4704  04:17:36.52–04:17:41.88  屋上はちゃんと屋上の人たちも2人で固まらずにちゃんと別々の
H4919  04:17:36.76–04:17:41.00  屋上はちゃんと屋上の人たちも2人で固まらずに、
H4920  04:17:41.00–04:17:42.04  ちゃんと別々の
C4705  04:17:42.56–04:17:47.44  あのヘリブレ避けるようにちゃんとお互い距離を空けてカバーできるように2人
H4921  04:17:42.68–04:17:47.56  あのヘリブレ避けるように、ちゃんとお互い距離空けてカバーできるように2人
C4706  04:17:48.08–04:17:50.80  2人まとめてやられないようにってことよねそうそうそうそうそう
H4922  04:17:48.28–04:17:49.88  2人まとめてやられないようにってことだよね。
H4923  04:17:49.96–04:17:50.68  ああ、そうそうそう
C4707  04:17:51.84–04:17:55.12  了解っていうイメージを持ってで
H4924  04:17:53.00–04:17:54.20  っていうイメージを持って
H4925  04:17:54.84–04:17:55.16  で
C4708  04:17:56.08–04:18:01.84  大事なのは中もちゃんと固めてあるから中の突撃をちゃんと屋上が打ち込むのも大
H4926  04:17:56.28–04:17:59.72  大事なのは中もちゃんと固めてあるから、中の突撃。
```

#### T04:18

```text
H4927  04:18:00.30–04:18:02.94  をちゃんと屋上が打ち込むのも大事なんですけど、
C4709  04:18:01.84–04:18:04.96  事なんですけどあの打ってる最中にヘリブレとか
H4928  04:18:03.10–04:18:06.94  あの、打ってる最中にヘリブレとか、正直俺とかヘリブレ狙う時、
C4710  04:18:05.12–04:18:10.32  正直俺とかヘリブレ狙うとき打ち込んでる人よく下を打ち込んでる人ヘリブレ狙うんで狙う
H4929  04:18:06.94–04:18:11.18  打ち込んでる人よく下を打ち込んでる人ヘリブレ狙うんで狙う時って、
C4711  04:18:10.32–04:18:15.78  ときって打ち込んでる時こそめっちゃ警戒ですねヘリブレははいOKうんな
H4930  04:18:11.50–04:18:12.22  打ち込んでる
H4931  04:18:12.22–04:18:14.30  時こそめっちゃ警戒すね、ヘリブレは。
H4932  04:18:14.38–04:18:14.54  うん
H4933  04:18:16.62–04:18:19.26  なんならemp使いながら打ち込んでもいいし、
C4712  04:18:16.66–04:18:21.22  んならEMP使いなら打ち込んでもいいし打ち込むときああ確かに
H4934  04:18:19.26–04:18:19.74  打ち込む時
C4713  04:18:22.42–04:18:28.90  屋上組は正直EMP4つでもいいかもEMP4つって持てるこれ持てないんですけど
H4935  04:18:22.62–04:18:26.14  屋上組は正直emp 4つでもいいかも。
H4936  04:18:26.78–04:18:29.18  4つって持てるこれ普通持てないんですけど、
H4937  04:18:29.18–04:18:31.02  どうやって持ち方にコツあります?
C4714  04:18:29.38–04:18:34.50  持ち方にコツありますえっ持てないんだこれ練習サーバーだと思ってたんだけどな
H4938  04:18:31.66–04:18:34.70  え、持てないんだ、これ、練習サーバーだと思ってたんだけどな
C4715  04:18:35.22–04:18:38.34  何か別々の種類同士だと22で持てるんですけど
H4939  04:18:35.50–04:18:38.54  なんか別々の種類同士だと22で持てるんですけど。
H4940  04:18:39.18–04:18:41.50  ああ、こっちで持ったことある4。
C4716  04:18:39.78–04:18:44.18  こっちで持ったことある4いや俺ないんすよね練習サーバーで試しただけなんでああ持て
H4941  04:18:41.82–04:18:44.06  いや、俺ないんですよね、練習サーバーで試しただけなんで、
H4942  04:18:44.06–04:18:44.86  あ、持てないんだったら
C4717  04:18:44.18–04:18:46.98  ないんだったら持てないんだったら
H4943  04:18:45.90–04:18:50.86  持てないんだったら、グルも多分持てないかも持てない持って今何持ってるパスさん?
C4718  04:18:47.72–04:18:50.60  グレも多分持ってないかも持ってないかも今何持ってるペッパーさん
C4719  04:18:51.00–04:18:53.56  俺今スモークとグレネードっすあ
H4944  04:18:51.18–04:18:53.18  俺今スモークとグレネードっす
C4720  04:18:53.88–04:18:59.64  あスモークちなみに22は多分いける別の種類ああじゃあ同じ種類同じ種類が4個無理とか
H4945  04:18:54.38–04:18:56.78  え、ちなみに22は多分いける別の種類。
H4946  04:18:56.86–04:18:59.82  ああ、じゃあ同じ種類、同じ種類が4個も多分。
```

#### T04:19

```text
C4721  04:19:00.04–04:19:04.92  屋上はEMPとグレかな
H4947  04:19:00.56–04:19:01.68  屋上は
H4948  04:19:02.56–04:19:03.60  empと
H4949  04:19:04.56–04:19:05.52  グレかな。
C4722  04:19:06.12–04:19:06.52  グレいる?
H4950  04:19:06.24–04:19:07.04  グレいる?
C4723  04:19:07.16–04:19:11.48  グレあの下に投げてもいいかもポイってはいはいはいはいはいはい
H4951  04:19:07.36–04:19:10.08  グレアの下に投げてもいいかも、ほいって。
H4952  04:19:10.16–04:19:11.20  はいはいはいたまに。
H4953  04:19:11.68–04:19:15.36  うん、下に投げる練習しなきゃな。
C4724  04:19:13.40–04:19:17.80  下に投げる練習しなきゃなで中の人はグレネードと
H4954  04:19:15.52–04:19:17.52  で、中の人はグレネード
H4955  04:19:17.68–04:19:18.32  と、
C4725  04:19:18.94–04:19:24.14  えっとスモークグレグレスモークスモークへえスモークなんだ。
H4956  04:19:18.96–04:19:21.76  えっと、スモークグレグレスモークスモーク。
C4726  04:19:25.02–04:19:29.65  うんかなEMPよりそっちの方がいいかな脱出のこと考えると
H4957  04:19:25.12–04:19:28.64  うん、かなはいmpよりそっちの方がいいかな、
H4958  04:19:28.64–04:19:30.00  脱出のこと考えると。
C4727  04:19:30.94–04:19:32.46  まあてか何人えっと
H4959  04:19:31.10–04:19:33.02  まてか何人か、えっと、
C4728  04:19:33.58–04:19:41.18  何人かスモークであの逃げる金持ちとか逃走する人がEMPとかでもいいその降りるときに
H4960  04:19:33.82–04:19:37.50  何人かスモークで、あの、逃げる金持ちとか、
H4961  04:19:37.50–04:19:39.74  その、逃走する人がempとかでもいい。
H4962  04:19:39.82–04:19:39.90  その
H4963  04:19:40.54–04:19:41.50  降りる時に
C4729  04:19:43.18–04:19:44.14  使ったりするんで
H4964  04:19:43.42–04:19:44.46  使ったりするんで
C4730  04:19:46.06–04:19:46.94  とかでもありっすね
H4965  04:19:46.06–04:19:47.10  とかでもありっすね
C4731  04:19:48.38–04:19:48.78  ここ?
H4966  04:19:51.26–04:19:56.30  オッケーなんで、それで守ってで、中突破されちゃった場合は
C4732  04:19:51.90–04:19:56.30  なんでそれで守ってで中突破されちゃった場合は
C4733  04:19:57.74–04:19:58.86  えっと
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 04:20–04:30

[04:20](#t0420) · [04:21](#t0421) · [04:22](#t0422) · [04:23](#t0423) · [04:24](#t0424) · [04:25](#t0425) · [04:26](#t0426) · [04:27](#t0427) · [04:28](#t0428) · [04:29](#t0429)

#### T04:20

```text
C4734  04:20:00.38–04:20:04.46  俺個人的にはここ例えば片方突破されるじゃないですか
H4967  04:20:00.78–04:20:04.94  俺個人的には、ここ、例えば片方突破されるじゃないですか。
C4735  04:20:05.42–04:20:10.62  ガレージがまたは正面がどっちか片方突破されたってなったらそのどっちかもすぐ引いてもう
H4968  04:20:05.58–04:20:09.02  ガレージがまたは正面が、どっちか片方突破されたってなったら、
H4969  04:20:09.02–04:20:12.06  そのどっちかもすぐ引いて、もう金庫中合流した方がいいですね
C4736  04:20:10.62–04:20:15.74  金庫中合流した方がいいっすねへえなるほどああそういうことか金庫中で耐えた方がいいかも
H4970  04:20:13.18–04:20:13.58  なるほど。
H4971  04:20:13.66–04:20:14.46  ああ、そういうことか。
H4972  04:20:14.54–04:20:17.98  金庫中で耐えた方がいいかも了解金庫どこ?
C4737  04:20:15.74–04:20:17.74  了解です金庫どこ?
C4738  04:20:17.98–04:20:20.22  あっこっちこっちだねうんそっちか一
H4973  04:20:18.06–04:20:20.38  あ、こっちこっちだねうん、そっちか
C4739  04:20:22.46–04:20:23.10  応見よっか
C4740  04:20:24.14–04:20:27.10  まあここら辺まで引いてきてかな。
H4974  04:20:24.22–04:20:27.42  まあここら辺まで引いてきてかな
C4741  04:20:27.90–04:20:28.14  そう。
H4975  04:20:28.06–04:20:30.70  そうで、階段降りてくるの見るとかが
C4742  04:20:28.70–04:20:31.50  で階段降りてくるの見るとかが熱いかも。
H4976  04:20:31.28–04:20:32.80  暑いかもで見たりなるほどね
C4743  04:20:32.06–04:20:32.54  なるほどね。
C4744  04:20:32.70–04:20:33.66  うんうんうん。
C4745  04:20:34.94–04:20:39.50  でなんか守りきるっていうかもうどんどんどんどんちゃんと中に入れ込む感じがいいかもし
H4977  04:20:35.44–04:20:39.76  なんか守りきるっていうか、もうどんどんどんどんちゃんと中に入れ込む感じがいいかもし
C4746  04:20:39.50–04:20:39.98  れないですね。
H4978  04:20:39.76–04:20:40.96  れないですね、こうやって。
C4747  04:20:40.06–04:20:40.46  こうやって。
C4748  04:20:43.50–04:20:45.58  全然中で戦っていいと思うんで。
H4979  04:20:43.68–04:20:48.16  全然中で戦っていいと思うんで、入れさせて入れさせてみたいな、
C4749  04:20:46.06–04:20:49.26  入れさせて入れさせてみたいな死んでったらどんどん
H4980  04:20:48.16–04:20:49.28  死んでったらどんどん
C4750  04:20:50.22–04:20:52.46  入れてくみたいな感じの方がいいと思います。
H4981  04:20:50.40–04:20:52.40  入れてくみたいな感じの方がいいと思います。
C4751  04:20:52.46–04:20:54.14  正面とガレージだけですか。
H4982  04:20:52.72–04:20:54.32  正面とガレージだけすか
C4752  04:20:54.47–04:20:54.69  うん。
C4753  04:20:55.26–04:20:57.66  そうえっそうだっけ?
H4983  04:20:55.28–04:20:56.32  そうへえ
H4984  04:20:56.96–04:20:58.00  そうだっけ?
C4754  04:20:57.98–04:21:05.26  いや前と前と変わってる一応地下もあるんで地下ああの逃げれるところ?
H4985  04:20:58.48–04:21:00.72  いや、前と前と変わってる。
```

#### T04:21

```text
H4986  04:21:00.88–04:21:02.40  一応地下もあるんで。
H4987  04:21:03.29–04:21:05.61  地下あの逃げれるところ?
C4755  04:21:05.82–04:21:05.98  う
H4988  04:21:05.93–04:21:08.73  うんで、えっと、
C4756  04:21:07.10–04:21:08.38  んでえっと
C4757  04:21:09.66–04:21:15.18  ガレージの2人はあの白薬持ってくださいはい
H4989  04:21:09.93–04:21:12.01  ガレージの2人は、えっと、
H4990  04:21:12.97–04:21:14.57  白薬持ってください。
H4991  04:21:14.89–04:21:18.25  はい、あの、何人いるか確認できるんで、うん、
C4758  04:21:15.90–04:21:18.46  あの何人いるか確認できるんで分かりました
H4992  04:21:18.25–04:21:18.97  わかりました。
C4759  04:21:19.34–04:21:25.66  白薬で確認してほしいでえっとこれ設定のセッティング数
H4993  04:21:19.45–04:21:21.13  白薬で確認してほしい。
H4994  04:21:21.21–04:21:23.77  で、えっと、これ設定の
H4995  04:21:24.73–04:21:28.65  セッティングス、えー、グラフィックスで、
C4760  04:21:27.00–04:21:31.64  グラフィックスで下から2個目のアンビエントアンビ
H4996  04:21:29.45–04:21:31.85  下から2個目のアンビエントアンビエン
C4761  04:21:32.04–04:21:34.20  エントオクルージョンっていうのあるんですけど
H4997  04:21:32.56–04:21:34.64  と送るージョンっていうのあるんですけど、
C4762  04:21:35.24–04:21:38.68  それノーマルにしてくださいノーマルになってる上
H4998  04:21:35.44–04:21:37.12  それノーマルにしてください。
H4999  04:21:37.28–04:21:38.24  ノーマルになってる。
H5000  04:21:38.32–04:21:38.48  うん
C4763  04:21:39.80–04:21:42.04  そうするとサーマル見やすくなるんではい
H5001  04:21:39.92–04:21:41.76  そうするとサーマル見やすくなるんで。
H5002  04:21:41.84–04:21:42.16  はい
C4764  04:21:43.08–04:21:47.24  ペッパーさんグラフィックのことでちょっと聞きたいんですけどはい何かこの
H5003  04:21:43.36–04:21:46.24  ペッパーさん、グラフィックのことでちょっと聞きたいんですけど、
H5004  04:21:46.24–04:21:47.44  はいなんかこの
H5005  04:21:48.24–04:21:50.32  なんだこの解像度がガビガビする
C4765  04:21:48.28–04:21:50.04  何だこの解像度がガビガビする
C4766  04:21:51.48–04:21:54.44  解像度が遠くの敵が何かもう
H5006  04:21:51.76–04:21:51.92  なんか
H5007  04:21:52.80–04:21:54.48  遠くの敵がなんか
C4767  04:21:55.56–04:21:57.88  何だすごい画質悪いみたいなのあって
H5008  04:21:55.76–04:21:58.40  なんだ、すごい画質悪いみたいなって、
C4768  04:21:59.40–04:22:00.76  どっかの設定で直ります。
H5009  04:21:59.52–04:22:00.88  どっかの設定で治ります
```

#### T04:22

```text
C4769  04:22:01.16–04:22:03.00  じゃあバグってるんで再起します。
H5010  04:22:01.52–04:22:02.96  バグってるんで再起します。
C4770  04:22:03.00–04:22:03.48  はい。
H5011  04:22:03.28–04:22:04.00  はい。
C4771  04:22:03.64–04:22:04.12  はい。
C4772  04:22:04.76–04:22:04.92  あ
H5012  04:22:05.40–04:22:05.88  ああ
C4773  04:22:06.12–04:22:09.32  あ、ええ、遠くの敵の画質が悪い。
H5013  04:22:07.48–04:22:09.80  東北の敵の画質が悪い。
C4774  04:22:10.04–04:22:10.28  うわ。
H5014  04:22:10.28–04:22:10.76  うわあ
C4775  04:22:13.00–04:22:13.80  なんか変わった。
H5015  04:22:13.16–04:22:14.44  なんか変わった。
H5016  04:22:14.76–04:22:16.84  え、でもモーションブラーとかでもない
C4776  04:22:14.84–04:22:16.60  ええ、でもモーションブラーとかでもない。
C4777  04:22:17.88–04:22:18.36  から。
H5017  04:22:18.12–04:22:18.76  から。
C4778  04:22:18.84–04:22:19.08  うん。
H5018  04:22:18.92–04:22:19.32  うん
C4779  04:22:20.52–04:22:22.60  うわ、なんだろうな。
H5019  04:22:21.80–04:22:24.28  なんだろうな、遠くの敵。
C4780  04:22:22.84–04:22:23.88  遠くの敵。
C4781  04:22:28.43–04:22:28.52  あ。
H5020  04:22:28.44–04:22:30.44  あ、背景ポカシか。
C4782  04:22:28.75–04:22:29.80  背景ぼかしか。
C4783  04:22:30.92–04:22:31.88  ほら、なんかあるな。
H5021  04:22:31.08–04:22:31.96  ほら、なんかあるな。
C4784  04:22:33.40–04:22:33.88  どれだっけ?
H5022  04:22:33.57–04:22:34.53  どれだっけ?
C4785  04:22:34.76–04:22:36.44  ロングシャドウじゃないな。
H5023  04:22:35.01–04:22:37.09  ロングしゃ、ロングシャドウじゃないな。
H5024  04:22:37.49–04:22:38.29  せちゃう
C4786  04:22:39.08–04:22:41.40  なんかあれっすよね、たぶん、エイムしてるときとかっすよね、
H5025  04:22:39.09–04:22:41.49  なんかあれっすよね、多分エムしてる時とかっすよね、
C4787  04:22:41.48–04:22:41.80  たぶん。
H5026  04:22:41.57–04:22:41.73  多分。
C4788  04:22:41.80–04:22:48.12  外ガレージから警察がグレ投げたら、外の車が潰れてる感じして、
H5027  04:22:41.81–04:22:45.89  外ガレージから警察がグレ投げたら、外の車が
H5028  04:22:46.53–04:22:46.85  敵が
H5029  04:22:47.49–04:22:50.93  爆発して、あそこのゴーカートも一緒に爆発するってことだよね。
C4789  04:22:48.12–04:22:50.52  あそこのゴーカートも一緒に爆発するってことだよね。
C4790  04:22:51.16–04:22:52.12  たぶんそうかな。
H5030  04:22:51.41–04:22:54.05  多分そうかなまでも外の、
C4791  04:22:52.12–04:22:55.88  まあでも、外の、ああ、まあ、聞くか。
H5031  04:22:54.69–04:22:59.57  ああ聞くか、これ、ドア挟んでこっちまで爆発するかわかんないけど、
C4792  04:22:55.88–04:22:59.40  これ、ドア挟んで、こっちまで爆発するか分かんないけど、
C4793  04:22:59.40–04:23:01.96  このドアの外は全部グレで誘爆で、
H5032  04:22:59.57–04:23:02.05  このドアの外は全部グレで誘爆で
```

#### T04:23

```text
C4794  04:23:02.98–04:23:06.82  ボンボンボンボンってなる昨日聞いたのはこのゴーカートない
H5033  04:23:03.29–04:23:04.97  ボンボンボンボンってなる。
H5034  04:23:05.05–04:23:08.01  で、昨日聞いたのはこのゴーカートないけあれだったから、
C4795  04:23:07.06–04:23:09.94  あれだったから話だったからここ何もなかったんだけど、
H5035  04:23:08.01–04:23:10.25  話だったから、ここ何もなかったんだけど、
C4796  04:23:09.94–04:23:13.70  最初確かにそれは聞いてみないとあれかも分かんないかも
H5036  04:23:10.25–04:23:10.89  最初。
H5037  04:23:11.13–04:23:13.21  確かにそれは聞いてみないとあれかも。
H5038  04:23:13.29–04:23:13.93  わかんないかも。
H5039  04:23:14.01–04:23:15.29  うんで、そのボンボンボン
C4797  04:23:14.26–04:23:21.86  でそのボンボンボンボンって誘爆したらもうパントをここにポンってケツをポンってつけて、
H5040  04:23:15.37–04:23:17.69  ボンってばっ誘爆したら、
H5041  04:23:18.49–04:23:22.09  もうパンとするパンとここにポンってケツをポンってつけて、
C4798  04:23:21.86–04:23:28.02  このドアを開かないようにするみたいなでドアがドアを閉めたらこっちから打っちゃダメ
H5042  04:23:22.09–04:23:23.53  このドアを開かないようにするみたいな。
H5043  04:23:23.61–04:23:28.25  で、ドアが、あ、ドアを閉めたら、こっちから打っちゃダメ
H5044  04:23:29.69–04:23:31.13  なるだったと思う。
C4799  04:23:30.10–04:23:33.54  だったと思うこっちから打つとあっち側にドア開いちゃうからみたいな
H5045  04:23:31.21–04:23:34.01  こっちから打つと、あっち側にドア開いちゃうからみたいな。
C4800  04:23:34.41–04:23:36.58  ああなるほどなるほど話だった気がする
H5046  04:23:34.63–04:23:35.67  あー、なるほどなるほど。
H5047  04:23:35.75–04:23:37.11  話だった気がする。
H5048  04:23:37.19–04:23:38.55  え、ちょっともう1回聞いてみるか。
C4801  04:23:37.38–04:23:44.26  もう一回聞いてみるかうんもう一回聞こう聞こうこれうちが画質を求めすぎてるだけですかね
H5049  04:23:38.63–04:23:39.99  うん、もう1回聞こう、聞こうこれ。
H5050  04:23:40.07–04:23:41.27  聞かないのかこれは。
H5051  04:23:41.43–04:23:44.87  うちは画質を求めすぎてるだけですかね。
C4802  04:23:46.02–04:23:48.82  いやワンチャンあっそうギザギザしてるそう
H5052  04:23:46.15–04:23:47.19  いや、ワンチャン。
H5053  04:23:47.27–04:23:48.71  あ、そう、ギザギザしてる。
H5054  04:23:48.79–04:23:49.43  そう。
H5055  04:23:50.15–04:23:52.87  一応、一旦、ちょっと今見てもいいですか?
C4803  04:23:50.26–04:23:54.98  一旦ちょっと今見てもいいですかお願いしますはい了解です
H5056  04:23:52.95–04:23:54.15  配信お願いします。
H5057  04:23:54.23–04:23:55.51  はい、了解です。
C4804  04:23:55.94–04:23:59.06  ちょっと私も一瞬再起に行ってきますいってらっしゃい
H5058  04:23:56.15–04:23:58.07  ちょっと私も一瞬再起に行ってきます。
H5059  04:23:58.15–04:23:59.35  いってらっしゃい。
H5060  04:23:59.51–04:24:02.07  あ、でも全然あれだったら再起しなきゃやばいのこれ。
C4805  04:23:59.54–04:24:01.38  あっでも全然あれだったら再起しなきゃやばいのこれ
```

#### T04:24

```text
C4806  04:24:03.86–04:24:06.98  再起しなきゃやばい犯罪これトラック消えないか大丈夫か?
H5061  04:24:03.99–04:24:05.19  再起しなきゃやばいはず、これ。
H5062  04:24:05.27–04:24:06.07  もう1個消えないか?
H5063  04:24:06.65–04:24:07.45  大丈夫か?
C4807  04:24:07.38–04:24:09.54  いやトラック怪しいや俺
H5064  04:24:07.53–04:24:08.89  やっとトラ返し。
H5065  04:24:09.21–04:24:10.01  いや、俺
C4808  04:24:10.96–04:24:11.60  いるんで。
H5066  04:24:11.13–04:24:11.77  いるんで
C4809  04:24:13.04–04:24:14.32  再起しないんで全然。
H5067  04:24:13.21–04:24:14.89  再起しないんで、全然。
C4810  04:24:16.24–04:24:16.96  えっと。
H5068  04:24:16.49–04:24:16.65  えっと
C4811  04:24:18.64–04:24:19.28  ちょっと待ってください。
C4812  04:24:19.84–04:24:22.16  チュニティエね、クロスエアはやっとせる。
H5069  04:24:20.09–04:24:22.41  gtaね、クロスエアや出せる。
C4813  04:24:22.32–04:24:24.40  あのね、こう構えてる時は。
H5070  04:24:22.49–04:24:24.65  あのね、こう構えてる時は
C4814  04:24:27.04–04:24:29.76  えっと、一回なんか、あの普通に見てもらってもいいですか。
H5071  04:24:27.69–04:24:30.01  1回なんか、あの、普通に見てもらってもいいですか、
C4815  04:24:29.76–04:24:30.16  あの。
H5072  04:24:30.01–04:24:34.65  あの、ぼやける、ぼやけるのがどんな感じ、
C4816  04:24:31.76–04:24:32.56  変えたりもできる。
C4817  04:24:32.56–04:24:35.12  ぼやける、ぼやけるのがどんな感じ、ぼやけるというか、
H5073  04:24:34.65–04:24:35.85  ぼやけるというかガビ。
C4818  04:24:35.12–04:24:35.44  ガビ。
C4819  04:24:35.92–04:24:36.16  え、なんか。
C4820  04:24:57.68–04:25:00.56  道路の白線とかがめっちゃギザギザしてるの分かりますか?
H5074  04:24:57.90–04:25:00.46  道路の白線とかがめっちゃギザギザしてるんだよね。
```

#### T04:25

```text
C4821  04:25:00.56–04:25:01.52  クラウン変わんないよな。
C4822  04:25:02.08–04:25:02.80  クラウン変わんない。
C4823  04:25:02.80–04:25:05.20  あのギャングメンバーは書いてある配置変わんない。
H5075  04:25:03.10–04:25:05.26  あのギャングメンバーは書いてある範囲変わんない
C4824  04:25:05.20–04:25:05.52  はい。
H5076  04:25:05.90–04:25:06.14  o k
C4825  04:25:07.36–04:25:11.44  えっと、えっと、で、えっと、なんだっけな。
H5077  04:25:09.41–04:25:13.89  えっと、で、えっと、なんだっけな、グラフィックスはい
C4826  04:25:11.76–04:25:13.04  グラフィックス。
C4827  04:25:13.36–04:25:13.60  はい。
C4828  04:25:15.66–04:25:18.46  で、えっと、FX、えっと、どっちかな?
H5078  04:25:15.73–04:25:17.17  で、えっと、fa
H5079  04:25:17.89–04:25:19.65  どっちかな、ちょっと待ってくださいね。
C4829  04:25:18.46–04:25:19.26  ちょっと待ってくださいね。
C4830  04:25:19.50–04:25:19.66  はい。
H5080  04:25:19.73–04:25:20.05  はい
C4831  04:25:20.70–04:25:21.82  そんなことないと思います。
H5081  04:25:20.85–04:25:28.61  そんなことないと思います。
C4832  04:25:24.46–04:25:28.54  確かに、全然時間あれだったら、全然、あとで大丈夫です。
C4833  04:25:28.54–04:25:29.82  ああ、全然、全然、全然。
H5082  04:25:28.69–04:25:30.37  あ、全然全然全然。
C4834  04:25:30.62–04:25:31.50  え、屋上を。
H5083  04:25:30.69–04:25:32.61  え、屋上msa
C4835  04:25:31.74–04:25:33.34  MSAを
H5084  04:25:32.93–04:25:33.25  を
C4836  04:25:34.46–04:25:35.10  上げますか?
H5085  04:25:34.53–04:25:35.49  あげますか?
C4837  04:25:35.50–04:25:37.26  うん、ちょっと上げてみてもらっていいですか?
H5086  04:25:35.57–04:25:37.65  うん、ちょっと上げてみてもらっていいですか?
C4838  04:25:37.82–04:25:38.38  かける4。
C4839  04:25:39.50–04:25:42.46  で、あとFXAもオンにしてもらっていいですか?
H5087  04:25:39.70–04:25:42.50  で、あとfxaもオンにしてもらっていいですか
C4840  04:25:44.54–04:25:44.78  オン。
C4841  04:25:47.46–04:25:48.02  私です。
C4842  04:25:48.02–04:25:52.02  で、スペースをして、エンターで、それで見てもらっていいですか、
H5088  04:25:48.18–04:25:49.78  でスペースをして
H5089  04:25:50.42–04:25:52.10  エンターで、それで見てもらっていいですか?
C4843  04:25:52.02–04:25:52.26  一回。
H5090  04:25:52.18–04:25:53.62  1回減りました、減りました、減りました、
C4844  04:25:52.26–04:25:54.18  減りました、減りました、減りました、めっちゃ綺麗です。
H5091  04:25:53.62–04:25:54.18  めっちゃ綺麗です。
C4845  04:25:54.18–04:25:54.58  ありがとうございます。
H5092  04:25:54.26–04:25:54.50  ありがとうございます
C4846  04:25:54.66–04:25:56.18  めっちゃ綺麗です。
H5093  04:25:55.70–04:25:56.34  めっちゃ綺麗です。
C4847  04:25:56.18–04:25:57.38  すみません、めっちゃ綺麗です。
H5094  04:25:56.42–04:25:59.54  すいません、めっちゃ綺麗です。
C4848  04:25:57.62–04:26:00.02  お母さん、一つ聞いていい、最後に。
H5095  04:25:59.62–04:26:01.78  最後に、あの、ここ
```

#### T04:26

```text
C4849  04:26:00.02–04:26:00.42  どうぞ。
C4850  04:26:00.66–04:26:01.78  あの、ここ。
C4851  04:26:02.98–04:26:06.58  ボンボンボンボンって、この壁の奥誘爆したら。
H5096  04:26:03.06–04:26:06.98  ボンボンボンボンって、この壁の奥誘爆したら、
C4852  04:26:07.22–04:26:09.30  この手前のゴーカートまで爆発する。
H5097  04:26:07.46–04:26:09.78  この手前のゴーカートまで爆発する?
C4853  04:26:10.74–04:26:11.54  ゴーカートも爆発する。
H5098  04:26:10.88–04:26:12.16  5カット爆発する。
C4854  04:26:12.10–04:26:16.58  で、その後は、このポンと詰めたら、こっち側から打っちゃいけないよね。
H5099  04:26:12.24–04:26:17.04  で、その後はこのポンと詰めたら、こっち側から打っちゃいけないよね。
C4855  04:26:17.22–04:26:18.26  ドア開けちゃいけないよね。
H5100  04:26:17.36–04:26:18.32  ドア開けちゃいけないよね。
H5101  04:26:18.80–04:26:19.84  ドア、ドア開けちゃいけない。
C4856  04:26:18.98–04:26:19.70  ドア開けちゃいけない。
C4857  04:26:19.94–04:26:22.02  相手が何か、え、これ、相手は何してくるの?
H5102  04:26:20.08–04:26:22.32  相手がなんか、え、これ、相手は何してくるの?
C4858  04:26:22.02–04:26:22.98  またグレ?
H5103  04:26:22.40–04:26:22.64  また
H5104  04:26:22.80–04:26:23.20  グレ?
C4859  04:26:23.54–04:26:24.26  で、またこう。
H5105  04:26:23.60–04:26:24.32  でまた、こう?
C4860  04:26:24.50–04:26:27.14  うん、グレとかなんかスモークとか来るかもしんない。
H5106  04:26:24.64–04:26:27.84  うん、グレとかなんかスモークとか来るかもしんないから、
C4861  04:26:27.38–04:26:30.74  から、グレを投げ返してもいいし、入ってくるタイミングで。
H5107  04:26:27.84–04:26:30.96  グレーを投げ返してもいいし、入ってくるタイミングで。
C4862  04:26:30.90–04:26:31.54  うんうんうん。
H5108  04:26:31.04–04:26:31.68  うん、うん、うん
C4863  04:26:32.66–04:26:36.49  あ、このパントへの対策はグレぐらいだよね。
H5109  04:26:32.80–04:26:36.56  あ、このパン、このパントへの対策はグレぐらいだよね。
C4864  04:26:36.49–04:26:37.94  あ、そう、あ、そう、グレぐらいしかない。
H5110  04:26:36.64–04:26:38.24  ああ、そうそう、グレぐらいしかない。
C4865  04:26:38.18–04:26:38.98  あ、オッケー。
H5111  04:26:38.32–04:26:39.76  ああ、オッケーしたらじゃあもう
C4866  04:26:38.98–04:26:41.86  したら、じゃあもう、結構銃構えてた方がいいんだね。
H5112  04:26:40.71–04:26:42.39  結構10構えてた方がいいんだね。
C4867  04:26:42.42–04:26:43.54  あ、そう、銃構えてた方がいい。
H5113  04:26:42.47–04:26:45.27  ああ、そう、10構えてた方がいい基本基本基本10でいいかも、
C4868  04:26:43.54–04:26:45.62  基本、基本、基本銃でいいかも、中の人は。
H5114  04:26:45.27–04:26:49.11  中の人はなんかaに難しくグレーで返そうみたいなよりは、
C4869  04:26:46.02–04:26:48.82  なんか変に難しくグレで返そうみたいなよりは、
C4870  04:26:48.82–04:26:49.22  ちゃんと。
H5115  04:26:49.11–04:26:52.71  ちゃんと打ち合うような打とうがいいねオッケーそうちゃんと
C4871  04:26:50.34–04:26:51.46  打とうがいいね。
C4872  04:26:52.18–04:26:54.66  ちゃんと打つが大事かも。
H5116  04:26:52.71–04:26:53.59  打つが大事かも。
H5117  04:26:53.67–04:26:56.47  オッケー、オッケー、オッケーこっち側からドア開けなければいいんだよね、
C4873  04:26:54.66–04:26:56.10  こっち側からドア開けなければいいんだよね。
C4874  04:26:56.26–04:26:56.58  打って。
H5118  04:26:56.47–04:26:57.03  打って。
C4875  04:26:56.98–04:26:57.54  うん、そう。
H5119  04:26:57.11–04:26:57.59  うん、そう。
C4876  04:26:57.54–04:26:58.18  はい、OK。
H5120  04:26:57.67–04:26:59.19  はい、ok、ありがとう。
C4877  04:26:58.26–04:26:58.74  ありがとう。
C4878  04:26:59.70–04:27:00.26  はいはいはい。
H5121  04:26:59.83–04:27:00.39  はいはいはい
```

#### T04:27

```text
C4879  04:27:01.38–04:27:02.26  こんなもんかな?
H5122  04:27:01.59–04:27:02.63  なもんかな。
C4880  04:27:02.66–04:27:02.98  はい。
H5123  04:27:02.71–04:27:05.35  はい中は多分大丈夫かな?
C4881  04:27:03.30–04:27:04.82  中は多分大丈夫かな?
C4882  04:27:05.70–04:27:06.02  OK。
H5124  04:27:05.83–04:27:06.07  ok
C4883  04:27:07.30–04:27:08.66  中はこんな感じかな?
H5125  04:27:07.43–04:27:09.11  あとはこんな感じかな。
C4884  04:27:12.42–04:27:14.42  これ、傭兵の人たちはもう装備持ってる?
H5126  04:27:12.59–04:27:14.51  これ、傭兵の人たちはもう装備持ってる?
C4885  04:27:15.38–04:27:16.74  ちょっとこれ覚えておいてほしいんだけど、
H5127  04:27:15.47–04:27:18.91  ちょっとこれ覚えといて欲しいんだけど、これ待って中の人ちょっと説明するね。
C4886  04:27:16.90–04:27:18.82  これで待って、中の人を説明するね。
H5128  04:27:20.03–04:27:21.47  あ、ごめん、ウルフミキなんだって?
C4887  04:27:20.04–04:27:21.32  ウルハミヤキなんだって?
H5129  04:27:21.55–04:27:24.03  えっと、傭兵の人たちはもうみんな装備持ってる。
C4888  04:27:21.56–04:27:23.88  えっと、傭兵の人たちはもうみんな装備持ってる?
H5130  04:27:24.91–04:27:26.43  ちょっと説明をするんですけど。
C4889  04:27:26.36–04:27:28.92  えっと、今ね、足りないものを俺が渡してたりしてる。
H5131  04:27:26.51–04:27:29.07  えっと、今ね、足りないもの俺が渡してたりしてる。
C4890  04:27:29.08–04:27:29.96  あ、OK、ありがとう。
H5132  04:27:29.15–04:27:30.43  あ、okありがとう。
C4891  04:27:30.36–04:27:33.72  これってさ、上から、なんか、ヘリピンクでここに。
H5133  04:27:30.59–04:27:32.43  これってさ、上からなんか
C4892  04:27:33.72–04:27:37.16  先輩とラメさん、正面入り口で、なんかまだちょっと説明あるみたいな。
H5134  04:27:33.95–04:27:38.35  先輩とラメさん正面入り口でなんかまだちょっと説明あるみたい。
C4893  04:27:37.16–04:27:37.88  あとラムチも。
C4894  04:27:38.92–04:27:39.80  はいはいはいはいはい。
H5135  04:27:39.07–04:27:40.43  はい、はい、はい、はい、はい。
C4895  04:27:40.60–04:27:45.48  これ、覚えといてほしいんですけど、もし仮に脱出するってなったときに、
H5136  04:27:40.75–04:27:45.87  これ覚えといて欲しいんですけど、もし仮に脱出するってなった時に、
H5137  04:27:46.51–04:27:49.63  ま、いたあそこの2人後で俺がパッと説明するんで、
C4896  04:27:46.68–04:27:49.40  いったん、あそこの2人は後で俺が説明するんで、
C4897  04:27:49.48–04:27:50.60  いったんこの3人で。
H5138  04:27:49.63–04:27:52.19  一旦この3人で、えっと、これ
C4898  04:27:50.60–04:27:56.52  えっと、これってなってて、奥だとき乗れるんでいいんですけど、
H5139  04:27:52.83–04:27:56.59  なんてで、まあ、奥だ席乗れるんでいいんですけど、
C4899  04:27:56.60–04:27:58.76  これがもし爆発されてない場合、
H5140  04:27:56.75–04:28:00.51  これがもし爆発されてない場合、爆発されてない時はい
C4900  04:27:59.16–04:28:05.24  爆発されてないときはグレで爆発しなくてもこれのえっとちょっと待ってくださいね
```

#### T04:28

```text
H5141  04:28:01.15–04:28:04.59  はグレで爆発しなくても、これの、えっと、
H5142  04:28:04.59–04:28:05.31  ちょっと待ってくださいね
H5143  04:28:05.95–04:28:08.11  これちょっとやりすぎるとパンクするんであれなんですけど、
C4901  04:28:06.04–04:28:08.04  ちょっとやりすぎるとパンクするんであれなんですけど、
C4902  04:28:08.04–04:28:08.92  乗って
H5144  04:28:08.11–04:28:08.27  乗っ
H5145  04:28:08.95–04:28:09.51  で、
C4903  04:28:10.20–04:28:13.80  えっとWS両方長押しであっ
H5146  04:28:10.47–04:28:16.23  えっと、ws両方長押しで、あ、長押すかそう決定すれば
C4904  04:28:15.32–04:28:20.36  消すればこれねあっそうそうこれでずらす感じを覚えとけば
H5147  04:28:16.87–04:28:17.19  これね。
H5148  04:28:17.27–04:28:18.07  あ、そうそう。
H5149  04:28:18.23–04:28:20.47  で、ずらす感じを覚えとけば
C4905  04:28:21.80–04:28:22.36  大丈夫です
H5150  04:28:21.91–04:28:22.55  大丈夫です。
C4906  04:28:23.48–04:28:27.48  あっこれ金持ちの脱出のときうん金持ちの脱出のとき
H5151  04:28:23.51–04:28:25.83  あ、これ、金持ちの脱出の時?
H5152  04:28:26.15–04:28:28.07  うん、金持ちの脱出の時。
C4907  04:28:29.16–04:28:31.80  そんなここでケツ振りしてて大丈夫なのこれ?
H5153  04:28:29.51–04:28:31.91  そんなここでケツ振りしてて大丈夫なのこれ
C4908  04:28:32.76–04:28:33.16  大丈夫。
H5154  04:28:32.95–04:28:33.51  大丈夫。
C4909  04:28:33.56–04:28:35.40  グレ爆発でもいいってこと?
H5155  04:28:33.59–04:28:35.67  あ、グレパ爆発でもいいってこと?
C4910  04:28:35.88–04:28:36.92  うん、グレ爆発でもいい。
H5156  04:28:35.99–04:28:37.19  うん、グレパ活でもいい。
C4911  04:28:37.08–04:28:37.40  OK。
H5157  04:28:37.27–04:28:37.59  ok。
C4912  04:28:38.21–04:28:38.36  うん。
C4913  04:28:39.64–04:28:42.52  あれこれグレ爆発させたあとの押し出しは?
H5158  04:28:39.73–04:28:43.65  あ、これ僕で爆発させた音後の押し出しはアバイク
C4914  04:28:42.68–04:28:43.56  あ、バイク?
C4915  04:28:43.80–04:28:43.96  ん?
C4916  04:28:44.60–04:28:45.00  いや、グレ。
H5159  04:28:44.69–04:28:45.33  やグレ。
C4917  04:28:46.04–04:28:48.52  グレでボーンってやったらもう、あ、それでずれて、
H5160  04:28:46.13–04:28:49.49  グレーでボーンってやったら、もう、あ、それでずれてそこでいいんだ。
C4918  04:28:48.60–04:28:49.32  そこでいいんだ。
C4919  04:28:49.32–04:28:49.88  はいはいはい。
H5161  04:28:49.57–04:28:49.97  はいはいはいはい
C4920  04:28:49.88–04:28:51.16  そうそう、どんどんずらしていく感じ。
H5162  04:28:50.61–04:28:51.57  ずらしてく感じ。
C4921  04:28:51.48–04:28:51.80  理解。
C4922  04:28:51.80–04:28:53.48  ペーパー全部終わったあとで時間ちょうだい、
H5163  04:28:51.97–04:28:54.13  ペーパー全部終わった後で時間ちょうだいちょっと。
C4923  04:28:53.48–04:28:53.64  ちょっと。
H5164  04:28:54.21–04:28:54.93  あ、いいよ
C4924  04:28:54.28–04:28:54.68  あ、いいよ。
C4925  04:28:55.32–04:28:56.68  で、中は言うて説明は。
H5165  04:28:55.65–04:28:56.61  中は言うてすぐ片
C4926  04:28:57.24–04:28:59.32  片方終わったら、地下に逃げ込むんだよね。
H5166  04:28:57.73–04:29:00.61  方終わったら地下に逃げ込むんだよね、片方死んだら。
C4927  04:28:59.32–04:29:00.12  片方死んだら。
```

#### T04:29

```text
C4928  04:29:00.44–04:29:01.56  そう、そうそうそう。
H5167  04:29:00.69–04:29:01.41  そうそうそう
C4929  04:29:01.76–04:29:03.20  1人かけぐらいだったらいいよ。
C4930  04:29:03.20–04:29:06.32  ちゃんと大事なのは無線でちゃんと中の人たちで、
H5168  04:29:03.89–04:29:06.77  大事なのは無線でちゃんと中の人たちで、あ、
C4931  04:29:06.64–04:29:09.28  あ、もうこれ無理ってなったらみんなで金庫中に行くっていう、
H5169  04:29:06.77–04:29:07.49  もうこれ無理ってなって
H5170  04:29:07.80–04:29:09.64  だったら、みんなで金庫中に行くっていう、
C4932  04:29:09.28–04:29:11.60  ちゃんと全員で、もう金庫中行こうって言って、
H5171  04:29:09.64–04:29:11.80  ちゃんと全員でもう金庫中行こうって言って、
C4933  04:29:11.60–04:29:13.76  全員で金庫中で守るのが大事かも。
H5172  04:29:11.80–04:29:14.36  全員で金庫中で守るのが大事かも ok
C4934  04:29:13.92–04:29:14.32  OK。
C4935  04:29:15.76–04:29:17.84  誰か1人の判断で勝手に行くんじゃなくて、
H5173  04:29:15.88–04:29:18.12  誰か一人の判断で勝手に行くんじゃなくて、
C4936  04:29:17.84–04:29:19.20  みんなで行くが大事です。
H5174  04:29:18.12–04:29:19.48  みんなで行くが大事です。
C4937  04:29:19.44–04:29:19.76  はい。
H5175  04:29:19.56–04:29:20.52  はい、やるなら。
C4938  04:29:20.32–04:29:20.80  ありがとう。
H5176  04:29:20.60–04:29:21.40  ありがとう。
H5177  04:29:21.72–04:29:23.08  はい、ありがとうございます。
C4939  04:29:22.00–04:29:22.80  ありがとうございます。
C4940  04:29:23.04–04:29:23.84  ありがとうございます。
H5178  04:29:23.24–04:29:24.04  ありがとうございます。
C4941  04:29:23.92–04:29:27.36  これ、あの、めいちゃんとさおさんにも共有しとかないと。
H5179  04:29:24.12–04:29:27.32  これ、あの、めいちゃんとサウさんにも共有しとこない
C4942  04:29:27.36–04:29:28.88  あ、しましたよ。
H5180  04:29:27.88–04:29:29.32  したしましたよ。
C4943  04:29:29.68–04:29:33.52  この、じゃあこの、あの、ケツ振ってやるやつお願いしていいですか?
H5181  04:29:29.96–04:29:33.64  このじゃあ、この、あのケツケツ振ってやるやつお願いしていいですか。
C4944  04:29:33.53–04:29:34.08  じゃあ、みみさん。
H5182  04:29:33.72–04:29:36.44  じゃあみゆみさん2人に説明ありがとうございます。
C4945  04:29:34.40–04:29:35.12  2人に説明。
C4946  04:29:35.12–04:29:35.44  ありがとうございます。
C4947  04:29:36.80–04:29:37.36  サウさんは?
H5183  04:29:37.10–04:29:39.66  さあさんはサウさんトイレ行きました。
C4948  04:29:37.52–04:29:42.56  サウさんトイレ行きましたあっあとで行ってきますよこれが何かあの
H5184  04:29:39.82–04:29:41.42  あ、後で移動行きますよ。
H5185  04:29:41.58–04:29:42.62  これが、なんか、あの
C4949  04:29:45.20–04:29:51.68  正面から出るってなった時、これがまだ何かパンクあの壊されたりとかしてなかった場合は
H5186  04:29:45.50–04:29:52.06  正面から出るってなった時、これがまだなんかパンクあの壊されたりとかしてなかった場合は、
C4950  04:29:52.40–04:30:00.40  この車がWSを押しながら両方押し押しながらちょっと待ってエンジンついてないんだけど
H5187  04:29:52.54–04:29:53.50  この車が
H5188  04:29:54.30–04:29:54.62  w
H5189  04:29:55.26–04:29:56.86  sを押しながら
H5190  04:29:57.66–04:30:00.62  両方押し押しながら、ちょっと待って、エンジンついてないんだ
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 04:30–04:40

[04:30](#t0430) · [04:31](#t0431) · [04:32](#t0432) · [04:33](#t0433) · [04:34](#t0434) · [04:35](#t0435) · [04:36](#t0436) · [04:37](#t0437) · [04:38](#t0438) · [04:39](#t0439)

#### T04:30

```text
C4951  04:30:02.32–04:30:05.20  あのAを押すとケツが触れるらしいのよ
H5191  04:30:02.78–04:30:05.74  aを押すとケツが触れるらしいのよ。
C4952  04:30:05.84–04:30:12.18  なるほどWSAWSを同時に押してたらこうやってこうなるの
H5192  04:30:06.06–04:30:07.90  なるほどws a。
H5193  04:30:08.55–04:30:12.55  wsをどっ、同時に押してたら、こうやってこうなるの
C4953  04:30:13.14–04:30:17.30  うんうんでやりすぎるとちょっとパンクしちゃうからちょっと今はやめとくんだけど外の
H5194  04:30:13.35–04:30:15.99  うんうんで、やりすぎるとちょっとパンクしちゃうから、
H5195  04:30:15.99–04:30:18.39  ちょっと今はやめとくんだけど、外の車でできるの?
C4954  04:30:17.30–04:30:21.38  車でできるのうんあっ確かに外の車でやりますかはい
H5196  04:30:18.55–04:30:18.95  うん。
H5197  04:30:19.11–04:30:21.11  あ、確かに外の車でやりますか。
H5198  04:30:21.27–04:30:21.91  はい。
H5199  04:30:23.51–04:30:25.43  あ、こちらの、こ、こいつ使っていいですよ、
C4955  04:30:23.54–04:30:25.54  あっこちらのこいつ使っていいですよこいつ
H5200  04:30:25.43–04:30:26.07  こいつ。
C4956  04:30:27.22–04:30:29.38  こいつこいつケツ触れるのか分かんないけど
H5201  04:30:27.35–04:30:29.91  こいつ、こいつケツ触れるのかわかんないけど。
C4957  04:30:30.90–04:30:36.58  これこれこれあのこれこれねちょっとWこいつケツ触れるのか
H5202  04:30:31.11–04:30:36.79  これ、これ、これ、あの、これね、ちょっとwこつけつ触れるのかな。
C4958  04:30:38.98–04:30:39.54  あふれそう
H5203  04:30:39.04–04:30:39.68  あふれそう
C4959  04:30:42.22–04:30:46.54  たぶんね、あのパラゴンのほうがもっと簡単にくっつぶれるんだけど、
H5204  04:30:42.40–04:30:46.80  多分ね、あのパラゴラの方がもっと簡単に売れるんだけど、
C4960  04:30:46.62–04:30:47.66  ちょっとやってみてほしい。
H5205  04:30:46.80–04:30:47.92  ちょっとやってみてほしい。
C4961  04:30:47.90–04:30:49.58  あのできるようにしといてほしい。
H5206  04:30:48.00–04:30:50.16  あの、できるようにしといてほしい。
C4962  04:30:50.22–04:30:52.22  誰かしらがたぶんやんないといけないから、
H5207  04:30:50.32–04:30:52.96  誰かしらが多分やんないといけないから、中の人、
C4963  04:30:52.22–04:30:53.34  中の人、私以外の。
H5208  04:30:52.96–04:30:53.76  私以外の。
C4964  04:30:53.82–04:30:55.26  これで逃げるって話っすか?
H5209  04:30:54.00–04:30:54.16  これ
H5210  04:30:54.32–04:30:55.44  逃げるって話ですか?
C4965  04:30:55.50–04:30:58.54  あの正面からさあ出ようってなった時にパラゴン邪魔じゃん?
H5211  04:30:55.60–04:30:57.76  あの、正面からさあ出ようってなった時に、
H5212  04:30:57.84–04:31:00.40  パラゴン邪魔じゃんこれ出れんのこの棒はって
C4966  04:30:59.02–04:30:59.58  これ出れんの?
C4967  04:30:59.58–04:31:00.30  この棒あって。
```

#### T04:31

```text
C4968  04:31:01.66–04:31:02.14  なるほどね。
C4969  04:31:02.22–04:31:03.42  動かすだけ、これを。
H5213  04:31:02.40–04:31:04.08  動かすだけ、これを。
C4970  04:31:04.62–04:31:05.34  OKOKOK。
H5214  04:31:04.72–04:31:06.80  ok ok ok 要は道を開けるってことでしょ?
C4971  04:31:05.34–04:31:06.86  要は道を開けるってことでしょ?
C4972  04:31:06.86–04:31:07.50  そうそうそう。
H5215  04:31:06.88–04:31:07.52  あ、そうそうそう。
C4973  04:31:07.50–04:31:09.02  ああ、いけるのバイクだから。
H5216  04:31:07.93–04:31:12.33  ああ、バイクだから、あ、はいはいはいはいまでも乗って逃げたっていい、
C4974  04:31:09.02–04:31:10.62  ああ、はいはいはいはい。
C4975  04:31:10.62–04:31:12.06  まあ、でも乗って逃げたっていい。
C4976  04:31:12.22–04:31:13.10  あ、いや、無理だわ。
H5217  04:31:12.33–04:31:13.77  あ、いや、無理だわ。
C4977  04:31:14.08–04:31:14.80  多分出れないわ。
H5218  04:31:14.17–04:31:15.21  多分出れないわ。
C4978  04:31:15.28–04:31:18.72  え、運転席座った時点で結構もう死に死じゃない。
H5219  04:31:15.29–04:31:19.13  え、運転席座った時点で、結構もう死に死じゃない?
C4979  04:31:19.12–04:31:21.20  なんかでもペッパーさんよく大丈夫って言ってた。
H5220  04:31:19.29–04:31:19.93  なんかでもペ
H5221  04:31:19.93–04:31:21.53  ッパーさんよく大丈夫って言ってた
C4980  04:31:22.00–04:31:22.72  ええ。
C4981  04:31:22.80–04:31:27.84  だから多分ここにそもそもだから入られないように屋上配置してるから。
H5222  04:31:23.21–04:31:27.93  多分ここにそもそもだから入られないように屋上配置してるから。
H5223  04:31:28.01–04:31:29.85  ああ、はいはいはいそうなるほどね。
C4982  04:31:28.64–04:31:29.52  ああ、なるほどね。
C4983  04:31:29.52–04:31:34.08  うん、屋上が生きてればここに張り付かれてないよねっていうあれなんだと思う。
H5224  04:31:30.17–04:31:34.65  屋上が生きてればここに張り付かれてないよねっていうあれなんだと思う。
C4984  04:31:34.80–04:31:36.08  今の爆発大丈夫ですか。
H5225  04:31:34.97–04:31:35.13  今
H5226  04:31:35.13–04:31:36.25  の爆発大丈夫ですか?
C4985  04:31:36.48–04:31:37.12  はい、借ります。
H5227  04:31:36.57–04:31:37.53  はい、借ります。
C4986  04:31:39.60–04:31:40.80  あ、恨みちゃんあれだったわ。
H5228  04:31:39.73–04:31:41.09  あ、裏目ちゃん、あれだったわ。
C4987  04:31:41.20–04:31:46.08  あの中のご、あの通路が通路にぐり投げられたら。
H5229  04:31:41.25–04:31:42.45  あの、中の、あの
H5230  04:31:43.57–04:31:48.13  通路が通路にぐれ投げられたら、えっと、ゴーカートまで一緒に、
C4988  04:31:46.48–04:31:52.80  えっとゴーカートまで一緒に、あの爆発する誘爆して爆発するから爆発したらパント
H5231  04:31:48.13–04:31:52.77  あの、爆発する、誘爆して爆発するから、爆発したらパント
H5232  04:31:53.41–04:31:56.93  で、パンと詰めたらそう、バックでパント詰めて、
C4989  04:31:53.44–04:31:56.56  でパント詰めたらそうバックでパント詰めて
C4990  04:31:56.80–04:32:00.40  パント詰めたらこっちからは打たないドア開いちゃうからあっち側に
H5233  04:31:56.93–04:31:59.97  パンと詰めたら、こっちからは打たない、ドア開いちゃうから、
H5234  04:31:59.97–04:32:04.37  あっち側にオッケー入ってきたところを打つってことそうなんかグレ投げてきたり、
```

#### T04:32

```text
C4991  04:32:01.04–04:32:04.24  入ってきたところを打つってことそう何かグレ投げてきたり、
C4992  04:32:04.24–04:32:09.36  あのパントにグレ投げてきて爆発させてきたりしたらもうあとは武器構えて打った方がいい
H5235  04:32:04.37–04:32:05.33  あの、パントに
H5236  04:32:05.33–04:32:07.73  グレ投げてきて、爆発させてきたりしたら、
H5237  04:32:07.73–04:32:09.81  もうあとは武器構えて打った方がいいみたいな。
C4993  04:32:09.36–04:32:11.84  みたいなOK分かったうん
H5238  04:32:10.53–04:32:11.65  okわかったこれでこうやって
H5239  04:32:12.45–04:32:12.85  隙間から
C4994  04:32:12.88–04:32:18.00  そうそうそうそうそうそうそうそうOK頑張りますちょっと白薬取ってくる私はい
H5240  04:32:15.41–04:32:16.21  ok頑張ります。
H5241  04:32:16.29–04:32:17.81  ちょっと白薬取ってくる私。
H5242  04:32:17.89–04:32:21.25  はい、取れるだけでいい。
C4995  04:32:19.60–04:32:20.64  取れるだけでいい?
C4996  04:32:21.78–04:32:22.26  うん
C4997  04:32:24.02–04:32:24.50  いけそう
C4998  04:32:25.86–04:32:27.86  ちょっと白薬取って病院行ってきます
H5243  04:32:26.05–04:32:28.21  ちょっと白薬取って病院行ってきます。
C4999  04:32:29.62–04:32:30.26  いってらっしゃい
H5244  04:32:29.81–04:32:30.77  行ってらっしゃい。
C5000  04:32:32.18–04:32:36.66  出張ごはん呼ぼうかなあっあるよあげようかえっいいですか
H5245  04:32:32.53–04:32:33.89  出張ご飯呼ぼうかな。
H5246  04:32:33.97–04:32:34.77  あれあるよ。
H5247  04:32:34.85–04:32:35.65  あげようか。
H5248  04:32:35.73–04:32:36.93  え、いいですか?
H5249  04:32:37.01–04:32:38.77  呼びましたちょっとトイレに行ってきます。
C5001  04:32:37.62–04:32:41.78  ちょっとトイレに行ってきますうちえっ浦見さんあれ一応呼んでくれてるらしいあの
H5250  04:32:39.24–04:32:41.48  え、浦野さん、あれ、一応呼んでくれてるらしい。
H5251  04:32:41.56–04:32:41.88  あの、
C5002  04:32:41.94–04:32:42.66  ありがとうございます
H5252  04:32:42.52–04:32:42.84  やりましょう
H5253  04:32:43.48–04:32:47.08  救急本当にokと白薬だけ取ってくるわ。
C5003  04:32:43.94–04:32:46.58  ホントにOK白薬だけ取ってくるわ
C5004  04:32:47.06–04:32:51.78  めいちゃん私のあげる私使わないから2個あるOKOKじゃあ戻るありがとう
H5254  04:32:47.16–04:32:48.44  めいちゃん、私のあげる。
H5255  04:32:48.60–04:32:51.32  私使わないから2個ある ok ok じゃあ戻る。
H5256  04:32:51.40–04:32:52.20  ありがとう。
C5005  04:32:54.42–04:32:55.60  EMPラム1個
H5257  04:32:54.68–04:32:56.84  emp ラム1個持ってるけど、いる
C5006  04:32:57.60–04:33:03.04  何個かあった方がいいと思うから、やっぱそこ取ってくるはすぐだからランもトイレ
H5258  04:32:57.80–04:33:01.24  何個かあった方がいいと思うから、やっぱそこ取ってくるわ。
```

#### T04:33

```text
H5259  04:33:01.32–04:33:01.96  すぐだから。
H5260  04:33:02.28–04:33:03.24  ラムトイレ。
C5007  04:33:13.20–04:33:14.48  ランちゃんあんまつけてる?
H5261  04:33:13.45–04:33:14.97  んちゃん、あんまつけてる?
C5008  04:33:15.68–04:33:16.32  もうつけていい?
H5262  04:33:15.77–04:33:16.65  もうつけていい?
C5009  04:33:16.96–04:33:17.84  まだつけてない?
H5263  04:33:17.13–04:33:18.09  まだつけてない?
C5010  04:33:18.16–04:33:19.84  うん、まだつけてない裏目取りに行った?
H5264  04:33:18.17–04:33:19.05  うん、まだつけてない。
H5265  04:33:19.13–04:33:20.49  裏目取りに行った?
C5011  04:33:20.56–04:33:25.44  取りに行ったよやると思ったねそうだね今のグリーンの照明が切れちゃったから1個持って
H5266  04:33:20.65–04:33:21.77  取りに行ったよ。
H5267  04:33:21.93–04:33:22.25  やるぞ
H5268  04:33:23.45–04:33:26.09  グリーンの賞味期限が切れちゃったから、1個もらってきてもらっていい?
C5012  04:33:25.44–04:33:25.92  きてもらっていい?
C5013  04:33:26.24–04:33:27.60  OKOK1個で大丈夫?
H5269  04:33:26.41–04:33:28.01  オッケー、オッケー、1個で大丈夫?
C5014  04:33:28.01–04:33:29.12  うん、であと
H5270  04:33:28.09–04:33:29.21  うん、で、あと
C5015  04:33:30.35–04:33:30.52  あっ
C5016  04:33:38.28–04:33:41.00  ごめん緑番消えてるんだけど、これ誰だっけ?
H5271  04:33:38.54–04:33:41.42  ごめん、緑版消えてるんだけど、これ誰だっけ?
H5272  04:33:43.50–04:33:44.94  あ、それ俺だよ。
C5017  04:33:43.56–04:33:47.64  あっそれ俺だよあっごめんこれティーチャーそっちで緑番だってあと
H5273  04:33:45.26–04:33:47.90  あ、ごめん、これ、ピチャー、そっちで緑版だっけ?
C5018  04:33:48.68–04:33:49.56  緑だって
H5274  04:33:48.86–04:33:49.66  あと緑だって
C5019  04:33:50.84–04:33:52.12  えっ何の薬が欲しいの?
H5275  04:33:51.42–04:33:52.70  何の薬が欲しいの?
C5020  04:33:52.52–04:33:58.12  白と緑できた方が早くねあっ確かに買ってくるわ
H5276  04:33:52.86–04:33:53.98  白と緑。
H5277  04:33:55.42–04:33:56.78  できた方が早くね?
H5278  04:33:57.10–04:33:58.78  あ、確かに買ってくるわ。
C5021  04:33:59.24–04:34:01.72  パルクールできないくせに白多めにちょっと買ってきて、
H5279  04:33:59.42–04:34:00.62  パルクールできないくせに。
```

#### T04:34

```text
H5280  04:34:00.78–04:34:02.94  白を多めにちょっと買ってきて、俺のもじゃあ。
C5022  04:34:01.72–04:34:06.66  俺のもじゃあ聞く聞くききくきく
C5023  04:34:07.70–04:34:08.66  どこに入っていくんだろう?
H5281  04:34:07.79–04:34:09.39  な、どこに入っていくんだろう。
C5024  04:34:13.46–04:34:15.22  設定しないと入ってないんじゃない?
H5282  04:34:13.71–04:34:15.23  設定しないと入ってないんじゃない?
H5283  04:34:15.87–04:34:18.59  多分設定してないやえ違うよ。
C5025  04:34:17.62–04:34:20.58  えっ違うよそもそもパルクールできてるやんえっ?
H5284  04:34:18.67–04:34:20.59  そもそもパルクールできてるやん
C5026  04:34:21.30–04:34:23.62  スライディングできてるんだったらできるよ。
H5285  04:34:21.47–04:34:24.67  スライディングできてるんだったらできるよえっ違う、
C5027  04:34:24.10–04:34:24.82  え、違う、来て。
H5286  04:34:24.67–04:34:25.23  来て。
C5028  04:34:25.22–04:34:25.38  うん。
H5287  04:34:25.31–04:34:32.99  うん、ホテル
H5288  04:34:34.91–04:34:36.03  からのパワーはもらった方がいい。
H5289  04:34:41.91–04:34:44.07  もう車線切って、こっち側に集中ってこと
```

#### T04:35

```text
C5029  04:35:20.48–04:35:22.32  他に薬系欲しい人いない?
H5290  04:35:20.76–04:35:22.60  他に薬系欲しい人いない?
C5030  04:35:22.48–04:35:23.20  今いるけど
H5291  04:35:22.68–04:35:23.40  今いるけど
C5031  04:35:26.16–04:35:27.76  白1個だけ欲しいです。
H5292  04:35:26.28–04:35:28.04  白1個だけ欲しいです
C5032  04:35:29.20–04:35:29.76  OKです
H5293  04:35:29.32–04:35:30.36  okです。
C5033  04:35:31.83–04:35:31.92  来
C5034  04:35:39.92–04:35:40.32  てるよ
H5294  04:35:39.97–04:35:41.01  来てるよ。
C5035  04:35:55.78–04:35:58.66  あっすいません、もう一人お願いします
H5295  04:35:55.89–04:35:56.29  あ、
H5296  04:35:56.93–04:35:57.73  すいません。
H5297  04:35:57.81–04:35:59.25  もう一人お願いします。
C5036  04:35:59.78–04:36:00.50  のんちゃん
H5298  04:35:59.89–04:36:00.85  のんちゃん。
```

#### T04:36

```text
H5299  04:36:07.16–04:36:09.88  たやの、あの、さやの足ね、あの、柔らかかったから、
C5037  04:36:07.30–04:36:13.06  大丈夫かやの足ねやわらかかったから、ちょっとだけで大丈夫だったよ治ってますよね
H5300  04:36:09.88–04:36:11.40  ちょっとだけで大丈夫だったよ。
H5301  04:36:11.56–04:36:12.28  治ってないの?
H5302  04:36:12.60–04:36:13.00  治ってますよね
H5303  04:36:14.36–04:36:15.16  見えますね。
C5038  04:36:15.22–04:36:15.86  ありがとうございます。
H5304  04:36:15.32–04:36:15.96  ありがとうございます。
C5039  04:36:15.94–04:36:21.10  ちょっと待ってくださいもしもしこちらサクサクの皆さんお疲れさまですはいうるせえこいつ
H5305  04:36:16.12–04:36:17.00  ちょっと待ってください。
H5306  04:36:17.08–04:36:18.52  はい、もしもし、こちらさくさんカノです。
H5307  04:36:18.60–04:36:19.32  お疲れ様です。
H5308  04:36:19.40–04:36:19.72  はい。
H5309  04:36:20.20–04:36:21.16  うるせえごめんなさい
C5040  04:36:22.62–04:36:25.18  あっありがとう千草さんありがとうでどうしたの?
H5310  04:36:22.68–04:36:24.68  ありがとう、ちぐささん、ありがとう。
H5311  04:36:24.76–04:36:25.64  で、どうしたの?
C5041  04:36:25.58–04:36:28.62  ごめんねごめんね何か車の音す
H5312  04:36:25.72–04:36:26.20  ごめんね
H5313  04:36:26.84–04:36:29.16  ごめんねなんか車の落とす。
C5042  04:36:30.06–04:36:30.22  あ
H5314  04:36:30.68–04:36:31.24  もう大丈夫そう。
C5043  04:36:32.14–04:36:32.46  りがとうございます
H5315  04:36:32.14–04:36:32.62  ありがとうございます
C5044  04:36:35.98–04:36:36.38  よいしょ
H5316  04:36:36.14–04:36:37.18  よいしょ。
C5045  04:36:37.74–04:36:38.86  僕っすねはい
H5317  04:36:37.98–04:36:38.70  僕っすね。
H5318  04:36:38.78–04:36:39.42  はい。
C5046  04:36:43.02–04:36:46.78  これラムのバイク中に入れててもいいかなワンチャン脱出
H5319  04:36:43.10–04:36:47.18  これ、ラムのバイク中に入れててもいいかなワンチャン脱出。
C5047  04:36:47.90–04:36:49.02  今入れれるか?
H5320  04:36:48.14–04:36:49.42  今入れれるか?
H5321  04:36:49.50–04:36:51.66  もうさ確かにもう入んないか。
C5048  04:36:49.82–04:36:52.46  確かにもう入んないか入れとくんだったら、
H5322  04:36:51.74–04:36:54.14  入れとくんだったら、ちょっと入れるか?
C5049  04:36:52.46–04:36:53.58  ちょっと入れるか
C5050  04:36:54.78–04:36:57.50  えっとホテルホテル側の
H5323  04:36:54.94–04:36:58.06  えっと、ホテルホテル側の。
```

#### T04:37

```text
C5051  04:37:00.54–04:37:00.78  うん
C5052  04:37:02.38–04:37:05.18  うんうんうん玉なくなる
C5053  04:37:07.50–04:37:08.70  あっ1個で大丈夫?
H5324  04:37:07.90–04:37:09.10  1個で大丈夫?
C5054  04:37:09.34–04:37:12.70  23上の左壁をうまく使いながらあっホントに?
H5325  04:37:09.50–04:37:11.90  23上の左壁をうまく使いながら。
H5326  04:37:12.38–04:37:13.02  あ、本当に?
C5055  04:37:13.34–04:37:18.86  OKOKじゃあ即上の説明してる間に病院行こうケガしてたらケガしてたよな、
H5327  04:37:13.42–04:37:14.22  オッケー、オッケー、大丈夫。
H5328  04:37:14.38–04:37:17.74  速上の説明してる間に病院行こう怪我してたらや、
H5329  04:37:18.30–04:37:19.50  怪我してたよな、最後う
C5056  04:37:18.86–04:37:19.50  最後うち
H5330  04:37:19.50–04:37:20.06  ち。
C5057  04:37:27.48–04:37:30.28  遠い遠いようででも近いか直線だから
H5331  04:37:27.74–04:37:30.78  遠い、遠いようで、でも近いか、直線だから。
C5058  04:37:37.80–04:37:41.24  おお危ないラムチだっけホワイト欲しいって言ったの
H5332  04:37:38.18–04:37:39.38  お危ない?
H5333  04:37:39.70–04:37:40.26  タムチだっけ?
H5334  04:37:40.34–04:37:41.54  ホワイト欲しいって言ったの
C5059  04:37:42.52–04:37:43.00  さあ
H5335  04:37:42.66–04:37:42.98  さあ
```

#### T04:38

```text
C5060  04:38:16.70–04:38:17.66  おらなくね、誰も。
H5336  04:38:16.82–04:38:18.34  おらなくね、誰も。
C5061  04:38:20.62–04:38:21.02  おらん。
H5337  04:38:20.74–04:38:21.22  おらん
C5062  04:38:24.22–04:38:25.10  忙しいんか。
H5338  04:38:24.42–04:38:25.70  忙しいんか。
C5063  04:38:26.08–04:38:30.64  一応屋上組で弾なんか心持たない人いないよね
H5339  04:38:26.34–04:38:30.58  一応、屋上組で、弾なんか心もたない人いないよね。
C5064  04:38:32.88–04:38:34.96  何発持ってる何発?
H5340  04:38:33.14–04:38:34.18  パス持ってる。
H5341  04:38:34.66–04:38:35.38  何発?
H5342  04:38:35.70–04:38:37.06  あ、1000。
C5065  04:38:36.24–04:38:36.56  1000
C5066  04:38:37.84–04:38:39.36  これは医者が乗っていますか?
H5343  04:38:38.02–04:38:39.46  これは医者が乗っていますか?
H5344  04:38:39.54–04:38:40.66  これ500なんだけど、ちょっと。
C5067  04:38:40.64–04:38:41.92  お医者さんは乗ってますか?
H5345  04:38:40.74–04:38:42.02  お医者さんは乗ってますか?
H5346  04:38:42.10–04:38:45.06  かなり乗ってますよ。
C5068  04:38:42.16–04:38:43.28  乗ってますね
C5069  04:38:45.76–04:38:51.36  お医者さんもみんなギャンブル行ってんじゃねえよ俺持ってくるからさありがとう
H5347  04:38:45.86–04:38:48.10  お医者さんみんなギャンブル行ってんじゃねえよ。
H5348  04:38:48.18–04:38:50.10  俺と俺と俺も行ってんのか
H5349  04:38:50.98–04:38:51.30  ありがとう
C5070  04:38:52.80–04:38:54.56  あっ救急隊を呼ぶチン
C5071  04:38:55.68–04:38:56.40  チン
C5072  04:38:58.00–04:39:00.66  そうってかさ、マジすごいなと思ったあの、
H5350  04:38:58.42–04:38:59.94  てかさ、マジすごいなと思った。
```

#### T04:39

```text
H5351  04:39:00.77–04:39:01.97  あのライト君の
C5073  04:39:01.06–04:39:02.42  ライト君の件のこととか、
C5074  04:39:04.10–04:39:09.70  その、受験に対して、例えばさ、グヌヌって、
H5352  04:39:04.69–04:39:06.69  50分になったら配信してほしい
H5353  04:39:07.49–04:39:07.65  とか
H5354  04:39:08.61–04:39:13.17  例えばさ、自分ってライト君のことをお前言ったらちょっといじったよ
C5075  04:39:10.10–04:39:12.98  ライト君のことを言ったら、ちょっといじったや
C5076  04:39:14.26–04:39:14.89  ん。
C5077  04:39:14.90–04:39:15.14  で、
C5078  04:39:18.58–04:39:21.37  いじってさ、しかも女やん、グヌヌ。
H5355  04:39:18.77–04:39:20.61  いじってさ、しかも女やんぐるな
C5079  04:39:21.38–04:39:25.22  なのになんかすごいさ、引用率とかでさ、すごいなんかいじってくれて、
H5356  04:39:21.65–04:39:24.29  のになんかすごいさイオリツイとかでさ、
H5357  04:39:24.29–04:39:27.49  すごいなんかいじってくれてありがとうありがとうございますみたいな
C5080  04:39:26.10–04:39:27.38  ありがとうございますみたいな。
C5081  04:39:28.58–04:39:33.54  これ、病院、すいません、ちょっと早めにお願いしてもらってもいいですか?
H5358  04:39:28.83–04:39:33.39  これ、病院すいません、ちょっと早めに口をお願いしてもらってもいいですか
H5359  04:39:34.03–04:39:36.19  ちょっと、あの、お二人も待ってるんですけど、
C5082  04:39:34.04–04:39:35.64  ちょっとあのお二人も待ってるんですけど、
H5360  04:39:36.19–04:39:36.35  ちょっと
C5083  04:39:36.20–04:39:38.60  ちょっと急いでて、ありがとうございます。
H5361  04:39:37.23–04:39:38.91  急いでてありがとうございます。
C5084  04:39:39.56–04:39:40.20  ありがとうございます。
H5362  04:39:39.87–04:39:40.83  ありがとうございます。
H5363  04:39:53.55–04:39:54.51  屋上来ました。
H5364  04:39:59.03–04:39:59.27  o k
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 04:40–04:50

[04:40](#t0440) · [04:41](#t0441) · [04:42](#t0442) · [04:43](#t0443) · [04:44](#t0444) · [04:45](#t0445) · [04:46](#t0446) · [04:47](#t0447) · [04:48](#t0448) · [04:49](#t0449)

#### T04:40

```text
C5085  04:40:03.32–04:40:05.72  うちパラゴンって車屋に置きっぱなしだったっけ?
H5365  04:40:03.59–04:40:06.39  スプラゴンって車屋に置きっぱなしだったっけ?
C5086  04:40:13.02–04:40:16.22  屋上配置も行ける人正面玄関来てくれたらヘリ乗せます
H5366  04:40:13.11–04:40:16.55  屋上配置も行ける人正面玄関来てくれたらヘリ乗せます。
C5087  04:40:22.30–04:40:24.38  今弾取りに行ってるんで戻ります。
H5367  04:40:22.63–04:40:25.43  弾取りに行ってるんで、戻りまんゆっくりで大丈夫で。
C5088  04:40:24.38–04:40:25.34  ゆっくりで大丈夫だよ。
C5089  04:40:25.34–04:40:27.58  誰かこのトラック見るの変わってくれたら
H5368  04:40:25.51–04:40:27.83  誰かこのトラック見るの変わってくれたら
C5090  04:40:28.54–04:40:32.38  上行ける奥とクリッツさんこれ8発あるし大丈夫だな
H5369  04:40:28.79–04:40:30.07  上行けるオクトクリスさん。
H5370  04:40:30.79–04:40:33.19  500発あるし、大丈夫だな。
C5091  04:40:34.13–04:40:34.22  フ
C5092  04:40:37.98–04:40:38.54  フフフ
C5093  04:40:39.98–04:40:44.46  今全体的にあのごめん聞いてほしいんだけどペッパーさんに
H5371  04:40:40.15–04:40:43.43  今、全体的に、あの、ごめん、聞いてほしいんだけど、
H5372  04:40:43.43–04:40:48.47  ペッパーさんに、あの、教えてもらって、あともう教えてもらうっていうか、
C5094  04:40:44.70–04:40:49.02  あの教えてもらってあともう教えてもらうっていうか心配な人いない
H5373  04:40:48.47–04:40:49.67  心配な人いない?
C5095  04:40:50.14–04:40:53.90  自分何したらいいんだろうみたいな人がいたらもうペッパーさん切り上げちゃうから
H5374  04:40:50.31–04:40:52.47  自分何したらいいんだろうみたいな人がいたら、
H5375  04:40:52.47–04:40:55.03  もうペッパーさん切り上げちゃうから、今だよ、
C5096  04:40:54.22–04:40:58.54  今だよ聞くなら大丈夫大丈夫です大丈夫です大丈夫もう
H5376  04:40:55.03–04:40:55.51  聞くなら。
H5377  04:40:55.59–04:40:56.15  大丈夫。
H5378  04:40:56.23–04:40:56.71  大丈夫です。
H5379  04:40:56.79–04:40:57.59  大丈夫です。
H5380  04:40:57.91–04:40:59.11  大丈夫、もう。
C5097  04:40:59.58–04:41:02.86  大丈夫いないでいいねありがとうって言っといてほしいありがとうございます
H5381  04:40:59.59–04:41:00.07  大丈夫だ。
```

#### T04:41

```text
H5382  04:41:00.15–04:41:00.79  いないで、いいね。
H5383  04:41:01.43–04:41:02.47  ありがとうって言っといてほしい。
H5384  04:41:02.55–04:41:02.79  ありがとうございます
C5098  04:41:03.50–04:41:05.90  はい了解こっちもありがとうってお願いします
H5385  04:41:03.59–04:41:04.31  はい了解。
H5386  04:41:04.39–04:41:06.15  うちもありがとうってお願いします
C5099  04:41:09.90–04:41:13.36  はっ何かパンクするブー急にめっちゃパンクしてんだけど、
H5387  04:41:09.99–04:41:10.31  は?
H5388  04:41:10.39–04:41:11.51  なんかパンクしてブー
H5389  04:41:12.23–04:41:13.43  急にめっちゃパンクしてんだけど。
C5100  04:41:13.36–04:41:13.68  まあいいや。
H5390  04:41:13.51–04:41:14.39  まあいいや。
C5101  04:41:17.44–04:41:19.12  橋まで行けりゃ何でもいい。
H5391  04:41:17.59–04:41:19.67  パシまで行けりゃ何でもいい。
C5102  04:41:22.88–04:41:24.08  橋過ぎたくね、これ。
H5392  04:41:23.03–04:41:24.71  パシ過ぎたくねこれ。
C5103  04:41:26.96–04:41:30.56  あ、まあ、心もとない人、あの稲見のヘリの前に来て渡す、
H5393  04:41:27.19–04:41:31.51  弾心もとない人、あの稲見のヘリの前に来て渡す俺は。
C5104  04:41:30.56–04:41:30.88  俺は。
C5105  04:41:33.04–04:41:34.32  すみません、俺ら一応トラック。
C5106  04:41:34.40–04:41:35.28  どうしたんだ、こいつ。
H5394  04:41:34.58–04:41:35.38  どうしたんだこいつ
C5107  04:41:36.40–04:41:38.72  うちがいない間に何か怪我を負ったのか。
H5395  04:41:36.58–04:41:38.98  うちがいない間に何か怪我を負ったのか
C5108  04:41:41.68–04:41:44.16  ね、いません、うちさ、ちょっと配置ついちゃったからさ、
H5396  04:41:42.90–04:41:47.30  さ、ちょっと配置づいちゃったからさ、うちの分300上来る時に買ってきてもらっていい?
C5109  04:41:44.16–04:41:45.12  うちの分三百。
C5110  04:41:45.68–04:41:46.24  上来る時に。
C5111  04:41:47.52–04:41:48.48  スライディングで入ればいい。
C5112  04:41:48.88–04:41:49.52  ああ、オッケー。
H5397  04:41:48.98–04:41:50.02  ああ、オッケー。
C5113  04:41:50.16–04:41:50.64  ありがとう。
H5398  04:41:50.42–04:41:52.74  ありがとうだろこのメカニック呼ぶかこれ。
C5114  04:41:51.04–04:41:52.24  メカニック呼ぶか、これ。
C5115  04:41:53.52–04:41:56.16  出張メカニック呼ぶけど、欲しい人いる?
H5399  04:41:53.70–04:41:56.26  出張メカニック呼ぶけど、欲しい人いる?
C5116  04:41:56.16–04:41:56.56  誰か。
H5400  04:41:56.34–04:41:57.14  誰か。
C5117  04:41:57.28–04:41:57.84  ありがとう
H5401  04:41:59.06–04:42:01.70  ミック始めたタイミング。
C5118  04:41:59.68–04:42:00.08  ございます。
```

#### T04:42

```text
C5119  04:42:00.80–04:42:01.52  ああ、オッケー。
C5120  04:42:01.52–04:42:01.68  ありがとう。
H5402  04:42:02.09–04:42:02.81  おそらくおそらく
C5121  04:42:02.24–04:42:02.32  お
C5122  04:42:03.52–04:42:04.95  そらく、
C5123  04:42:06.16–04:42:06.48  おそ
C5124  04:42:07.76–04:42:08.56  らく。
H5403  04:42:07.85–04:42:08.49  俺が500
C5125  04:42:10.56–04:42:10.80  うん。
C5126  04:42:19.30–04:42:20.42  ミミさん中来れます?
H5404  04:42:19.37–04:42:20.97  ミリさん、中来れます?
C5127  04:42:32.66–04:42:36.42  はいもしもしすいません出張メカニックお願いできますか?
H5405  04:42:32.71–04:42:33.75  はい、もしもし。
H5406  04:42:33.83–04:42:36.63  すいません、出張メカニックお願いできますか?
C5128  04:42:36.58–04:42:42.58  あっ大丈夫ですよ大丈夫ですよ7089お願いします
H5407  04:42:36.79–04:42:37.67  あ、大丈夫ですよ。
H5408  04:42:38.87–04:42:41.03  えっと、7089
H5409  04:42:41.83–04:42:42.71  お願いします。
H5410  04:42:42.79–04:42:44.87  ありがとうございます7089で。
C5129  04:42:43.06–04:42:47.86  7089ではいお願いしますすい
H5411  04:42:44.95–04:42:45.51  はい。
H5412  04:42:45.59–04:42:46.95  はい、お願いします。
H5413  04:42:47.03–04:42:47.67  すいません。
C5130  04:42:49.62–04:42:50.50  ませんはいはい
H5414  04:42:49.91–04:42:50.95  はいはい。
C5131  04:42:52.40–04:42:54.32  ウルハさん達バイク詰めたりする?
H5415  04:42:52.55–04:42:54.55  ウルハさんたち、バイク詰めたりする?
C5132  04:42:54.40–04:42:55.68  うちらは詰めたんだけど。
H5416  04:42:54.63–04:42:56.31  うちら詰めたんだけど。
C5133  04:42:57.68–04:42:58.48  逃走用の?
H5417  04:42:57.91–04:42:59.03  逃走用の?
C5134  04:42:59.52–04:43:01.44  そうなんかね。
H5418  04:42:59.67–04:42:59.83  そう
```

#### T04:43

```text
H5419  04:43:00.79–04:43:02.79  なんかね、逃走の時
C5135  04:43:01.44–04:43:04.96  逃走の時忘れてたな。
H5420  04:43:04.33–04:43:08.57  あ、忘れてたななんか7088の隣ぐらいに、
C5136  04:43:04.96–04:43:12.48  なんか7088の隣ぐらいにあの隠し車隠しておくといいみたいな話をしてた。
H5421  04:43:08.73–04:43:13.05  あの、隠し車隠しておくといいみたいな話をしてた。
C5137  04:43:13.76–04:43:15.12  ああ、オッケー。
H5422  04:43:14.01–04:43:18.41  ああ、okじゃあ、まあ、こっち正面組2人はバイク入れたから、
C5138  04:43:15.12–04:43:18.00  じゃあまあこっち正面組2人はバイク入れたから、
C5139  04:43:18.00–04:43:22.56  そっちはそっちでどっちでもいいけど、一応共有あオッケーオッケーオッケー。
H5423  04:43:18.41–04:43:21.69  そっちはそっちでどっちでもいいけど、一応共有。
H5424  04:43:21.77–04:43:23.85  あ、okokokうち大丈夫。
C5140  04:43:22.56–04:43:23.36  うち大丈夫?
H5425  04:43:24.33–04:43:26.01  あ、じゃあ私ももせちゃん
C5141  04:43:24.36–04:43:28.36  じゃあ私ものせちゃんと同じところに隠しとこうかな了解
H5426  04:43:26.01–04:43:28.09  と同じところに隠しとこうかな。
H5427  04:43:28.41–04:43:29.21  了解。
C5142  04:43:37.80–04:43:40.60  ヘリの中でさ弾の受け渡しってできる。
H5428  04:43:37.94–04:43:40.74  さ、ヘリの中でさ、弾の受け渡しってできる?
C5143  04:43:40.60–04:43:43.64  ごめんクラウン下からクラウンに届かないこといました
H5429  04:43:40.82–04:43:44.34  ごめん、クラウン下からクラウンに届かないこといました。
C5144  04:43:46.92–04:43:50.12  コロンさんに弾300渡すのっていける?
H5430  04:43:47.22–04:43:50.42  コロンコロンさんに弾300渡すのっていける?
C5145  04:43:50.92–04:43:52.20  何めっちゃ渡してるからさ
H5431  04:43:51.30–04:43:52.66  めっちゃ渡してるから。
C5146  04:43:53.40–04:43:55.96  っきの渡してもらっていいじゃんありがとう
H5432  04:43:53.46–04:43:54.66  さっきの渡してもらっていいじゃん。
H5433  04:43:55.46–04:43:56.58  ありがとう。
C5147  04:43:58.54–04:44:05.34  渡します成功しなくてもやった段取りを遂行するとこまでいけたらいいな。
H5434  04:43:58.66–04:43:59.46  渡します。
```

#### T04:44

```text
H5435  04:44:00.02–04:44:05.70  ま、成功しなくても、やった段取りを遂行するとこまで行けたらいいな。
C5148  04:44:07.02–04:44:08.22  成功するしないは
H5436  04:44:07.35–04:44:08.63  成功するしないは
C5149  04:44:09.50–04:44:11.02  その先の話だからね
H5437  04:44:09.75–04:44:11.43  その先の話だからね
C5150  04:44:14.38–04:44:16.22  のせちゃんってもう車置いてある?
H5438  04:44:14.71–04:44:16.39  せちゃんってもう車置いてある?
C5151  04:44:16.22–04:44:16.62  隠した?
H5439  04:44:16.47–04:44:17.27  隠した?
C5152  04:44:17.34–04:44:20.78  うんうん今ね何かタイヤがパンクしてたからメカニック組んでる
H5440  04:44:17.51–04:44:21.19  うん、今ねなんかタイヤがパンクしてたからメガネ組んでる。
C5153  04:44:21.26–04:44:24.14  あっOKOKじゃあ一緒に隠すわうん
H5441  04:44:21.27–04:44:23.83  あ、オッケーオッケーじゃ一緒に隠すわ。
H5442  04:44:23.91–04:44:24.23  うん
C5154  04:44:29.42–04:44:29.90  生きてる?
H5443  04:44:29.59–04:44:30.39  生きてる?
H5444  04:44:49.98–04:44:50.38  さあささん
C5155  04:44:57.80–04:44:59.96  別にメイズも無駄だったと思わないしな。
H5445  04:44:58.06–04:45:00.14  別にメイズも無駄だったと思わないしな。
C5156  04:44:59.96–04:45:03.24  うちあそこを初めてメイズの中入ったから。
```

#### T04:45

```text
H5446  04:45:00.22–04:45:06.06  うちあそこ初めてメイズの中入ったから、ああいう感じねってなったし。
C5157  04:45:03.72–04:45:05.88  ああいう感じねってなったし。
C5158  04:45:08.28–04:45:13.64  まあただ思考回数が稼げないからこうやって聞かなきゃいけないだけで、
H5447  04:45:08.40–04:45:09.12  ま、ただ
H5448  04:45:10.08–04:45:14.24  思考回数が稼げないから、こうやって聞かなきゃいけないだけで、
C5159  04:45:15.08–04:45:16.68  全然無駄じゃなかったと思う。
H5449  04:45:15.20–04:45:17.12  全然無駄じゃなかったと思う。
C5160  04:45:18.20–04:45:24.04  これがねあと10回イメージできますよだったらもっとゆっくりやる時間もあるんだけど、
H5450  04:45:18.40–04:45:21.28  これがね、あと10回イメージできますよだったら、
H5451  04:45:21.92–04:45:24.72  もっとゆっくりやるじし、時間もあるんだけど、
C5161  04:45:25.00–04:45:26.04  そういうわけじゃないからね。
H5452  04:45:25.20–04:45:26.64  そういうわけじゃないからね。
C5162  04:45:31.08–04:45:34.20  うち7089って言ってたよねちゃんと。
H5453  04:45:31.20–04:45:34.72  うち7089って言ってたよね、ちゃんと。
H5454  04:45:35.52–04:45:39.76  どうしよう、違う番地言ってたら、7089って言ったような気もするし、
C5163  04:45:35.58–04:45:39.10  違う番地言ってたら7089って言ったような気もするし
C5164  04:45:40.22–04:45:42.22  言い間違えたかもしれないはい
H5455  04:45:40.40–04:45:42.00  言い間違えたかもしれない。
H5456  04:45:42.08–04:45:42.40  はい
C5165  04:45:48.14–04:45:49.98  じゃあラムが先に出て
H5457  04:45:49.12–04:45:50.48  ラナが先に出て
C5166  04:45:51.58–04:45:53.26  出たりしてあげた方がいいですか。
H5458  04:45:51.68–04:45:53.76  出たりしてあげた方がいいですか?
C5167  04:45:54.22–04:45:55.42  それでもいい
H5459  04:45:54.56–04:45:55.92  それでもいい。
H5460  04:45:57.04–04:45:58.64  ま、ちょっとうまくいくかわかんないけど、
C5168  04:45:57.10–04:46:00.62  ちょっとうまくいくか分かんないけど、じゃあそれ第一候補にしてやりますね。
H5461  04:45:58.64–04:46:01.04  じゃあそれ第1候補にしてやりますね。
```

#### T04:46

```text
C5169  04:46:00.86–04:46:01.10  うん。
H5462  04:46:01.12–04:46:01.52  うん
C5170  04:46:06.38–04:46:07.90  すいません、お願いします
H5463  04:46:06.64–04:46:08.08  すいません、お願いします。
C5171  04:46:09.32–04:46:14.28  タイヤがなくなっちゃって、急に、急にというかなんかわかんない、
H5464  04:46:09.52–04:46:14.48  タイヤがなくなっちゃって、急に、急にというかなんかわかんない。
C5172  04:46:14.28–04:46:16.68  誰かにいじめられたのかもしれない、見てない間に。
H5465  04:46:14.56–04:46:16.80  誰かにいじめられたのかもしれない、見てない間に。
C5173  04:46:16.68–04:46:17.64  いじめられちゃったか。
H5466  04:46:16.88–04:46:19.92  いじめられちゃったかそれは仕方ないですね。
C5174  04:46:18.36–04:46:19.40  それは仕方ないですね。
C5175  04:46:19.96–04:46:20.92  ありがとうございます。
H5467  04:46:20.08–04:46:21.20  ありがとうございます。
C5176  04:46:29.64–04:46:31.08  今何かの途中だったんですか。
H5468  04:46:29.68–04:46:31.52  今、何かの途中だったんですか?
C5177  04:46:31.72–04:46:33.48  今パシフィックの準備してます。
H5469  04:46:31.84–04:46:33.44  今、パシフィックの準備してます。
C5178  04:46:33.88–04:46:34.52  準備中か。
H5470  04:46:34.16–04:46:35.36  準備中かはい
C5179  04:46:35.00–04:46:35.32  はい。
C5180  04:46:38.04–04:46:38.99  何時からですか。
C5181  04:46:39.00–04:46:40.04  これ屋上配
H5471  04:46:39.12–04:46:41.20  これ屋上入って他に登ってない人いますか
C5182  04:46:42.44–04:46:42.84  信。
C5183  04:46:43.48–04:46:45.08  ちょっと忙しくなるか終わった後。
C5184  04:46:45.80–04:46:46.28  あ、そうですね。
H5472  04:46:46.08–04:46:47.28  そうですね、その後は忙しい
C5185  04:46:46.28–04:46:47.32  その後は忙しい。
C5186  04:46:47.32–04:46:49.96  はい、一旦締め切ります。
H5473  04:46:49.04–04:46:50.48  一旦締め切ります。
C5187  04:46:50.52–04:46:50.76  はい。
C5188  04:46:51.48–04:46:52.44  お手洗い行ってきます。
C5189  04:46:53.24–04:46:53.32  はい。
C5190  04:46:53.80–04:46:56.68  これガレマヤのトラックって大丈夫そう。
H5474  04:46:53.92–04:46:55.44  これガレマのトラックって
H5475  04:46:56.08–04:46:57.12  大丈夫そう?
```

#### T04:47

```text
C5191  04:47:00.76–04:47:01.48  二台あるよ。
H5476  04:47:00.88–04:47:01.68  2台あるよ。
C5192  04:47:01.80–04:47:03.64  これでオッケーです。
H5477  04:47:02.16–04:47:05.12  これでokです4箇所直しました。
C5193  04:47:03.64–04:47:05.16  四箇所直しました。
C5194  04:47:05.64–04:47:07.24  はい、ありがとうございました。
H5478  04:47:05.85–04:47:08.81  はい、ありがとうございました。
C5195  04:47:07.24–04:47:07.80  ありがとうございました。
C5196  04:47:08.28–04:47:09.96  またお願いします。
H5479  04:47:08.89–04:47:09.77  またお願いします
C5197  04:47:12.76–04:47:13.08  はい。
H5480  04:47:12.97–04:47:17.37  はい、すいません、もしかして修理お願いしました?
C5198  04:47:14.08–04:47:16.88  すいませんもしかして修理お願いしました?
C5199  04:47:17.44–04:47:21.84  そうお願いした大丈夫ありがとうまたお願いしますはい
H5481  04:47:17.69–04:47:19.69  そう、お願いした、大丈夫です。
H5482  04:47:19.77–04:47:21.45  ありがとう、またお願いします。
H5483  04:47:21.61–04:47:22.25  はい。
C5200  04:47:25.12–04:47:26.08  あっみんな隠してるわ
H5484  04:47:25.13–04:47:26.73  あ、みんな隠してるわ。
H5485  04:47:27.69–04:47:30.09  あれ、ウラミちゃん一緒に隠すって言ったっけ?
C5201  04:47:27.76–04:47:29.60  あれ恨みちゃん一緒に隠すって言ったっけ?
C5202  04:47:30.24–04:47:36.24  うん一緒に隠そうかなあっあのねみんなの車止まってるわあの7088の右側
H5486  04:47:30.25–04:47:31.85  うん、一緒に隠そうかな。
H5487  04:47:31.93–04:47:33.85  あ、あのね、みんなの車止まってるわ。
H5488  04:47:33.93–04:47:36.49  あの7088の右側。
C5203  04:47:37.52–04:47:40.08  うんOKOK置いとくわじゃあありがとうごめんなさい
H5489  04:47:37.72–04:47:39.08  うん、オッケー、オッケー、置いとくわ。
H5490  04:47:39.16–04:47:39.80  じゃあ、ありがとうございます。
H5491  04:47:39.88–04:47:40.28  ごめんなさい
C5204  04:47:44.96–04:47:48.24  まあここまで来るまでに生きてるかって話ここを渡るのかな
H5492  04:47:45.08–04:47:48.52  まここまで来るまでに生きてるかって話、ここを渡るのかな
C5205  04:47:49.28–04:47:51.52  渡れんのこれどさくさに紛れて
H5493  04:47:49.48–04:47:51.64  渡れんの、これどさくさに紛れて
```

#### T04:48

```text
H5494  04:48:00.28–04:48:01.08  これもカレー
C5206  04:48:00.32–04:48:00.96  これもカレー
C5207  04:48:03.60–04:48:06.32  これさっきガレージマントラックの話してる人いたよね
H5495  04:48:03.96–04:48:06.28  さっきガレージマントラックの話してる人いたよね。
C5208  04:48:14.64–04:48:15.28  あれいたよな?
H5496  04:48:14.72–04:48:16.08  あれ、いたよな。
C5209  04:48:25.60–04:48:26.48  勝手に止めていいんかな?
H5497  04:48:25.68–04:48:27.12  勝手に止めてんかな。
H5498  04:48:30.32–04:48:30.88  エイトだ。
H5499  04:48:30.96–04:48:32.32  よしなるんだ。
H5500  04:48:32.80–04:48:33.68  いい人すぎる
C5210  04:48:34.16–04:48:39.12  ガレージ前トラックの話ってさ、さっき何て言ってたか分かる?
H5501  04:48:34.32–04:48:36.80  なんかガレージマントラックの話ってさ
H5502  04:48:37.80–04:48:39.64  さっきなんて言ってたか分かる?
C5211  04:48:40.40–04:48:43.12  ガレージ前トラック大丈夫ですかって言ってたのかな?
H5503  04:48:40.60–04:48:43.40  ガレージ前トラック大丈夫ですかって言ってたのかな
C5212  04:48:44.16–04:48:44.64  分かんない。
H5504  04:48:44.36–04:48:45.16  わかんない。
C5213  04:48:46.15–04:48:50.72  ガレージ前トラックは置かないといけない。
H5505  04:48:46.44–04:48:49.80  ガレージ前トラックはし、あの、置かないといけない、
H5506  04:48:49.80–04:48:51.96  もう置いちゃって置くよね、もう置いていいかな。
C5214  04:48:50.80–04:48:51.84  もう置いちゃっていいかな?
H5507  04:48:52.04–04:48:53.56  置いちゃっていいと思いますよ。
C5215  04:48:54.06–04:48:56.22  これ適当に横にピッてくっつければいいのか。
H5508  04:48:54.20–04:48:56.76  これ適当に横にピッてくっつければいいのか。
C5216  04:48:56.70–04:48:58.78  そう横向きにくっつけるって言ってました
H5509  04:48:56.84–04:48:59.40  そう、横向きにくっつけるって言ってました。
C5217  04:48:59.50–04:49:02.62  あっこれ2台なのかいや1台が正面ですね
H5510  04:48:59.56–04:49:01.16  あ、これ2台なのか。
```

#### T04:49

```text
H5511  04:49:01.32–04:49:03.08  いや、1台が正面ですね。
C5218  04:49:02.94–04:49:08.70  1台がああはいはいはいはいはい理解これ正面のトラック持ってってもらってもいい?
H5512  04:49:03.16–04:49:03.96  1台がしょ。
H5513  04:49:04.04–04:49:05.96  ああ、はいはいはいはいはいはい、理解。
H5514  04:49:06.31–04:49:08.87  え、これ正面のトラック持ってってもらってもいい?
C5219  04:49:08.70–04:49:10.86  うちこれガレージ前につけちゃう
H5515  04:49:08.95–04:49:11.11  うち、これガレージ前につけちゃおう
C5220  04:49:12.94–04:49:14.70  あっ変えなくても平気か。
H5516  04:49:13.03–04:49:15.35  あ、変えなくても平気か。
C5221  04:49:15.90–04:49:17.26  これトラック動かしちゃうね。
H5517  04:49:15.99–04:49:17.91  これトラック動かしちゃうねー
C5222  04:49:18.86–04:49:19.26  ありがとうございます
H5518  04:49:18.95–04:49:19.99  ありがとうございます。
C5223  04:49:38.14–04:49:39.90  こいつ開いちゃうけどいいのかな?
H5519  04:49:38.44–04:49:40.04  こいつ開いちゃうけど、いいのかな。
C5224  04:49:39.98–04:49:40.94  待って画像見てこよう。
H5520  04:49:40.12–04:49:41.64  待って、画像見てこよう。
C5225  04:49:41.82–04:49:44.22  今救急近くいるんですけど治療してほしい人いたら
H5521  04:49:41.96–04:49:44.84  今、救急近くいるんですけど、治療してほしい人いたら。
C5226  04:49:45.50–04:49:47.82  治療してほしいんだけど俺クラウンなんだよな。
H5522  04:49:45.64–04:49:48.20  治療して欲しいんだけど、俺クラウンなんだよな
C5227  04:49:49.98–04:49:51.10  クラウンはちょっと怪しいかも。
H5523  04:49:50.20–04:49:51.72  クラウンはちょっと怪しいかも。
C5228  04:49:51.74–04:49:52.22  そうですね
H5524  04:49:51.88–04:49:52.20  そうですね
C5229  04:49:54.80–04:49:55.68  あ、え、いいのかな。
H5525  04:49:54.92–04:49:55.96  あ、いいのかな?
C5230  04:49:55.68–04:50:00.00  のせちゃん、さあ、あの時間あるときにパントの鍵ギブキください。
H5526  04:49:56.20–04:49:59.96  とせちゃんさ、あの、時間ある時にパントの鍵ギブキください。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 04:50–05:00

[04:50](#t0450) · [04:51](#t0451) · [04:52](#t0452) · [04:53](#t0453) · [04:54](#t0454) · [04:55](#t0455) · [04:56](#t0456) · [04:57](#t0457) · [04:58](#t0458) · [04:59](#t0459)

#### T04:50

```text
C5231  04:50:00.16–04:50:01.04  あ、オッケー。
H5527  04:50:00.28–04:50:00.92  あ、ok
C5232  04:50:02.80–04:50:03.12  これ。
H5528  04:50:03.00–04:50:03.24  これ
C5233  04:50:04.24–04:50:04.80  これいいのかな。
H5529  04:50:04.52–04:50:05.00  いいのかな?
C5234  04:50:04.88–04:50:05.52  まあ、別に。
H5530  04:50:05.08–04:50:06.76  ま、別に別にいいのか。
C5235  04:50:06.00–04:50:06.64  別にいいのか。
C5236  04:50:08.40–04:50:11.76  こいつが開いてようが閉まってようが、人が近づいたら開くもんね。
H5531  04:50:08.68–04:50:12.28  こいつが開いていようが閉まってようが、人が近づいたら開くもんね。
C5237  04:50:12.56–04:50:13.28  プリツさんしてなかった。
H5532  04:50:12.60–04:50:15.56  ブリッツはしなかったか、一瞬だ、大丈夫そう?
C5238  04:50:13.60–04:50:13.92  一瞬。
C5239  04:50:14.48–04:50:15.36  だ、大丈夫そう。
C5240  04:50:15.44–04:50:16.80  もっとピタッとくっつけなきゃ。
H5533  04:50:15.64–04:50:16.92  もっとピタッとくっつけなきゃだめ。
C5241  04:50:16.88–04:50:19.20  今、ウルハミガキが詰めてくれてるやつじゃない。
H5534  04:50:17.00–04:50:19.56  今、ウルハキが詰めてくれてるやつじゃない?
C5242  04:50:21.28–04:50:23.36  プリツさんトイレ行ってるけど、多分大丈夫だと思う。
H5535  04:50:21.40–04:50:23.96  ブリッツさんトイレ行ってるけど、多分大丈夫だと思う。
C5243  04:50:24.16–04:50:26.64  正面のさあ、トラック、これで大丈夫だと思う。
H5536  04:50:24.44–04:50:27.24  正面のさ、トラック、これで大丈夫だと思う?
C5244  04:50:28.38–04:50:29.02  今見えないです。
H5537  04:50:28.52–04:50:29.80  今見えないでください。
C5245  04:50:29.18–04:50:29.74  待ってください。
C5246  04:50:32.54–04:50:33.82  大丈夫だと思う。
H5538  04:50:32.84–04:50:34.20  大丈夫だと思う。
C5247  04:50:34.53–04:50:35.74  ここから入れないよね。
H5539  04:50:34.68–04:50:36.20  ここから入れないよね。
C5248  04:50:37.42–04:50:38.94  やばい、ピタッとくっつけるのむず。
H5540  04:50:37.66–04:50:39.34  やばい、ピタッとくっつけんのむず
C5249  04:50:40.30–04:50:40.62  は。
H5541  04:50:40.62–04:50:41.18  は?
C5250  04:50:42.70–04:50:43.42  はまった。
H5542  04:50:42.94–04:50:43.50  はまった。
C5251  04:50:43.50–04:50:44.78  これ抜けれるわ、普通に。
H5543  04:50:43.74–04:50:45.34  これ抜けれるわ、普通に。
C5252  04:50:45.42–04:50:45.90  いや、わかる。
H5544  04:50:45.42–04:50:45.98  いや、分かる。
C5253  04:50:45.90–04:50:47.82  うちも抜けれるから、ぴったりくっつけようと思ったら、
H5545  04:50:46.06–04:50:48.14  うちも抜けれるから、ぴったりくっつけようと思ったら、
C5254  04:50:47.82–04:50:48.94  はまったんだけど、これ。
H5546  04:50:48.14–04:50:49.50  はまったんだけど、これ。
C5255  04:50:52.06–04:50:54.38  誰か車で一回押してあげた方がいいかもな。
H5547  04:50:52.22–04:50:54.78  誰か車で1回押してあげた方がいいかもな。
C5256  04:50:54.70–04:50:55.90  ウルハさんの方のトラック。
H5548  04:50:54.86–04:50:56.38  ウルハさんの方のトラック。
C5257  04:50:58.38–04:50:59.57  聞こえてるよ。
H5549  04:50:59.26–04:50:59.90  聞こえてるよ
```

#### T04:51

```text
C5258  04:51:01.23–04:51:01.96  いいね浦
C5259  04:51:03.88–04:51:10.03  原さん多分逆かもうちらの車あっこれミミちゃんトラックでトラックちょっとこづける
H5550  04:51:04.06–04:51:06.06  ルハさん、多分逆かもうちらの。
H5551  04:51:06.70–04:51:07.02  車
H5552  04:51:07.66–04:51:10.54  あこれみみちゃんトラックでトラックちょっと小付ける?
C5260  04:51:10.76–04:51:11.32  あっOKです
H5553  04:51:10.86–04:51:11.98  あ、okです。
C5261  04:51:12.44–04:51:15.40  多分ね逆逆かもOKOKOK
H5554  04:51:12.62–04:51:14.38  多分ね、ぎゃく、逆かも。
H5555  04:51:14.54–04:51:15.42  ok ok ok
C5262  04:51:17.80–04:51:21.72  あっごめんなさいごめんなさい大丈夫大丈夫大丈夫ケガしてないケガしてない
H5556  04:51:17.82–04:51:17.98  あ
H5557  04:51:19.10–04:51:20.54  ごめんなさい、ごめんなさい、大丈夫、大丈夫、
H5558  04:51:20.54–04:51:22.06  大丈夫、怪我してない、怪我してない
C5263  04:51:25.32–04:51:27.56  これで動かせないですかねちょっと待ってね
H5559  04:51:25.58–04:51:27.02  これで動かせないですかね。
H5560  04:51:27.10–04:51:28.22  ちょっと待ってね。
C5264  04:51:28.44–04:51:33.32  あっ動かします私がすいませんいやいやごめんなさいごめんなさいよいしょ
H5561  04:51:28.54–04:51:30.22  あ、動かします私が。
H5562  04:51:30.38–04:51:31.10  すいません。
H5563  04:51:31.18–04:51:32.94  いやいや、ごめんなさい、ごめんなさい。
H5564  04:51:33.02–04:51:33.90  よいしょ。
C5265  04:51:35.79–04:51:36.98  じゃあうちがこっちに乗るか。
H5565  04:51:36.00–04:51:37.76  じゃあ、うちがこっち乗るか。
C5266  04:51:41.38–04:51:44.34  これ人が入れないぐらいぴったりくっつけるの言うて
H5566  04:51:41.60–04:51:44.00  これ人が入れないぐらいぴったりくっつけるの、
H5567  04:51:44.00–04:51:44.48  言うて
C5267  04:51:46.02–04:51:47.30  むずそうだけど。
H5568  04:51:46.40–04:51:47.92  むずそうだけど。
H5569  04:51:49.20–04:51:51.92  これ、屋上組ってみんな車置いてるよね。
C5268  04:51:49.22–04:51:51.30  これ屋上組ってみんな車置いてるよね
H5570  04:51:53.84–04:51:54.56  7 0 8
H5571  04:51:55.28–04:51:55.76  置いてある。
C5269  04:51:55.70–04:51:57.06  あっこれならいけるな。
H5572  04:51:55.84–04:51:57.28  あ、これならいけるな。
C5270  04:51:57.22–04:51:57.62  で
H5573  04:51:57.36–04:51:58.00  で、
```

#### T04:52

```text
C5271  04:52:00.90–04:52:07.78  こいつケツ動かんしな23の俺は置いてないやあっいやでもこれ多分いけてるわ。
H5574  04:52:01.04–04:52:02.88  こいつケツ動かんしな。
H5575  04:52:03.20–04:52:05.12  23の俺は置いてないや。
H5576  04:52:05.20–04:52:05.52  行きましょうか。
H5577  04:52:05.60–04:52:05.84  あ。
H5578  04:52:06.20–04:52:07.88  いやでも、これ多分いけてるわ。
C5272  04:52:07.78–04:52:10.58  これ多分抜けれないと思う両サイド。
H5579  04:52:07.96–04:52:10.04  これ、多分抜けれないと思う。
H5580  04:52:10.12–04:52:10.68  両サイド。
C5273  04:52:10.74–04:52:12.58  置いといた方がいいけど。
H5581  04:52:10.76–04:52:12.92  一応置いといた方がいいけど。
C5274  04:52:12.58–04:52:12.66  多
C5275  04:52:14.10–04:52:15.46  分今ぴったしになったかな。
H5582  04:52:14.20–04:52:15.72  多分今ぴったしになったかな?
C5276  04:52:15.62–04:52:16.74  ほんまにいい感じ。
H5583  04:52:15.88–04:52:17.16  ほんまにいい感じ。
C5277  04:52:17.38–04:52:20.98  うん、スライディングしないと抜けれないわ。
H5584  04:52:17.48–04:52:17.96  okです。
H5585  04:52:18.04–04:52:19.32  うん、スライディング
H5586  04:52:19.96–04:52:21.56  しないと抜けれないわ。
C5278  04:52:21.70–04:52:24.74  ピックしてから下下ろす感じなんだよね、屋上って。
H5587  04:52:22.12–04:52:25.32  ピックしてから下下ろす感じなんだよね、屋上って。
C5279  04:52:25.30–04:52:29.38  あね、俺あれなんだよな、あのガレージの土台で車使っちゃってて。
H5588  04:52:25.88–04:52:26.76  俺、あれなんだよな。
H5589  04:52:26.84–04:52:29.72  あの、ガレージの土台で車使っちゃってて。
C5280  04:52:31.30–04:52:33.54  ちょっとそしたら上戸さんだけうまいことやろうか。
H5590  04:52:31.48–04:52:33.64  ちょっと、そしたら神戸さんだけうまいことやろうか。
C5281  04:52:34.26–04:52:34.90  ごめん、ありがとう。
H5591  04:52:34.52–04:52:35.40  ごめん、ありがとう。
C5282  04:52:35.22–04:52:35.86  よし。
H5592  04:52:35.48–04:52:35.96  よし
H5593  04:52:37.56–04:52:38.68  あ鍵ちょうだい。
C5283  04:52:37.61–04:52:38.74  あ、鍵ちょうだい。
C5284  04:52:38.74–04:52:40.10  あ、そうだ、吐き吹き、オッケー。
H5594  04:52:38.76–04:52:46.04  あ、そうだ、吹きオッケー、ちょっと待ってね、
C5285  04:52:40.10–04:52:40.50  ちょっと待ってね。
C5286  04:52:42.66–04:52:42.90  うん。
C5287  04:52:45.64–04:52:51.16  ホントすいませんちょっと1回落ちちゃってえっとライ君ちょっと戻せますあっいいよえっと
H5595  04:52:46.04–04:52:48.52  すいません、ちょっと1回落ちちゃって、えっと、
H5596  04:52:48.52–04:52:49.48  ライクちょっと戻
H5597  04:52:49.48–04:52:50.04  せます?
H5598  04:52:50.12–04:52:51.56  あ、いいよ、えっと、
C5288  04:52:52.12–04:52:53.64  正面入り口来れたりしますか
H5599  04:52:52.20–04:52:54.20  正面入り口来れたりしますか?
C5289  04:52:54.68–04:52:57.40  これ微妙なところにいて1回これ死んだ方がいいのかなこれ
H5600  04:52:54.84–04:52:57.40  これ微妙なところに行って、1回これ死んだ方がいいのかな、
H5601  04:52:57.40–04:52:57.72  これ。
C5290  04:52:57.64–04:52:59.48  ちょっと待って見に行くわどこら辺にいる?
H5602  04:52:57.80–04:52:58.68  ちょっと待って見に行くわ。
H5603  04:52:58.84–04:53:00.04  どこら辺にいる?
```

#### T04:53

```text
C5291  04:53:00.12–04:53:07.48  えっとねえっと90の0あたりのところの何かね変な王冠みたいなところ登って何か何何?
H5604  04:53:00.20–04:53:02.68  えっとね、えっと、90の0
H5605  04:53:03.21–04:53:06.49  あたりのところの中で、変な王冠みたいなところ登って
H5606  04:53:06.89–04:53:08.89  なんかなんなんて言えばいいのこれ超むずいなって
C5292  04:53:07.55–04:53:08.83  って言えばね、これ超むずいなんですね。
C5293  04:53:19.30–04:53:19.86  一番下。
H5607  04:53:19.45–04:53:21.85  一番下あれシャッター閉めれんのかな
C5294  04:53:19.86–04:53:21.54  あれシャッター閉めれんのかな。
C5295  04:53:23.38–04:53:25.54  みんな無線喋んなくなったら聞いてみるか。
H5608  04:53:23.61–04:53:26.17  みんな無線喋んなくなったら聞いてみるか。
C5296  04:53:36.26–04:53:38.82  あれ操作とかで閉まるの、近づいたら開くけど。
H5609  04:53:36.46–04:53:37.82  あれ、操作とかで閉まんの?
H5610  04:53:37.90–04:53:39.50  近づいたら開くけど。
C5297  04:53:42.10–04:53:44.42  カミーと車準備してない話してた。
H5611  04:53:42.38–04:53:44.94  神と車準備してない話してた?
C5298  04:53:46.66–04:53:49.70  うん、あのガレージで一台使っちゃってるからっていう。
H5612  04:53:46.70–04:53:47.26  うん、あの
H5613  04:53:47.90–04:53:50.38  ガレージで1台使っちゃってるからっていう。
C5299  04:53:52.16–04:53:53.84  ラムの鍵持ってるかな?
H5614  04:53:52.30–04:53:54.22  ラムの鍵持ってるかな
C5300  04:53:54.08–04:53:55.76  ああ、やべえ、やつにすまる。
C5301  04:53:57.60–04:53:59.20  別の車で閉める。
H5615  04:53:57.74–04:53:59.42  別の車で閉める
```

#### T04:54

```text
C5302  04:54:00.32–04:54:00.64  死んだ?
H5616  04:54:00.38–04:54:01.18  死んだ?
C5303  04:54:03.20–04:54:03.92  死んだね。
H5617  04:54:03.58–04:54:04.30  死んだね。
C5304  04:54:04.64–04:54:09.04  今ちょうど救急呼ぶから、それ、これ、一体神戸さん大丈夫かも?
H5618  04:54:05.01–04:54:09.65  今、ちょうど救急呼ぶから、それこれ一体上戸さん大丈夫かも?
C5305  04:54:10.88–04:54:11.76  コロさん呼んであげて。
H5619  04:54:10.93–04:54:12.37  コロさん呼んであげて。
C5306  04:54:15.20–04:54:16.08  あ、そうなんだ。
H5620  04:54:15.41–04:54:16.61  あ、そうなんだ。
C5307  04:54:16.80–04:54:19.28  これさ、ガレージのシャッターさ、
H5621  04:54:16.93–04:54:19.57  これさ、ガレージのシャッターさ、
C5308  04:54:19.28–04:54:22.80  トラックをくっつける前にシャッター閉めるやり方知ってる人いる?
H5622  04:54:19.57–04:54:23.33  トラックをくっつける前にシャッター閉めるやり方知ってる人いる?
C5309  04:54:25.20–04:54:25.68  わかんねえ。
H5623  04:54:25.41–04:54:26.21  わかんねえ。
C5310  04:54:31.46–04:54:33.94  まあちょっと一旦ガチ分かんないからそのままにしとくわ
H5624  04:54:31.65–04:54:34.61  ま、ちょっと一旦ガチわかんないから、そのままにしとくわ。
H5625  04:54:38.73–04:54:40.97  こと文字だけで聞いてもわかんねえんだよな、
C5311  04:54:38.82–04:54:40.42  文字だけで聞いても分かんねえんだよな。
C5312  04:54:41.14–04:54:45.78  あんまり意味が最悪もうペッパーさんに一回電話してもいいかも
H5626  04:54:41.29–04:54:42.57  あんまり意味が。
H5627  04:54:43.85–04:54:46.01  最悪もうペッパーさんに1回連絡してみるの?
C5313  04:54:47.38–04:54:49.14  ああOK確かに
H5628  04:54:47.45–04:54:48.09  ああ、ok
H5629  04:54:48.89–04:54:49.37  確かに
C5314  04:54:50.98–04:54:51.14  へえ
H5630  04:54:51.29–04:54:51.69  へえ
C5315  04:54:54.26–04:55:00.50  確かにもうここまで聞いちゃったら申し訳ないからとかもなく聞き切った方がいいまであるの?
H5631  04:54:54.41–04:54:56.57  確かにもうここまで聞いちゃったら
H5632  04:54:57.53–04:55:01.21  申し訳ないからとかもなく聞き切った方がいいまであるの?
```

#### T04:55

```text
C5316  04:55:01.90–04:55:02.46  いねえわ
H5633  04:55:02.01–04:55:02.65  いねえわ。
C5317  04:55:04.22–04:55:05.34  いや持ってきてない今
H5634  04:55:04.46–04:55:05.26  いや、持ってきてない。
H5635  04:55:05.34–04:55:05.66  今
C5318  04:55:06.46–04:55:07.10  欲しい?
H5636  04:55:06.62–04:55:07.42  欲しい?
C5319  04:55:08.06–04:55:09.74  まあ
H5637  04:55:08.38–04:55:10.46  まあ、あ、まあ、もら
C5320  04:55:11.26–04:55:13.18  まあもらっとくわ1個もらえる?
H5638  04:55:11.90–04:55:12.46  っとくわ。
H5639  04:55:12.54–04:55:13.34  1個もらえる?
C5321  04:55:13.26–04:55:15.50  いや持ってないのあっ持ってないいやそ
H5640  04:55:13.42–04:55:14.38  いや、持ってないの。
H5641  04:55:14.46–04:55:17.02  あ、持ってない、いや、そんなに欲しくない。
C5322  04:55:15.82–04:55:20.38  んなに欲しくないここ別になんか難しいことしないで武器打った方がいいっつってたから
H5642  04:55:17.10–04:55:20.94  ここ別になんか難しいことしないで、武器行った方がいいって言ってたから、
C5323  04:55:20.78–04:55:23.26  うちスモーク使ったことないから利的になりそうだから
H5643  04:55:20.94–04:55:23.66  うちスモーク使ったことないから、利的になりそうだから、
H5644  04:55:23.82–04:55:23.90  う
H5645  04:55:23.90–04:55:29.10  わ、確かにな、それも、そう、さん、もう今日練習サーバーの時に投げ練しようかなって感じ。
C5324  04:55:25.02–04:55:28.62  そうもう今日練習サーバーの時に投げ練習しようかなって感じ
C5325  04:55:30.70–04:55:31.10  いないわ
H5646  04:55:30.86–04:55:31.66  いないわ。
C5326  04:55:39.66–04:55:41.18  ああ着信履歴から?
H5647  04:55:39.83–04:55:41.75  ああ、着信履歴から?
C5327  04:55:43.18–04:55:43.50  へえ
C5328  04:55:49.10–04:55:51.18  不在着信じゃなくて
H5648  04:55:49.43–04:55:51.27  不在着信じゃなくて
C5329  04:55:55.18–04:55:55.74  これか?
H5649  04:55:55.43–04:55:56.31  これか?
```

#### T04:56

```text
C5330  04:56:04.62–04:56:07.74  退勤してるってことは何かやってるかもな。
H5650  04:56:05.01–04:56:07.97  体験してるってことは、なんかやってるかもな。
C5331  04:56:07.74–04:56:09.26  でも忙しいかもな。
H5651  04:56:08.05–04:56:10.13  でも忙しいかもな。
C5332  04:56:12.70–04:56:14.30  ジャンプの後に入れるんだ。
H5652  04:56:13.01–04:56:14.85  ジャンプの後に入れるんだ。
C5333  04:56:38.84–04:56:43.72  まあでもここほんとに最後のいや聞いた方がいいかなそういう
H5653  04:56:38.97–04:56:40.17  ま、でも、ここ本当に
H5654  04:56:41.13–04:56:41.93  最後の
H5655  04:56:42.57–04:56:43.69  いや、聞いた方がいいかな。
H5656  04:56:43.77–04:56:46.97  そういうな、何がこんなに違うのかもあんま分かってないんだよな。
C5334  04:56:43.96–04:56:46.44  何がこんなに違うのかもうあんま分かってないんだよな
C5335  04:56:47.08–04:56:49.16  あれシャッターが閉まってたら何か違うの
H5657  04:56:47.29–04:56:49.77  あれ、シャッターが閉まってたら、なんか違うの?
C5336  04:56:50.68–04:56:53.64  赤ギャンに聞いてみるかあっちで俺じゃない
H5658  04:56:50.89–04:56:52.41  カギャンで聞いてみるか。
H5659  04:56:52.73–04:56:54.17  あ、違う、俺じゃない。
C5337  04:56:55.56–04:57:01.40  屋上の皆さん準備はOKですかねOK大丈夫ですOKOKです
H5660  04:56:55.77–04:56:58.17  屋上の皆さん、準備はオッケーですかね?
H5661  04:56:58.33–04:56:58.81  オッケー。
H5662  04:56:58.89–04:56:59.45  大丈夫です
```

#### T04:57

```text
H5663  04:57:00.89–04:57:01.93  オッケーです。
C5338  04:57:03.32–04:57:05.48  武器薬等々最終チェックです
H5664  04:57:03.53–04:57:05.69  武器、薬等々最終チェックです。
C5339  04:57:07.08–04:57:09.08  ただいま大丈夫そうかな?
H5665  04:57:07.50–04:57:07.82  ただいま
H5666  04:57:08.46–04:57:09.74  大丈夫そうかな。
C5340  04:57:10.96–04:57:18.00  何この奇跡すいませんエビューさんあの聞きたいことがあってはいあのパシフィックの
H5667  04:57:11.02–04:57:11.98  何この奇跡。
H5668  04:57:12.06–04:57:15.82  すいません、こんにちはエビさん、あの、聞きたいことがあって、
H5669  04:57:15.82–04:57:17.98  はい、あのパシフィックの
C5341  04:57:18.48–04:57:21.12  ガレージ前のシャッターあるじゃないですか
H5670  04:57:18.78–04:57:21.34  ガレージ前のシャッターあるじゃないですか、
H5671  04:57:21.34–04:57:27.18  はいあそこのシャッター前に、今でかいトラックを横付けしとくって話だったんですけど、
C5342  04:57:21.36–04:57:27.60  はいあそこのシャッター前に今でかいトラックを横付けしとくって話だったんですけどはい
H5672  04:57:27.50–04:57:30.54  はいシャッターしまったまま横付けってできる
C5343  04:57:28.08–04:57:30.80  シャッター閉まったまま横付けってできるんですか
H5673  04:57:30.54–04:57:31.18  んですか?
C5344  04:57:31.28–04:57:34.16  あっえっとねすぐに突っ込めばいけたんですか
H5674  04:57:31.50–04:57:33.42  あ、えっとね、すぐに突っ込めばいいけど。
C5345  04:57:35.04–04:57:40.00  どうだったかなえっとねああこれシャッター開いてんのと閉まってるのだとめっちゃ違う?
H5675  04:57:35.35–04:57:35.75  どうだったかな
H5676  04:57:36.87–04:57:40.47  えこれシャッター開いてんのと閉まってるのだとめっちゃ違う?
C5346  04:57:41.44–04:57:43.22  あっちなみに俺らはトラックつけてない。
H5677  04:57:41.59–04:57:43.91  あ、ちなみに俺らはトラックつけてない。
C5347  04:57:43.94–04:57:47.06  あっ、じゃあ別に、俺たちは閉まってるよ、
H5678  04:57:44.07–04:57:45.67  あ、じゃあ別に
H5679  04:57:46.71–04:57:47.75  閉まってるよ、今。
C5348  04:57:47.06–04:57:47.22  今。
C5349  04:57:47.78–04:57:47.94  え?
H5680  04:57:47.83–04:57:48.47  え?
C5350  04:57:49.06–04:57:49.86  同期連れしてんじゃない?
H5681  04:57:49.11–04:57:49.91  同期連れしてんじゃない?
C5351  04:57:49.86–04:57:50.26  同期連れ。
H5682  04:57:49.99–04:57:52.79  同期連れ込みの皆さん、分かりました、ありがとうございます。
C5352  04:57:51.46–04:57:51.86  分かりました。
C5353  04:57:52.02–04:57:52.66  ありがとうございます。
C5354  04:57:53.22–04:57:53.62  はい。
H5683  04:57:53.51–04:57:53.99  はい。
C5355  04:57:53.94–04:57:54.18  はい。
H5684  04:57:54.07–04:57:54.95  はい、失礼します。
C5356  04:57:54.26–04:57:54.82  失礼します。
C5357  04:57:55.22–04:57:56.34  待ってください。
H5685  04:57:55.75–04:57:56.63  待ってください。
C5358  04:57:56.58–04:57:57.06  待ちます。
H5686  04:57:56.71–04:57:57.35  待ちます。
C5359  04:57:57.30–04:57:58.98  これ、ウォッチパーティーのこともらって。
H5687  04:57:57.43–04:57:58.87  これウォッチパーティーの許可もら
```

#### T04:58

```text
C5360  04:58:00.66–04:58:00.98  はい。
H5688  04:58:01.11–04:58:01.19  え
C5361  04:58:01.23–04:58:02.82  えっと、ヘリですか?
H5689  04:58:02.07–04:58:02.15  何
H5690  04:58:02.79–04:58:03.03  ですか?
C5362  04:58:04.26–04:58:06.10  ヘリじゃなくても、待ったら、
H5691  04:58:04.29–04:58:08.45  まあ、ヘリじゃなくて車をずらすっていう工程が入るんですけど、
C5363  04:58:09.46–04:58:11.06  ちょっと待って、これ、大事な話してるかも。
H5692  04:58:10.05–04:58:13.41  このタイミング、正面から歌えたら絶対ずらせないので、
C5364  04:58:11.54–04:58:13.38  すみません、失礼します。
H5693  04:58:13.49–04:58:16.53  そのタイミングカバー正面お願いします。
C5365  04:58:17.12–04:58:17.84  はい了解
C5366  04:58:18.96–04:58:24.32  了解はい了解一番最初に出てくるのがサウさんです
H5694  04:58:19.17–04:58:19.97  了解。
H5695  04:58:20.45–04:58:21.09  はい、了解。
H5696  04:58:21.81–04:58:24.69  一番最初に出てくるのがサウさんです。
C5367  04:58:24.72–04:58:28.24  でサウさんにいったんちょっとベイト組に出てもらったあとにミ
H5697  04:58:24.77–04:58:28.21  で、サウさんに一旦ちょっとベイト気味に出てもらった後に、
H5698  04:58:28.21–04:58:30.05  み、耳さんが2番目に出ます。
C5368  04:58:28.48–04:58:33.04  ミさんが2番目に出ます脱出の話ねいや大事だなはいOKです
H5699  04:58:30.13–04:58:32.13  脱出の話ね、大事なの
H5700  04:58:33.01–04:58:33.09  ね
C5369  04:58:37.59–04:58:38.16  以上ですか?
H5701  04:58:37.78–04:58:38.74  以上ですか?
C5370  04:58:40.16–04:58:40.88  以上です
H5702  04:58:40.34–04:58:41.30  以上です。
C5371  04:58:43.28–04:58:48.00  すいませんじゃあ屋上組にこれえっと全体共有なんですけど、
H5703  04:58:43.38–04:58:46.58  すいません、じゃあ屋上組にこれ、えっと、
H5704  04:58:46.82–04:58:48.42  全体共有なんですけど、
C5372  04:58:49.04–04:58:53.84  屋上組は第一目標としては、あの相手のヘリの
H5705  04:58:49.06–04:58:54.10  え、屋上組は第1目標としては、あの、相手のヘリの
C5373  04:58:54.88–04:58:58.08  破壊ができたら一番いいなって感じです。
H5706  04:58:55.06–04:58:58.50  破壊ができたら一番いいなって感じです。
C5374  04:58:58.48–04:58:58.88  で、
H5707  04:58:58.58–04:58:59.38  で、これ
```

#### T04:59

```text
C5375  04:59:00.32–04:59:03.68  えっとEMP多分各々持ってると思うんですけど、
H5708  04:59:01.06–04:59:04.02  emp多分各々持ってると思うんですけど、
C5376  04:59:03.84–04:59:07.60  最初の1個目はあのすぐ使っちゃって大丈夫です。
H5709  04:59:04.02–04:59:05.30  最初の1個目は
H5710  04:59:06.09–04:59:07.69  あの、すぐ使っちゃって大丈夫です。
C5377  04:59:07.60–04:59:12.32  あのヘリが近づいてきたなって思ったら、1個目は軽く使って各々大丈夫です。
H5711  04:59:07.77–04:59:10.25  あの、ヘリが近づいてきたなって思ったら、
H5712  04:59:10.41–04:59:12.65  1個目は軽く使って、各々大丈夫です。
C5378  04:59:13.92–04:59:14.56  ラムチー。
C5379  04:59:16.64–04:59:17.44  はい、オッケー。
H5713  04:59:16.73–04:59:17.53  はい、オッケー。
C5380  04:59:17.60–04:59:18.16  ラムチーあのー。
H5714  04:59:17.61–04:59:20.17  なめちゃん、あの、パラゴンさ、ちょっと開けれる?
C5381  04:59:18.48–04:59:19.92  ファラゴンさちょっと開けれる?
C5382  04:59:20.08–04:59:20.96  ケツ動かせる?
H5715  04:59:20.25–04:59:20.97  ケツ動かせる?
C5383  04:59:20.96–04:59:21.52  あ、了解
H5716  04:59:21.05–04:59:22.09  あ、了解。
H5717  04:59:26.09–04:59:29.61  え、これ、あの、もう金持ちが出るってタイミングで、
C5384  04:59:26.16–04:59:29.12  これあのーもう金持ちが出るってタイミングで
C5385  04:59:29.68–04:59:32.80  正面とかガレージとかに打ち込む場合に
H5718  04:59:29.69–04:59:33.21  あの、正面とかガレージとかに打ち込む場合に、
C5386  04:59:33.20–04:59:36.72  EMPがまだ余ってたらEMP焚きながら打ってください
H5719  04:59:33.21–04:59:37.05  えっと、empがまだ余ってたら、emp炊きながら打ってください。
C5387  04:59:39.36–04:59:39.76  了解?
H5720  04:59:39.45–04:59:39.93  はい了解。
C5388  04:59:39.76–04:59:40.96  OKお願いします
H5721  04:59:40.01–04:59:40.41  オッケー
C5389  04:59:43.52–04:59:51.04  耳さんずらしたあのかなえさんがバイク入れるらしいからバイクが入るぐらい多分入ると思う
H5722  04:59:43.61–04:59:44.65  セミさん、ずらした
H5723  04:59:45.37–04:59:49.13  あの金井さんがバイク入れるらしいから、バイクが入るぐらい
H5724  04:59:50.09–04:59:51.53  多分入ると思う。
C5390  04:59:54.46–04:59:57.26  あ、屋上組僕も1ついいですか?
H5725  04:59:54.57–04:59:57.69  あ、屋上組、僕も1ついいですか?
C5391  04:59:57.74–04:59:58.46  はい、お願いします。
H5726  04:59:57.85–04:59:58.57  はい、お願いします
C5392  04:59:59.26–05:00:05.02  24 僕1人であのこれ24後ろから上がってこれる場所が3つあるんですけど、
H5727  04:59:59.45–05:00:05.29  24僕1人で、あの、これ24後ろから上がってこれる場所が3つあるんですけど、
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 05:00–05:10

[05:00](#t0500) · [05:01](#t0501) · [05:02](#t0502) · [05:03](#t0503) · [05:04](#t0504) · [05:05](#t0505) · [05:06](#t0506) · [05:07](#t0507) · [05:08](#t0508) · [05:09](#t0509)

#### T05:00

```text
C5393  05:00:06.14–05:00:12.06  3つ全部見るのは難しそうで、もし上に上がってきて打ち合いになっちゃった時になるべく
H5728  05:00:06.25–05:00:07.21  3つ全部見るのは
H5729  05:00:07.79–05:00:11.63  難しそうで、もし上に上がってきて打ち合いになっちゃった時に、
H5730  05:00:11.63–05:00:15.79  なるべくパシー側、道路側の方に僕移動するんで、
C5394  05:00:12.06–05:00:16.86  パッシー側道路側の方に僕移動するんで打ち込み入れてもらっていいですか?
H5731  05:00:15.79–05:00:16.91  打ち込み入れてもらっていいですか?
C5395  05:00:16.86–05:00:17.34  了解です。
H5732  05:00:17.07–05:00:17.39  了解で
C5396  05:00:17.34–05:00:17.98  了解です。
C5397  05:00:18.30–05:00:18.78  オッケー!
H5733  05:00:18.51–05:00:18.75  o k
C5398  05:00:20.86–05:00:22.86  え、紙とさっきの話なんだけど。
H5734  05:00:21.15–05:00:23.79  神とさっきの話なんだけど、はい
C5399  05:00:23.36–05:00:23.60  はい。
C5400  05:00:24.40–05:00:30.48  車、ラムの車ワンチャン鍵なしで乗れたら乗っちゃって大丈夫。
H5735  05:00:24.59–05:00:24.91  車
H5736  05:00:25.71–05:00:30.67  ラムの車ワンチャン鍵なしで乗れたら乗っちゃって大丈夫。
C5401  05:00:30.48–05:00:31.68  八八に置いてある。
H5737  05:00:30.75–05:00:32.19  88に置いてある。
C5402  05:00:32.72–05:00:33.68  はい、了解、ありがとう。
H5738  05:00:32.83–05:00:33.47  はい、了解。
H5739  05:00:33.55–05:00:33.95  ありがとう。
C5403  05:00:50.40–05:00:52.56  まあ、ほぼでもうちは正面
H5740  05:00:50.60–05:00:52.68  まあ、ほぼでもうちは正面
C5404  05:00:53.68–05:00:54.96  とかで死ぬやろな。
H5741  05:00:53.80–05:00:59.88  とかで死ぬやろなネルさんで、えっと、89がプリカゲでいいんだよね?
C5405  05:00:56.56–05:01:01.52  えっと89がプリカゲでいいんだよね89プリカゲ
```

#### T05:01

```text
H5742  05:01:00.52–05:01:02.04  8級プリかげ。
C5406  05:01:02.40–05:01:07.04  ここまで生きて走っていってることあんのかなクラウンがリモセンのクラウン下が花村さん
H5743  05:01:02.68–05:01:05.00  ここまで生きて走って行ってることあんのかな?
H5744  05:01:05.48–05:01:07.48  リモセンのクラウン下が花房だよね。
C5407  05:01:07.04–05:01:07.28  だよね
C5408  05:01:08.57–05:01:11.68  イエスはい了解ありがとうでその
H5745  05:01:08.88–05:01:09.20  y e s
H5746  05:01:10.00–05:01:11.12  はい了解ありがとう。
H5747  05:01:11.44–05:01:14.88  で、その1個下の梯子下にコロンさんがいます。
C5409  05:01:11.92–05:01:16.80  1個下のはしご下にコロンさんがいますあっコロンさんがそこかOKありがとうはい
H5748  05:01:14.96–05:01:16.40  あ、コロンさんがそこがok。
H5749  05:01:16.48–05:01:16.80  ありがとう。
H5750  05:01:16.88–05:01:17.20  はい
C5410  05:01:19.04–05:01:19.76  みーさん?
H5751  05:01:19.52–05:01:20.16  さん。
C5411  05:01:33.88–05:01:35.88  確かに全滅させてたら生きてるかも。
H5752  05:01:34.08–05:01:36.56  確かに全滅させてたら生きてるかも。
C5412  05:01:41.16–05:01:44.20  他社の金持ち回収ってどんぐらいかかるんやろな。
H5753  05:01:41.46–05:01:44.66  パシの金持ち回収ってどんぐらいかかるんやろなぁ
C5413  05:01:52.28–05:01:52.60  すいません。
H5754  05:01:52.34–05:01:53.46  すいません、あともう一つ
C5414  05:01:52.60–05:01:53.64  あともう一つ。
C5415  05:01:53.64–05:01:54.36  白薬持ってる。
H5755  05:01:54.58–05:01:56.42  なんですけど、えっと、屋上組
C5416  05:01:55.33–05:01:59.64  えっと屋上組めっちゃえっとヘリとか撃ってる時。
H5756  05:01:57.06–05:01:59.54  めっちゃ、えっと、ヘリとか打ってる時
```

#### T05:02

```text
C5417  05:02:00.62–05:02:04.38  が一番ブレキル来やすいんでブレキルめっちゃ注意しましょう。
H5757  05:02:00.74–05:02:04.50  が一番ブレキル来やすいんで、ブレキルめっちゃ注意しましょう。
C5418  05:02:04.46–05:02:07.74  打ってる時はい了解です了解了解
H5758  05:02:04.58–05:02:05.54  打ってる時。
H5759  05:02:05.86–05:02:06.82  はい了解です。
H5760  05:02:06.90–05:02:07.46  はい、了解。
H5761  05:02:07.54–05:02:08.18  了解。
C5419  05:02:08.94–05:02:12.62  ブラックアウトも2個持ってる直球も気合い入れるファストグリーンある
H5762  05:02:09.24–05:02:10.60  ブラックアウトの2個持ってる。
H5763  05:02:10.68–05:02:13.24  ちょっともう気がれるバストグリアある。
C5420  05:02:21.34–05:02:26.30  これあと屋上組もう一つあるんだけど金持ちピックし金持ち逃げたあと逃げフェーズ入った
H5764  05:02:21.40–05:02:24.68  これ、あと屋上組もう1つあるんだけど、金持ちピックし、
H5765  05:02:24.68–05:02:30.04  金持ち逃げた後、逃げペース入った時に、自分がヘリでピックして下ろすんだけど、
C5421  05:02:26.30–05:02:31.90  時に自分がヘリでピックして下ろすんだけど自分の判断で一応行くんだけど、
H5766  05:02:30.36–05:02:33.32  自分の判断で一応行くんだけど、今自分何も
C5422  05:02:31.90–05:02:35.34  今自分何もしてないなって感じで降りれそうとかだったら、
H5767  05:02:33.32–05:02:35.72  してないなって感じで、降りれそうとかだったら、
C5423  05:02:35.58–05:02:36.94  俺に言ってくれたらピックする。
H5768  05:02:35.72–05:02:37.48  俺に言ってくれたらピックする。
H5769  05:02:37.96–05:02:38.60  はい、了解。
C5424  05:02:37.98–05:02:39.50  はい了解了解はーい
H5770  05:02:38.76–05:02:39.16  了解。
H5771  05:02:39.24–05:02:39.56  はーい。
C5425  05:02:44.86–05:02:46.38  影渡した大丈夫。
H5772  05:02:45.07–05:02:46.03  影渡した。
H5773  05:02:46.11–05:02:46.99  大丈夫。
C5426  05:02:55.10–05:02:56.46  緊張はねしてない。
H5774  05:02:55.31–05:02:57.07  緊張はね、してない。
C5427  05:02:58.30–05:03:00.06  ミーズとかあっという間だったし、
H5775  05:02:58.51–05:03:00.59  ミーズとかあっという間だったし、
```

#### T05:03

```text
C5428  05:03:01.90–05:03:04.06  どうなるのかなって思ってる今
H5776  05:03:02.19–05:03:04.67  どうなるのかなって思ってる、今。
C5429  05:03:23.48–05:03:24.44  逃走までは行きたい。
H5777  05:03:23.68–05:03:24.56  逃走までは行きたい。
C5430  05:03:24.44–05:03:27.48  いや、逃走まで行けたら結構上々だと思ってる。
H5778  05:03:24.64–05:03:27.60  いや、逃走まで行けたら結構上場だと思ってる
C5431  05:03:30.04–05:03:30.52  怖いのは
H5779  05:03:30.32–05:03:30.96  怖いのは
C5432  05:03:31.88–05:03:34.84  パンと爆発した時にさすがに死なんよな。
H5780  05:03:32.08–05:03:36.40  パンと爆発した時に、さすがに死なよな、ここはって思ってるぐらい。
C5433  05:03:34.84–05:03:36.36  ここはって思ってるぐらい。
C5434  05:03:36.36–05:03:36.52  いや。
H5781  05:03:36.48–05:03:39.20  いや、でも、さすがにここまでは死なないよな。
C5435  05:03:36.52–05:03:38.92  でもさすがにここまでは死なないよな。
C5436  05:03:39.90–05:03:40.86  それが怖いぐらい。
H5782  05:03:40.12–05:03:41.48  それが怖いぐらい。
C5437  05:03:41.74–05:03:43.82  張り付かなければ、もうここに張り付かないし。
H5783  05:03:41.96–05:03:43.96  貼り付かなければ、もうここに貼り付かないですし。
H5784  05:03:44.12–05:03:44.92  pcっぽい
H5785  05:03:46.36–05:03:48.36  なんかね、服白い、ちょっと。
C5438  05:03:46.38–05:03:47.82  なんかね、服白い、ちょっと。
C5439  05:03:52.70–05:03:54.70  あとVCに一切反応してこなかった。
H5786  05:03:52.84–05:03:55.24  あと vcに一切反応してこなかった。
C5440  05:03:56.38–05:03:56.70  確かに。
H5787  05:03:56.52–05:03:57.32  確かに。
```

#### T05:04

```text
C5441  05:04:09.98–05:04:12.46  髪と車乗ったら、もし教えて。
H5788  05:04:10.24–05:04:12.88  紙と車乗ったらもし教えて。
C5442  05:04:13.58–05:04:14.30  はい了解です
H5789  05:04:13.68–05:04:14.96  はい、了解です。
C5443  05:04:23.90–05:04:25.58  9分くらいで緑飲むわ
H5790  05:04:24.16–05:04:26.24  9分くらいで緑飲むわ。
C5444  05:04:28.14–05:04:28.62  えっと
H5791  05:04:28.48–05:04:29.28  えっと、
C5445  05:04:30.46–05:04:33.98  まだ大丈夫OKOKタイミング言ってくれる?
H5792  05:04:30.72–05:04:32.32  ままだ大丈夫。
H5793  05:04:32.48–05:04:34.40  オッケー、オッケー、タイミング言ってくれる?
C5446  05:04:34.46–05:04:38.38  あの正面から私が入ったら飲むって感じでいいかも
H5794  05:04:34.48–05:04:36.72  うん、あの、正面から私が入ったら
H5795  05:04:37.50–05:04:38.86  飲むって感じでいいかも
C5447  05:04:39.98–05:04:40.38  OK
H5796  05:04:40.14–05:04:40.38  o k
C5448  05:04:41.42–05:04:42.70  言うねOK
H5797  05:04:41.50–05:04:42.38  言うね。
H5798  05:04:42.46–05:04:42.78  ok
```

#### T05:05

```text
C5449  05:05:09.36–05:05:09.68  すいません。
H5799  05:05:09.56–05:05:11.48  すみません、今、えっと、
C5450  05:05:09.68–05:05:11.28  今えっと。
C5451  05:05:12.80–05:05:17.68  1人バグって再起行ってるんで戻り次第また給仕ます。
H5800  05:05:13.08–05:05:18.12  1人バグって待機行ってるんで、戻り次第また休します。
C5452  05:05:17.70–05:05:17.77  了
H5801  05:05:18.60–05:05:19.24  了解です
C5453  05:05:18.82–05:05:19.14  解です。
H5802  05:05:21.48–05:05:23.48  バイク触りたくねバグりそう
H5803  05:05:27.16–05:05:28.36  これラムチ?
C5454  05:05:28.98–05:05:29.46  はい。
H5804  05:05:29.16–05:05:29.80  はい。
H5805  05:05:36.52–05:05:38.36  私がさ、受注場所行ったらさ
C5455  05:05:37.54–05:05:37.62  い
C5456  05:05:42.58–05:05:46.74  や、でも、さっきの会話あってからの大型だから、
H5806  05:05:42.74–05:05:47.06  いやでも、さっきの会話あってからの大型だから、
C5457  05:05:46.74–05:05:48.10  やっぱちょっと緊張してるわ。
H5807  05:05:47.06–05:05:48.34  やっぱちょっと緊張してるわ。
C5458  05:05:48.10–05:05:48.98  大会ぐらい。
H5808  05:05:48.42–05:05:51.86  大会ぐらい大会なんだけど、今気持ちが
C5459  05:05:48.98–05:05:51.62  大会なんだけど、今、気持ちが。
C5460  05:05:52.60–05:05:57.72  怖い失敗してしまったらどうしようとは思ってないと言えば嘘にはなる。
H5809  05:05:52.82–05:05:53.06  怖い。
H5810  05:05:53.14–05:05:55.70  こう、失敗してしまったらどうしようとは、
H5811  05:05:55.70–05:05:58.18  ま、思ってないと言えば、嘘にはなる。
```

#### T05:06

```text
C5461  05:06:00.12–05:06:05.64  VCR大型VCR犯罪史上一番緊張してる瞬間かもしれない。
H5812  05:06:00.50–05:06:06.02  vcro型、vcr犯罪史上1番緊張してる瞬間かもしれない。
C5462  05:06:17.32–05:06:19.16  かなりかなりピリついてる
H5813  05:06:17.62–05:06:19.70  かなり、かなりピリついてる。
C5463  05:06:34.40–05:06:39.04  そう、み、なんか自分の役割をあんまミスりたくはないの。
H5814  05:06:34.74–05:06:38.66  そう、み、なんか、自分の役割をあんまミスりたくはないの。
C5464  05:06:41.44–05:06:45.04  もうめっちゃうまい人に頭抜かれちゃったとかだったら仕方ないけど。
H5815  05:06:41.73–05:06:45.01  もうめっちゃうまい人に頭抜かれちゃったとかだったら仕方ないけど。
C5465  05:06:45.04–05:06:49.20  てか、ここのピークむず感性がキモいんだけど、
H5816  05:06:45.09–05:06:47.97  いや、てかここのピークむず感性が
H5817  05:06:48.77–05:06:49.97  キモいんだけど、めっちゃ
C5466  05:06:49.20–05:06:49.68  めっちゃ。
H5818  05:06:52.85–05:06:54.69  あもう結構すぐ切り返した方がいいな。
C5467  05:06:53.06–05:06:54.42  結構すぐ切り返した方がいいな。
C5468  05:06:54.58–05:06:59.38  ちょっと長く押すとめっちゃグイーンって出ちゃうから渋谷春ですみんな大丈夫忘れ物ない?
H5819  05:06:54.77–05:06:57.17  ちょっと長く押すとめっちゃグインって出ちゃうから。
H5820  05:06:57.33–05:06:58.37  渋谷ハロです。
H5821  05:06:58.45–05:06:59.01  みんな大丈夫?
H5822  05:06:59.09–05:07:00.05  忘れ物ない?
C5469  05:06:59.38–05:06:59.62  渋
```

#### T05:07

```text
C5470  05:07:01.94–05:07:07.30  谷春です大丈夫です渋谷春です屋上のみ大丈夫?
H5823  05:07:02.13–05:07:03.25  渋谷ハロです。
H5824  05:07:03.33–05:07:04.29  大丈夫です。
H5825  05:07:05.25–05:07:06.21  渋谷ハルです。
H5826  05:07:06.29–05:07:07.81  屋上大丈夫?
C5471  05:07:08.66–05:07:13.22  4番渋谷春です大丈夫です5番さんお願いします
H5827  05:07:08.96–05:07:10.88  4番渋谷渋谷春です。
H5828  05:07:10.96–05:07:12.00  大丈夫です。
H5829  05:07:12.16–05:07:13.68  5番さんお願いします。
C5472  05:07:14.02–05:07:18.02  渋谷春です犯罪道具大丈夫そうですか忘れてないですか
H5830  05:07:14.32–05:07:15.44  渋谷春です。
H5831  05:07:15.52–05:07:17.04  犯罪道具大丈夫そうですか?
H5832  05:07:17.12–05:07:18.48  忘れてないですか?
C5473  05:07:19.38–05:07:23.62  どんなだったっけ6番渋谷春です占い師です
H5833  05:07:19.60–05:07:20.48  どんなだったっけ?
H5834  05:07:21.12–05:07:22.72  6番渋谷春です。
H5835  05:07:22.80–05:07:24.08  占い師です。
C5474  05:07:26.20–05:07:29.16  占い師使用します使用するめちゃくちゃ好きよいないことの悲しみそうさみしすぎて、
H5836  05:07:27.76–05:07:29.28  占い師信用します。
C5475  05:07:29.16–05:07:30.44  ここで和らがせて
C5476  05:07:35.24–05:07:35.56  るの
H5837  05:07:35.76–05:07:36.80  渋春が嫌い?
C5477  05:07:38.28–05:07:38.52  生
C5478  05:07:40.52–05:07:41.72  み出
H5838  05:07:41.02–05:07:42.46  めちゃくちゃ好きよ。
H5839  05:07:42.62–05:07:43.74  いないことの悲しみ。
H5840  05:07:43.90–05:07:46.46  そう、寂しすぎてここで柔らかせてる。
C5479  05:07:44.36–05:07:44.44  し
H5841  05:07:46.78–05:07:47.90  生み出しちゃった寂しい。
C5480  05:07:46.92–05:07:49.72  ちゃったさみしい少しでもシビハル要素を足そうとしてる
H5842  05:07:47.98–05:07:49.98  少しでもシビハル要素を足そうとしてる
C5481  05:07:50.29–05:07:53.24  やばい最近最近帰ってきましたやばい帰ってきました
H5843  05:07:50.94–05:07:52.46  最近、最近帰ってきました。
H5844  05:07:52.54–05:07:52.86  了解。
H5845  05:07:52.94–05:07:53.50  帰ってきました。
H5846  05:07:53.58–05:07:54.30  お帰り。
C5482  05:07:54.36–05:07:55.96  ここだねナイス
H5847  05:07:54.62–05:07:55.26  ここだね。
H5848  05:07:55.66–05:07:56.30  ない。
C5483  05:07:56.99–05:07:57.80  いつでも行きます
H5849  05:07:57.10–05:07:58.22  いつでも行けます。
```

#### T05:08

```text
C5484  05:08:04.20–05:08:06.28  見えないよな、見えないな、多分
H5850  05:08:04.46–05:08:06.54  見えないよな、見えないな、多分。
C5485  05:08:11.40–05:08:14.12  今からあの犯罪とか持ったら向かうわ犯罪とか
H5851  05:08:11.85–05:08:13.13  あの、犯罪とか持ったら、向かうわ。
H5852  05:08:13.21–05:08:14.73  犯罪とか。
C5486  05:08:19.48–05:08:20.44  誰か持ってたりする?
H5853  05:08:19.69–05:08:20.97  誰か持ってたりする?
C5487  05:08:25.56–05:08:26.52  聞こえなかったえっ?
H5854  05:08:25.77–05:08:26.81  聞こえなかった。
C5488  05:08:36.30–05:08:40.22  えっ何かさ橋の正面入り口の赤い人って誰?
H5855  05:08:36.54–05:08:40.86  え、なんかさ、橋の正面入り口の赤い人って誰?
C5489  05:08:41.98–05:08:42.70  マンダーマン
H5856  05:08:42.14–05:08:42.38  なんだ
C5490  05:08:44.94–05:08:47.34  ダー今から薬買ってバイクですぐ行くわはよ
H5857  05:08:45.10–05:08:47.10  今から薬買ってバイクですぐ行くわ。
H5858  05:08:47.18–05:08:47.26  はい
```

#### T05:09

```text
C5491  05:09:01.90–05:09:03.10  みんな開始できる位置いる?
H5859  05:09:01.98–05:09:03.10  みんな開始できる位置いる?
C5492  05:09:05.18–05:09:06.22  いますOK
H5860  05:09:05.42–05:09:05.58  います
H5861  05:09:06.22–05:09:06.46  o k
C5493  05:09:08.66–05:09:09.62  カナエさん来れる?
H5862  05:09:08.86–05:09:10.06  大さん来れる?
C5494  05:09:10.26–05:09:10.90  OK
H5863  05:09:10.38–05:09:10.70  ok
C5495  05:09:28.34–05:09:29.14  カナエさん?
H5864  05:09:28.62–05:09:29.58  前さん?
C5496  05:09:33.62–05:09:34.42  カナエさん?
H5865  05:09:33.82–05:09:34.86  金井さん?
C5497  05:09:36.10–05:09:37.78  今もしかしたらバイク買うって言ってたから、
H5866  05:09:36.14–05:09:37.98  今もしかしてバイク買うって言ってたから、
C5498  05:09:37.78–05:09:38.18  あれかも。
H5867  05:09:37.98–05:09:38.86  あれかも。
C5499  05:09:39.06–05:09:39.38  OK?
H5868  05:09:39.18–05:09:39.66  だっけ?
C5500  05:09:39.94–05:09:40.18  うん。
H5869  05:09:40.14–05:09:40.78  うん。
H5870  05:09:44.94–05:09:46.62  ちょっとね、あのバグったから、あれ出した
C5501  05:09:44.96–05:09:46.48  ちょっとねあのバグってたからあれ出した
C5502  05:09:49.92–05:09:50.08  あっ
C5503  05:09:52.96–05:09:55.04  さあなんかモンドが落ちパしたいって言ってた
H5871  05:09:53.02–05:09:55.42  さあ、なんかモンドが落ちパしたいって言ってた。
C5504  05:09:55.36–05:09:57.44  ああ今電話かかってきたんでオッケーだよって言ってた
H5872  05:09:55.50–05:09:57.66  あ、今電話かかってきてんだオッケーだよって言った
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 05:10–05:20

[05:10](#t0510) · [05:11](#t0511) · [05:12](#t0512) · [05:13](#t0513) · [05:14](#t0514) · [05:15](#t0515) · [05:16](#t0516) · [05:17](#t0517) · [05:18](#t0518) · [05:19](#t0519)

#### T05:10

```text
C5505  05:10:02.56–05:10:04.32  中でスモーク持ってる人いる?
H5873  05:10:02.77–05:10:04.85  赤でモーク持ってる人いる?
C5506  05:10:05.84–05:10:07.28  持ってないオッケー?
H5874  05:10:06.13–05:10:07.01  持ってない。
H5875  05:10:07.09–05:10:07.33  ok
C5507  05:10:17.38–05:10:17.94  ヘリより誰?
H5876  05:10:17.57–05:10:18.69  ヘリのり誰?
C5508  05:10:17.94–05:10:21.86  稲見ですこれもしかしたらなんだけど金持ちの
H5877  05:10:19.01–05:10:19.97  稲見です。
H5878  05:10:20.13–05:10:23.65  これもしかしたらなんだけど金持ちの、あの2人ともってか、
C5509  05:10:22.58–05:10:26.18  2人ともってか僕もミータイもフリーで出れる状況だったら
H5879  05:10:23.65–05:10:26.69  あの、僕もミータイもフリーで出れる状況だったら、
C5510  05:10:27.06–05:10:30.58  最初僕出て僕が1言うからヘリで一瞬僕のこと追ってくれない?
H5880  05:10:27.25–05:10:29.57  最初僕出て、僕が1言からヘリで一瞬
H5881  05:10:29.73–05:10:30.53  僕のこと追ってくれない?
C5511  05:10:31.30–05:10:34.74  OKその時言ってくれたら追うようにするその時一応もう一回言うわ
H5882  05:10:31.57–05:10:33.57  オッケー、そん時言ってくれた追うようにする。
H5883  05:10:33.65–05:10:35.41  うん、そん時一応もう1回言うわ。
C5512  05:10:35.38–05:10:36.58  何もなかったら追わないよ
H5884  05:10:35.57–05:10:37.17  何もなかったら追わないよ。
C5513  05:10:38.90–05:10:43.86  いや疲れ疲れ言わない時だけでいいや金持ちに見せたいから僕のことを
H5885  05:10:39.09–05:10:41.81  いや、疲れ僕がそれ言えない時だけでいいや。
H5886  05:10:42.37–05:10:44.37  金持ちに見せたいから僕のことを。
H5887  05:10:47.17–05:10:48.13  ピックしたいってことだよね。
C5514  05:10:48.14–05:10:49.34  普通に緊張してる。
H5888  05:10:48.29–05:10:49.41  普通に緊張してる。
C5515  05:10:49.90–05:10:51.82  やばい、大会より緊張してるかも。
H5889  05:10:50.05–05:10:52.05  やばい、大会より緊張してるかも。
C5516  05:10:52.22–05:10:55.18  今、うち結構大会ってリラックスして臨んでたんだな。
H5890  05:10:52.37–05:10:55.73  今うち結構大会ってリラックスして臨んでたんだな。
C5517  05:10:55.98–05:10:57.82  よくないんだけどな、緊張するの。
H5891  05:10:56.21–05:10:57.89  良くないんだけど緊張するの。
H5892  05:10:58.45–05:10:59.89  もう1回言うんだけどさ。
```

#### T05:11

```text
H5893  05:11:02.98–05:11:04.74  かいさん、聞ける今って。
C5518  05:11:06.62–05:11:09.66  自分がめちゃくちゃ慣れてて自信ありますってゲームじゃないから、
H5894  05:11:06.98–05:11:10.02  自分がめちゃくちゃ慣れてて、自信ありますってゲームじゃないから、
C5519  05:11:10.86–05:11:11.82  なおさら緊張する。
H5895  05:11:10.98–05:11:11.94  なおさら緊張する。
H5896  05:11:12.10–05:11:14.34  まず最初にサウさんに出てもらおうと思ってて、
C5520  05:11:13.18–05:11:13.58  予
H5897  05:11:14.34–05:11:15.46  その後に出る感じにする。
C5521  05:11:15.42–05:11:19.18  想外のミスとか起こすからさ、慣れてないと。
H5898  05:11:15.62–05:11:17.14  予想外のミスとか起こすからさ
H5899  05:11:18.58–05:11:19.46  慣れてないと。
H5900  05:11:19.94–05:11:22.26  うん、ま一番最初に出るのサウさんでいい?
C5522  05:11:20.08–05:11:21.92  まあ一番最初に出るのサウさんでいい?
C5523  05:11:22.16–05:11:24.08  慣れてるゲームだとあんま緊張しないんだけど
H5901  05:11:22.34–05:11:24.74  慣れてるゲームだとあんま緊張しないんだけど、
C5524  05:11:25.11–05:11:27.60  予想外のこと起きないから出ます
H5902  05:11:25.22–05:11:26.90  予想外のこと起きないから。
C5525  05:11:30.16–05:11:32.32  自信ないやつの方が緊張する
H5903  05:11:30.18–05:11:32.58  うん、自信ないやつの方が緊張する。
H5904  05:11:33.90–05:11:34.14  よい
C5526  05:11:35.52–05:11:36.96  えっこれトラックやっちゃうね
H5905  05:11:35.58–05:11:37.66  えこれトラック焼いちゃうね。
C5527  05:11:39.52–05:11:40.24  だから話そう
H5906  05:11:39.74–05:11:40.54  だから話そう
C5528  05:11:45.60–05:11:46.56  みんな準備OK?
H5907  05:11:45.82–05:11:47.10  みんな準備オッケー?
C5529  05:11:47.60–05:11:55.48  OKOKですお前さんの準備ができてるんだったら始めれるけどうんOK始めるね。
H5908  05:11:47.74–05:11:49.58  ok okokです
H5909  05:11:50.46–05:11:53.10  えさんも準備ができてるんだったら始めれるけど。
H5910  05:11:53.18–05:11:53.90  うん、オッケー
H5911  05:11:54.70–05:11:55.58  始めるね。
C5530  05:11:55.88–05:11:57.16  一瞬トイレ行くから始めといて。
H5912  05:11:55.98–05:11:57.82  一緒にトイレ行くから始めといて。
```

#### T05:12

```text
C5531  05:12:00.36–05:12:03.23  君さんこれ鍵ないからトラックの鍵閉めらんない。
H5913  05:12:00.62–05:12:03.66  みさん、これ鍵ないからトラックの鍵閉めらんない。
C5532  05:12:03.23–05:12:06.92  鍵は閉めなくていいよ。
H5914  05:12:05.78–05:12:07.46  あ、鍵は閉めなくていいよ。
C5533  05:12:07.32–05:12:07.72  オッケー。
H5915  05:12:07.54–05:12:08.26  ok。
C5534  05:12:08.28–05:12:10.52  これ通知行くまでは緑の薬は飲まなくていいよね。
H5916  05:12:08.34–05:12:10.98  これ、通知行くまでは緑の薬は飲まなくていいよね、
C5535  05:12:10.76–05:12:11.08  まだ。
H5917  05:12:10.98–05:12:11.62  まだ。
C5536  05:12:12.60–05:12:14.12  タイが合図くれるって言ってたよ。
H5918  05:12:12.90–05:12:14.82  タイガー合図くれるって言ってたよ。
C5537  05:12:14.84–05:12:15.64  はい、ありがとうございます。
H5919  05:12:14.90–05:12:16.18  はい、ありがとうございます。
C5538  05:12:17.08–05:12:17.88  やばい、食べちゃった。
H5920  05:12:17.14–05:12:18.02  やばい、食べちゃった。
C5539  05:12:17.96–05:12:18.36  まあいいや。
H5921  05:12:18.10–05:12:18.98  まあいいや。
C5540  05:12:29.68–05:12:32.72  表面入り口見てほしいんだけど、トラックもっと前の方がいいと思う?
H5922  05:12:30.02–05:12:33.30  照明入り口見て欲しいんだけど、トラックもっと前の方がいいと思う?
C5541  05:12:32.72–05:12:32.88  屋
C5542  05:12:38.40–05:12:39.20  上から見える?
H5923  05:12:38.43–05:12:39.71  屋上が見える?
C5543  05:12:40.88–05:12:41.68  もう一回やってもらっていい?
H5924  05:12:40.99–05:12:42.27  もう一回やってもらっていい?
C5544  05:12:43.20–05:12:44.64  こんなもんでいいかな?
H5925  05:12:43.39–05:12:44.75  こんなもんでいいかな
C5545  05:12:45.28–05:12:46.80  そんなもんしか無理そうだけど。
H5926  05:12:46.27–05:12:47.95  無理そうだけど無理じゃない?
C5546  05:12:47.92–05:12:48.80  大丈夫だと思うけど。
H5927  05:12:48.11–05:12:49.47  大丈夫だと思うけど。
C5547  05:12:49.44–05:12:49.92  OK。
H5928  05:12:49.63–05:12:49.87  ok
```

#### T05:13

```text
C5548  05:13:12.58–05:13:14.58  あの薬飲んで大丈夫だよ。
H5929  05:13:12.84–05:13:14.76  あの、薬飲んで大丈夫だよ。
C5549  05:13:14.58–05:13:14.98  オッケー。
H5930  05:13:14.92–05:13:15.32  オッケー
C5550  05:13:15.86–05:13:16.26  オッケー。
H5931  05:13:15.96–05:13:20.12  オイ薬はこれさ、武器持ったまま飲めんだよね、
C5551  05:13:16.82–05:13:19.70  薬はこれさ、武器持ったまま飲めんだよね。
C5552  05:13:19.86–05:13:20.34  飲めるわ。
H5932  05:13:20.12–05:13:20.36  ミロ
C5553  05:13:21.94–05:13:22.66  ええ、例えば。
H5933  05:13:22.04–05:13:22.84  え、例えば
C5554  05:13:25.70–05:13:27.70  三番レッドリバイブが三番。
H5934  05:13:25.88–05:13:28.12  そのレッドリバイブが私これ
C5555  05:13:28.74–05:13:29.46  隙間空いてる?
H5935  05:13:28.92–05:13:30.12  隙間空いてる。
C5556  05:13:30.66–05:13:31.70  入れちゃう?
H5936  05:13:30.76–05:13:32.20  入れちゃう?
C5557  05:13:32.50–05:13:33.06  入れちゃう。
H5937  05:13:32.68–05:13:34.60  入れちゃう、後ろケが。
C5558  05:13:33.06–05:13:33.94  後ろケツが。
C5559  05:13:35.14–05:13:38.26  多分入れなかったけど入れちゃうね。
H5938  05:13:35.24–05:13:37.00  あ、もう入れなかったけど。
H5939  05:13:37.32–05:13:38.20  入れちゃうね。
C5560  05:13:38.50–05:13:38.98  そこはね。
H5940  05:13:38.80–05:13:40.64  そこはね、一応入れても大丈夫。
C5561  05:13:38.98–05:13:40.42  一応入れても大丈夫。
C5562  05:13:40.50–05:13:43.70  入れないは無理だから、バイク凸とかを止めるためのトラックだから、
H5941  05:13:40.72–05:13:44.16  入れないは無理だから、バイク凸とかを止めるためのトラックだから、
C5563  05:13:44.10–05:13:45.78  歩きは入っちゃうのは仕方ないかも。
H5942  05:13:44.32–05:13:46.64  歩きは入っちゃうのは仕方ないかも、これ。
C5564  05:13:45.78–05:13:46.02  これ。
C5565  05:13:48.98–05:13:50.10  どう詰めても入れる?
H5943  05:13:49.20–05:13:50.24  どう詰めても入れる。
C5566  05:13:50.10–05:13:51.30  あのばあのポールがある。
H5944  05:13:50.32–05:13:52.16  あの、あの、ポールがある以上。
C5567  05:13:51.30–05:13:51.62  以上。
H5945  05:13:54.08–05:13:57.28  え、なんか私がスリムすぎて入れただけだったっぽい。
C5568  05:13:54.10–05:13:56.74  え、なんか私がスリムすぎて入れただけだったっぽい。
C5569  05:13:57.54–05:13:58.18  やばい。
H5946  05:13:57.76–05:13:58.24  やばい。
H5947  05:13:58.32–05:14:01.36  え、なんか今歩いたけど、入れなかった。
C5570  05:13:58.34–05:13:58.66  選ぶ。
C5571  05:13:58.66–05:14:00.42  今歩いたけど入れなかった。
```

#### T05:14

```text
C5572  05:14:03.18–05:14:04.22  出なかったけど出れた
H5948  05:14:03.28–05:14:04.80  出れなかったけど、出れた。
C5573  05:14:17.26–05:14:20.54  あんま削れたら顔出さないであんま着直した方がいいな。
H5949  05:14:17.50–05:14:21.26  あんま削れたら顔出さないで、あんま着直した方がいいな。
C5574  05:14:34.38–05:14:40.14  みんな強いからいけるぞOKいくぞぴょんいくぞぴ
H5950  05:14:34.54–05:14:36.30  みんな強えから行けるぞ!
H5951  05:14:36.46–05:14:37.50  オゲ行行くぞ!
H5952  05:14:38.59–05:14:39.07  行くぞ!
C5575  05:14:41.34–05:14:43.58  ょんぴょん
C5576  05:14:45.98–05:14:46.94  ぴょんぴょ
H5953  05:14:46.19–05:14:47.47  ぴょーん。
C5577  05:14:53.90–05:14:59.74  ん右のドアめっちゃ開くんかないや爆発してから開き具合で見ればいいか
H5954  05:14:54.35–05:14:56.59  右もドアめっちゃ開くんかな。
H5955  05:14:56.67–05:15:00.27  いや、爆発してから開き具合で見ればいいか。
```

#### T05:15

```text
C5578  05:15:01.66–05:15:02.38  これで見て
H5956  05:15:01.87–05:15:02.35  これで見て
C5579  05:15:04.22–05:15:05.02  こっち見るしかないな
H5957  05:15:04.59–05:15:05.71  みるしかないな。
C5580  05:15:10.70–05:15:11.66  タイピングがある
H5958  05:15:11.04–05:15:12.88  タイピングがあるなんて聞いてないの
C5581  05:15:15.18–05:15:15.82  なんて聞いてない。
H5959  05:15:15.36–05:15:16.48  監督きた後練習した
C5582  05:15:21.02–05:15:21.18  どう?
H5960  05:15:21.12–05:15:21.60  どう?
C5583  05:15:21.83–05:15:22.62  気持ちのほどは?
H5961  05:15:22.08–05:15:23.04  気持ちのほどは?
C5584  05:15:23.10–05:15:26.62  え、やばい、今ね、大会より緊張してんだけどって話してた。
H5962  05:15:23.12–05:15:27.20  え、やばい、まあね、し大会より緊張してんだけどって話してた。
C5585  05:15:27.74–05:15:29.90  さっきのさ、結構その、
H5963  05:15:28.08–05:15:30.00  さっきのさ、結構その
C5586  05:15:31.18–05:15:34.78  今後こうしていこうよみたいな話の流れあったから、
H5964  05:15:31.28–05:15:34.96  今後こうしていこうよみたいな話の流れあったから
C5587  05:15:35.74–05:15:38.70  からの、初めての大型やん、あの話からの。
H5965  05:15:36.24–05:15:38.96  の初めての大型やんあの話からの。
C5588  05:15:39.56–05:15:41.48  ちょっとピリッとしたよねえっそうだから今ね、
H5966  05:15:39.67–05:15:40.55  ちょっとピリッとしたね。
H5967  05:15:40.63–05:15:44.07  え、そうだから今ね、めっちゃ緊張してるから、
C5589  05:15:41.48–05:15:47.96  めっちゃ緊張してるから今までの大会史上一番緊張してるみたいな正面1枚正面1枚
H5968  05:15:44.07–05:15:46.63  今までの大会史上一番緊張してるみたいな。
H5969  05:15:46.71–05:15:48.55  あ、正面1枚正面1枚正面
C5590  05:15:48.20–05:15:48.84  正面1枚了解
C5591  05:15:50.84–05:15:51.56  今北側にパト?
H5970  05:15:50.95–05:15:52.07  今北側にパト?
C5592  05:15:51.56–05:15:51.88  了
C5593  05:15:52.92–05:15:53.16  解
H5971  05:15:53.03–05:15:53.19  了解
C5594  05:15:58.36–05:15:58.84  パンクしてる
H5972  05:15:58.79–05:15:59.11  してる
```

#### T05:16

```text
H5973  05:16:03.27–05:16:05.27  あ、なんか別っぽいあれ。
C5595  05:16:03.32–05:16:04.76  あっ何か別っぽいあれ
C5596  05:16:08.12–05:16:09.72  別えっ?
H5974  05:16:08.31–05:16:08.63  別
C5597  05:16:11.46–05:16:11.94  まあまあいいよ。
H5975  05:16:11.68–05:16:12.64  まあまあいいよ。
C5598  05:16:12.66–05:16:13.38  うん見えないね
H5976  05:16:12.72–05:16:13.52  うん、見えない
C5599  05:16:17.46–05:16:20.50  多分これ最初に多分ねトラックをどかすが最初だから相手。
H5977  05:16:18.00–05:16:20.32  最初に多分ね、トラックをどかすが最初だから、
H5978  05:16:20.32–05:16:21.04  相手。
C5600  05:16:33.30–05:16:38.66  ライ君さこれ8級の後ろのはしごの上りってそんなずっとは見れてないよね。
H5979  05:16:33.44–05:16:37.36  ライ君さあ、これ89の後ろのはしごの登りって、
H5980  05:16:37.36–05:16:38.72  そんなずっとは見れてないよね。
C5601  05:16:39.06–05:16:44.58  あのねもうほぼ見れないと思ってほしいこの作戦はOKOKOKじゃあ俺基本的に見るわ了解
H5981  05:16:39.33–05:16:41.17  あのね、もうほぼ見れないと思ってほしい。
H5982  05:16:41.25–05:16:44.21  この作戦だったら、じゃあ、俺基本的に見るわ。
H5983  05:16:44.29–05:16:45.09  了解。
C5602  05:16:49.02–05:16:51.74  89のカバー、私重点的にするから、
H5984  05:16:49.25–05:16:52.85  89のカバー、私重点的にするから、もしやばかったら、
C5603  05:16:51.82–05:16:56.14  もしやばかったらこっち側の裏目ちゃんこれうちの声聞こえてる?
H5985  05:16:52.85–05:16:53.89  こっち側の。
H5986  05:16:55.01–05:16:56.21  これ、うちの声聞こえてる?
C5604  05:16:57.90–05:16:59.18  開いてるよOK
H5987  05:16:57.97–05:16:58.53  開いてるよ。
H5988  05:16:58.85–05:16:59.09  ok
```

#### T05:17

```text
C5605  05:17:16.72–05:17:22.32  今から金庫行きます了解はい通知ってそのあとかな
H5989  05:17:16.82–05:17:18.50  今から金庫行きます。
H5990  05:17:19.22–05:17:19.78  はい。
H5991  05:17:19.86–05:17:20.50  はい。
H5992  05:17:20.98–05:17:22.82  通知ってその後かな?
C5606  05:17:23.12–05:17:25.84  もう多分行ってると思うんだけどなあっそう
H5993  05:17:23.30–05:17:25.46  もう多分行ってると思うんだけどな。
H5994  05:17:25.54–05:17:26.34  あ、そう。
C5607  05:17:26.47–05:17:31.84  まだ現場何も来てないうんお母さんいわくハッキング始めたらっていう
H5995  05:17:26.66–05:17:28.18  まだ現場何も来てない。
H5996  05:17:28.26–05:17:28.58  うん。
H5997  05:17:28.90–05:17:31.06  母さん曰く、ハッキング
H5998  05:17:31.06–05:17:32.66  始めたらっていう。
C5608  05:17:34.56–05:17:37.36  そっから金庫のハッキングするから、そっからかな
H5999  05:17:34.74–05:17:37.94  これ金庫のハッキングするから、そっからかな。
C5609  05:17:43.12–05:17:43.52  了解?
H6000  05:17:43.27–05:17:44.07  了解。
C5610  05:17:54.46–05:17:55.18  扉開けて、
H6001  05:17:54.63–05:17:55.67  扉開けて、
C5611  05:17:56.62–05:17:57.42  そう、ハッキングして
H6002  05:17:56.63–05:17:57.59  そうハッキングして。
```

#### T05:18

```text
C5612  05:18:00.14–05:18:02.54  あっあのこれレーザーがダメ
H6003  05:18:00.23–05:18:02.87  あ、あの、これレーザーはダメ。
C5613  05:18:03.58–05:18:07.34  扉失敗は大丈夫だけど、レーザーに当たったら失敗
H6004  05:18:03.99–05:18:06.63  扉の失敗は大丈夫だけど、レーザーに当たったら失敗
H6005  05:18:07.59–05:18:07.83  するから。
C5614  05:18:13.34–05:18:14.30  プロが1台来た了
H6006  05:18:13.43–05:18:14.47  プロが1台来た
H6007  05:18:15.43–05:18:15.75  了解
H6008  05:18:16.39–05:18:17.19  オッケー了解
C5615  05:18:16.46–05:18:16.94  解了解
C5616  05:18:22.28–05:18:24.20  このギミックできるめっちゃ高め飛んでる今。
H6009  05:18:22.47–05:18:23.11  このゲープできる?
H6010  05:18:23.19–05:18:24.87  めっちゃ高め飛んでる今。
C5617  05:18:25.72–05:18:26.28  高め了解
H6011  05:18:25.83–05:18:26.39  高め了解
C5618  05:18:29.88–05:18:33.56  めっちゃ見とくけどホテル裏から止めてたりしたら教えてほしいな。
H6012  05:18:30.07–05:18:34.47  めっちゃ見たけど、ホテル裏から止めてたりしたら教えてほしいな了解?
C5619  05:18:33.96–05:18:34.44  了解。
C5620  05:18:34.44–05:18:35.40  黒が2台目かな
H6013  05:18:34.63–05:18:35.91  プロが2台目かな。
C5621  05:18:38.28–05:18:39.88  23と24の間ぐらいにいるよ
H6014  05:18:38.58–05:18:40.58  23と24の間ぐらいにいるよ。
H6015  05:18:42.34–05:18:46.18  あ、3台目来た、3台、3台ホテル側行くかもしんない。
C5622  05:18:42.36–05:18:43.88  あっ3台目来た3台3台。
C5623  05:18:44.44–05:18:47.64  ホテル側行くかもしんない2324でハト来てる?
H6016  05:18:46.26–05:18:47.06  2324上。
H6017  05:18:47.22–05:18:48.02  パト来てる?
C5624  05:18:51.58–05:18:53.02  東側からパトー。
H6018  05:18:51.86–05:18:53.06  東側からパト
C5625  05:18:56.30–05:18:58.06  あや奥のギミック先にやっちゃうわ両方。
H6019  05:18:56.42–05:18:58.66  カー奥のギミック先にやっちゃうわ、両方。
C5626  05:18:59.10–05:18:59.74  あ、オッケー。
H6020  05:18:59.30–05:18:59.78  オッケー?
C5627  05:18:59.98–05:19:01.50  二三上いるよ、二三上今。
```

#### T05:19

```text
H6021  05:19:00.10–05:19:01.94  23上いるよ、23上今。
C5628  05:19:01.98–05:19:02.62  オッケー、見えてる。
H6022  05:19:02.02–05:19:02.82  オッケー、見えてるよ。
C5629  05:19:02.62–05:19:03.02  了解。
H6023  05:19:02.90–05:19:05.78  やばい、ギリ届いてないわ。
C5630  05:19:04.06–05:19:05.18  それ、ギリ届いてないわ。
C5631  05:19:14.06–05:19:15.10  クラウン側一台。
H6024  05:19:14.22–05:19:17.66  クラウン側1台、24上、1台いる
C5632  05:19:15.98–05:19:16.38  二四上。
C5633  05:19:17.10–05:19:17.42  一台。
C5634  05:19:19.02–05:19:20.78  高級住宅方面パトカー。
H6025  05:19:19.18–05:19:20.86  高級住宅方面パトカー。
C5635  05:19:20.78–05:19:22.38  九五側一ね、九五側一。
H6026  05:19:20.94–05:19:22.86  9号側1ね、9号側1。
C5636  05:19:22.82–05:19:25.22  かなり上にかなり上に1台いるあとヘリ
H6027  05:19:23.02–05:19:25.82  かなり上に、かなり上に1台いるあたヘリ。
C5637  05:19:26.10–05:19:29.46  89裏に下ろす可能性あるから気をつけてうん89が1台
H6028  05:19:26.14–05:19:28.30  89裏に下ろす可能性あるから気をつけて。
H6029  05:19:28.46–05:19:29.66  うん、89か1台
H6030  05:19:31.74–05:19:34.54  ただこれ奥のさ、金取っとくから奥の義務化やっちゃいな。
C5638  05:19:31.78–05:19:37.14  ただこれ奥のさ金取っとくから奥のギミックやっちゃいな頑張れ屋上組レーザー消えたけど
H6031  05:19:34.62–05:19:35.90  頑張れ屋上組。
H6032  05:19:36.38–05:19:37.74  リーザ消えたけど。
C5639  05:19:38.66–05:19:43.62  89の全部終わったからかもやばい何か50分出てきたよタヤ何これ
H6033  05:19:39.04–05:19:40.40  89の全部終わったから
H6034  05:19:41.04–05:19:44.16  やばい、なんか50分出てきたよ、たや何これ?
C5640  05:19:46.34–05:19:48.42  これあれが消える時間だから大丈夫
H6035  05:19:46.56–05:19:49.04  これ、あれが消える時間だから大丈夫。
H6036  05:19:50.00–05:19:50.88  わかんないあれじゃ
C5641  05:19:51.94–05:19:52.50  あっあれ?
H6037  05:19:52.00–05:19:53.04  あれ?
C5642  05:19:54.42–05:19:59.42  消滅しちゃう34近くパトカーいるかもだから気をつけて
H6038  05:19:54.64–05:19:56.08  消滅4消滅しちゃう
H6039  05:19:56.88–05:19:59.68  3、4近くパトカーいるかもだから気をつけて。
C5643  05:19:59.74–05:20:04.14  パラシュートパラシュート89パラシュート89パラシュートねガレージ前パラシュート了
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 05:20–05:30

[05:20](#t0520) · [05:21](#t0521) · [05:22](#t0522) · [05:23](#t0523) · [05:24](#t0524) · [05:25](#t0525) · [05:26](#t0526) · [05:27](#t0527) · [05:28](#t0528) · [05:29](#t0529)

#### T05:20

```text
H6040  05:20:02.72–05:20:04.64  パラシュートね、ガレージ前パラシュート。
C5644  05:20:05.50–05:20:12.06  解これ聞いてあの救急側の道路にパトカーが10台くらい集まってる了解了解了解了解
H6041  05:20:05.60–05:20:09.84  これ聞いて、あの、救急側の道路にパトカーが10台くらい集まってる。
H6042  05:20:10.55–05:20:10.95  了解?
H6043  05:20:11.03–05:20:11.59  了解?
H6044  05:20:11.67–05:20:12.31  了解了解
C5645  05:20:13.26–05:20:14.06  パラシュート大丈夫?
H6045  05:20:13.35–05:20:14.63  パラシュート大丈夫?
C5646  05:20:16.46–05:20:18.30  これ一気に正面来るよ多分了
H6046  05:20:16.55–05:20:18.79  これ一気に正面来るよ、多分。
C5647  05:20:19.58–05:20:20.62  解はいはいはい
H6047  05:20:19.59–05:20:20.07  了解?
H6048  05:20:20.15–05:20:20.63  はいはいはい
C5648  05:20:21.82–05:20:22.94  ああOKお願いしますね
C5649  05:20:25.74–05:20:26.54  ごめんあのみんな
H6049  05:20:25.91–05:20:26.87  ごめん、あのみんな
H6050  05:20:27.67–05:20:29.59  金持ち金井さんになった。
C5650  05:20:27.72–05:20:34.20  金持ちかなえさんになった正面からこっちからのほうが安全だな23が奥気をつけてね
H6051  05:20:29.75–05:20:29.99  正面
H6052  05:20:31.19–05:20:32.55  こっちからだもん安全だな。
H6053  05:20:32.79–05:20:34.71  23が奥気をつけてね。
C5651  05:20:36.12–05:20:37.40  24上上
H6054  05:20:36.31–05:20:37.91  24上空。
H6055  05:20:39.54–05:20:39.86  オッケ
H6056  05:20:39.86–05:20:55.54  ー?
C5652  05:20:54.60–05:20:54.92  空
C5653  05:20:56.04–05:21:00.60  今救急の方パトカー10台くらい集まってるまだ動いてない了解了解了解
H6057  05:20:56.18–05:20:58.74  今、救急の方、パトカー10台くらい集まってる。
H6058  05:20:58.82–05:20:59.62  まだ動いてない。
H6059  05:20:59.70–05:21:00.26  了解、了解。
```

#### T05:21

```text
H6060  05:21:00.34–05:21:01.14  了解?
C5654  05:21:01.46–05:21:08.50  見といてほしい24上に2台24上2台ヘリいるよこっち3台側いるわ
H6061  05:21:01.62–05:21:02.18  見といてほしい。
H6062  05:21:03.94–05:21:07.06  24上に2台、24に2台減りいるよ。
H6063  05:21:07.66–05:21:09.26  こっち3台側いるわ。
C5655  05:21:09.78–05:21:14.74  24側に全部3台南に3台オッケーこのアタックは俺カバー行くわ
H6064  05:21:10.06–05:21:12.38  24側に全部3台南に3台。
H6065  05:21:12.54–05:21:12.94  オッケー
H6066  05:21:13.58–05:21:15.34  このアタックは俺カバ行くわ。
C5656  05:21:15.30–05:21:18.58  やっぱパシフィックは最初屋上合戦って言うけど、
H6067  05:21:15.50–05:21:18.94  やっぱバシックは最初屋上合戦って言うけど、
C5657  05:21:18.66–05:21:22.42  マジでそうなんだなクラウン上に1台そうじゃないと近づけないもんな
H6068  05:21:18.94–05:21:20.06  マジでそうなんだな。
H6069  05:21:20.14–05:21:21.18  クラウン上に1台。
H6070  05:21:21.26–05:21:22.62  そうじゃなきゃ近づけないもんな
C5658  05:21:24.50–05:21:25.14  24前向
H6071  05:21:24.62–05:21:25.34  24前より
C5659  05:21:26.50–05:21:27.22  き24見る?
H6072  05:21:26.70–05:21:27.42  24見る?
C5660  05:21:27.30–05:21:28.42  頑張れ屋上組
H6073  05:21:27.50–05:21:28.94  頑張れ屋上組。
C5661  05:21:32.14–05:21:36.14  ナイス火吹いた火吹いたナイスナイスナイス動いた動いた動いた正
H6074  05:21:32.14–05:21:33.82  ナイス火浮いた火浮いた。
H6075  05:21:33.98–05:21:35.66  ナイス、ナイスナイス、動いてる、動いて動いて
C5662  05:21:36.46–05:21:41.18  面来た正面来た正面来たよ89見て8989見るよ89見る
H6076  05:21:37.42–05:21:39.26  正面来たよ89見て89。
H6077  05:21:40.01–05:21:40.25  オッケー、
H6078  05:21:41.29–05:21:42.81  走ってる、止まってる、止まってる、止まってる
C5663  05:21:41.34–05:21:45.58  よそれ止まってる止まってる止まってる正面10台ね正面ナイス
H6079  05:21:43.45–05:21:43.69  10台
H6080  05:21:44.41–05:21:45.21  10台ね、正面
C5664  05:21:46.06–05:21:48.94  みんな聞ける回収入り口見て入り口みんな入り口見て
H6081  05:21:46.25–05:21:47.21  みんな聞ける、回収。
H6082  05:21:47.29–05:21:49.13  入り口見て、入り口、みんな入り口見て。
C5665  05:21:49.42–05:21:53.34  OKOKOKOK取られた24取られたプリスさん生きてる?
H6083  05:21:49.45–05:21:50.97  オッケー、オッケー、オッケー、了解了解。
H6084  05:21:51.21–05:21:52.65  取られた、24取られた?
H6085  05:21:52.73–05:21:53.77  プリッサ行ってる?
C5666  05:21:53.90–05:21:57.26  生きてる生きてるごめんやれんかったわ24取られたからね注意ね
H6086  05:21:54.57–05:21:54.81  生きてる。
H6087  05:21:54.89–05:21:55.85  ごめんやれんかったわ。
H6088  05:21:55.93–05:21:57.77  24取られたからね、注意ね。
C5667  05:21:58.06–05:22:01.98  入り口正面入り口めちゃくちゃいるわ正面入り口トラック前トラック前
H6089  05:21:58.25–05:22:00.33  入り口、正面入り口めちゃくちゃいるわ。
```

#### T05:22

```text
H6090  05:22:00.41–05:22:03.93  正面1枚見て、トラック前、トラック前俺さ、
H6091  05:22:04.09–05:22:05.77  入った、2人でゆっくり入った?
C5668  05:22:06.14–05:22:07.26  正面2人はいる
H6092  05:22:06.33–05:22:06.49  正
H6093  05:22:06.49–05:22:07.77  面2人はいる。
H6094  05:22:08.09–05:22:08.73  正面。
C5669  05:22:10.38–05:22:13.58  241人倒した241人倒した今死んだんじゃねえ頭で
H6095  05:22:10.64–05:22:12.56  241人倒した、241人倒した。
C5670  05:22:16.22–05:22:17.90  24の上のやつは1人倒した
H6096  05:22:16.40–05:22:18.88  24の上のやつは1人倒して気すんな正面
C5671  05:22:22.94–05:22:28.30  23死んだかなあっ24か24死んだ正面4人正面4人死んだ正面4人死んだ
H6097  05:22:23.20–05:22:24.40  23死んだかな?
H6098  05:22:24.48–05:22:28.64  あ、24か24正面4人正面4人死んだ、正面4人死んだ。
C5672  05:22:28.62–05:22:32.22  24上まだね正面2枚いる正面2枚いる見てこれ見て
H6099  05:22:28.72–05:22:31.44  24目だまだね、正面2枚いる正面2枚いる。
H6100  05:22:31.52–05:22:32.48  見て、これ見て。
C5673  05:22:32.54–05:22:35.34  正面1枚あと2枚いる2枚いるまだまだ2枚いる正面中いる中いる
H6101  05:22:32.56–05:22:33.52  正面1枚、あと2枚いる。
H6102  05:22:33.60–05:22:33.84  2枚いる。
H6103  05:22:33.92–05:22:34.56  まだ2枚いる。
H6104  05:22:34.80–05:22:35.20  中いる、中
H6105  05:22:35.36–05:22:36.64  いるオッケーオッケー
C5674  05:22:38.82–05:22:41.14  面のあの車の奥ね。
H6106  05:22:39.12–05:22:39.92  面の、あの、
H6107  05:22:40.56–05:22:41.28  車の奥ね
C5675  05:22:50.38–05:22:55.58  いけなくなったからどっかに下ろしたかもみんな気をつけて屋上の人金持ちの声聞こえる?
H6108  05:22:50.40–05:22:52.08  行けなくなったから、どっかに下ろしたかも。
H6109  05:22:52.16–05:22:53.68  みんな気をつけて、屋上の人死んでる
H6110  05:22:54.56–05:22:56.08  金持ちの声聞こえる?
H6111  05:22:56.56–05:22:57.28  いるよ。
C5676  05:22:57.22–05:22:57.62  先。
```

#### T05:23

```text
C5677  05:23:01.19–05:23:02.47  正面出れる出れない?
H6112  05:23:01.36–05:23:02.64  正面出れる、出れない?
H6113  05:23:02.72–05:23:03.68  ごめん、正面出る。
C5678  05:23:03.29–05:23:05.85  トラックが邪魔、トラックが邪魔。
H6114  05:23:04.24–05:23:07.28  でもトラックが邪魔、トラックが邪魔前に1人いるよ。
C5679  05:23:07.08–05:23:10.92  トラック前に1人トラック前に1人いる了解了解トラックどかされてない
H6115  05:23:07.36–05:23:08.88  トラック前に1人、トラック前に1人いる。
H6116  05:23:10.01–05:23:11.53  トラックどかされてない。
C5680  05:23:11.88–05:23:13.56  正面まだ無理ね正面まだ無理
H6117  05:23:12.41–05:23:14.09  まだ無理ね、正面まだ無理。
C5681  05:23:16.60–05:23:18.84  ヘリまだ2台いる了解
H6118  05:23:16.81–05:23:18.01  ヘリまだ2台いる
H6119  05:23:18.65–05:23:19.45  了解。
C5682  05:23:20.28–05:23:23.80  これ24と正面どっちから出るか迷ってんだけど24上情報ある?
H6120  05:23:20.41–05:23:23.21  これ24と正面、どっちから出るか迷ってんだけどさ、
H6121  05:23:23.21–05:23:24.17  情報ある?
C5683  05:23:24.68–05:23:29.88  了解24上ヘリ2台ね2323上2323上24上ね結構ヘリが見てるぐらい屋
H6122  05:23:24.81–05:23:25.29  了解?
H6123  05:23:25.37–05:23:26.57  2往復ヘリ2台ね。
H6124  05:23:26.65–05:23:30.41  23上232往生で結構ヘリが見てるぐらい。
C5684  05:23:30.84–05:23:35.96  上が落ちてないから正面見るってことだよね24上これ24上4人乗ってるこれ
H6125  05:23:32.97–05:23:34.81  正面見るってことだよね。
H6126  05:23:34.89–05:23:36.57  これ2往復4乗ってるこれ墜落
H6127  05:23:37.53–05:23:40.33  1機終わった2、3前のヘリ1機終わってる。
C5685  05:23:38.04–05:23:40.04  23前のヘリ1機終わってる
C5686  05:23:41.28–05:23:42.64  正面開けれる人います?
H6128  05:23:41.37–05:23:43.21  じゃあ正面開けれる人います?
C5687  05:23:45.12–05:23:49.04  えっと聞いてほしい正面のトラックがずれてないから出れない
H6129  05:23:45.21–05:23:49.53  えっと、聞いてほしい正面のトラックがずれてないから出れない。
C5688  05:23:49.76–05:23:55.36  ヘリ一旦離脱ヘリ一旦離脱24上取られてるからね24上取られたからね今オッケーオッケー
H6130  05:23:50.25–05:23:51.29  ヘリ一旦離脱ヘリ
H6131  05:23:52.01–05:23:53.05  ウム取られてるからね。
H6132  05:23:53.13–05:23:54.33  24上取られたからね、今
C5689  05:23:56.72–05:24:00.16  でも警察はだいぶ死んでるよ6人ぐらい死んでるよちょっとどいてそこ
H6133  05:23:56.81–05:23:59.37  でも警察はだいぶ死んでるよ、6人ぐらい死んでるよ。
H6134  05:23:59.61–05:24:00.33  ちょっとどいてそこ
```

#### T05:24

```text
C5690  05:24:00.88–05:24:04.48  オッケーオッケーオッケーオッケーオッケーオッケーオッケ
H6135  05:24:01.13–05:24:03.93  せん、俺一旦一旦離脱してるから報告ターンもらってもいい
C5691  05:24:09.04–05:24:09.20  ー
C5692  05:24:10.88–05:24:12.32  ヘリ今んとこ見えないわ、屋上。
H6136  05:24:11.14–05:24:12.66  ヘリ今んとこ見えないわ屋上。
H6137  05:24:12.74–05:24:15.06  金井さんあ、両正面いるいるいる、グルキル
C5693  05:24:13.04–05:24:14.32  あ、いるよ、正面いるいるいるいる。
C5694  05:24:14.32–05:24:14.80  グレ来てる。
C5695  05:24:15.68–05:24:16.08  グレ来てる。
H6138  05:24:15.70–05:24:16.26  グルキル
C5696  05:24:17.84–05:24:18.08  どうした?
H6139  05:24:17.86–05:24:18.26  どうした?
C5697  05:24:18.16–05:24:18.48  どうした?
H6140  05:24:18.34–05:24:19.06  どうした?
C5698  05:24:19.28–05:24:21.52  あ、いや、あの、手前にいるかも、この張り付きの。
H6141  05:24:19.38–05:24:21.70  あ、いや、あの、手前にいるかも、この貼り付けが。
C5699  05:24:21.52–05:24:22.72  正面いるよ、正面いる。
H6142  05:24:21.78–05:24:22.98  正面、リオ正面いる
C5700  05:24:25.68–05:24:26.40  ちょっと道を開けた。
H6143  05:24:25.94–05:24:28.50  道を開けたリモセオ側見てあげて。
C5701  05:24:26.40–05:24:28.16  リモセン24側見てあげて。
C5702  05:24:28.48–05:24:29.20  24側了解。
H6144  05:24:28.66–05:24:29.86  24側了解。
C5703  05:24:30.16–05:24:30.88  トラックどない?
H6145  05:24:30.34–05:24:31.30  ラックどない?
C5704  05:24:31.76–05:24:33.12  トラックまだある、まだある。
H6146  05:24:31.94–05:24:33.62  ラックまだある、まだある。
C5705  05:24:33.52–05:24:35.68  24側1人、ちょっと俺、撃たれてるわ。
H6147  05:24:33.78–05:24:35.86  24が1人、ちょっと俺撃たれてるわ。
C5706  05:24:35.85–05:24:36.40  1回回復する。
H6148  05:24:35.94–05:24:36.66  1回活躍する。
H6149  05:24:36.74–05:24:37.14  オッケー
C5707  05:24:38.00–05:24:38.80  トラック。
H6150  05:24:38.26–05:24:41.06  トラックヘリ24上出れないな。
C5708  05:24:38.88–05:24:39.84  ヘリ24へ。
C5709  05:24:39.84–05:24:41.12  あれ、出れないな。
H6151  05:24:41.58–05:24:45.34  出てくるよ、近づかない方がいいぞ金さん24上はめっちゃいると思った方がいい
C5710  05:24:41.92–05:24:45.12  近づかない方がいいグレーさん24上はめっちゃいると思った方がいい
C5711  05:24:47.28–05:24:49.68  スモーク入ってくる入ってくるかも入ってくるかも
H6152  05:24:48.54–05:24:50.06  入ってくる、入ってくるか、入ってくるかも
C5712  05:24:50.96–05:24:55.92  ガレージ横にパッド止めてるよそれ気をつけてかぶりそうこれ89の人見える?
H6153  05:24:51.18–05:24:53.58  ガレージ横にパト止めてるよ、それ気をつけて。
H6154  05:24:53.74–05:24:54.86  かぶりそうこれ。
H6155  05:24:55.02–05:24:56.06  89の人見える?
C5713  05:24:56.00–05:24:56.64  この真下
H6156  05:24:56.14–05:24:56.86  この真下
C5714  05:24:58.08–05:24:58.40  どこ?
H6157  05:24:58.14–05:24:58.38  どこ?
C5715  05:24:58.88–05:25:04.88  今見えない今見えないあっ今見えてるよヘリヘリ89側ヘリ89側1体高め
H6158  05:24:59.02–05:25:00.46  今見えない今見えない。
```

#### T05:25

```text
H6159  05:25:00.54–05:25:01.50  あ、今見えてるよ。
H6160  05:25:01.58–05:25:03.90  ヘリヘリ89側、ヘリ89側1体
H6161  05:25:04.70–05:25:05.18  高め
C5716  05:25:06.48–05:25:09.20  カバー入るカバー入る俺89了解了解
H6162  05:25:06.62–05:25:08.46  カバー入る、カバー入る、俺89
C5717  05:25:13.68–05:25:14.40  何してる?
H6163  05:25:13.94–05:25:14.90  何してる?
H6164  05:25:16.02–05:25:17.94  24側にヘリずれてってるさや
C5718  05:25:16.12–05:25:17.24  24側にヘリずれてってる。
C5719  05:25:17.40–05:25:17.80  そうや。
C5720  05:25:18.76–05:25:19.32  おーい。
H6165  05:25:18.90–05:25:19.38  おい。
C5721  05:25:19.32–05:25:20.20  OK、確認できた、
H6166  05:25:19.46–05:25:21.14  オッケー、確認できたみよ。
C5722  05:25:25.32–05:25:25.72  24。
H6167  05:25:25.62–05:25:28.18  24裏にずっと隠れてるやついるな、1人。
C5723  05:25:25.72–05:25:27.48  24裏にずっと隠れてるやついるな、1人。
C5724  05:25:31.00–05:25:32.44  トラック前の警察1枚やってる。
H6168  05:25:31.06–05:25:32.98  トラック前の警察1枚やってる。
C5725  05:25:33.00–05:25:34.36  23ヘリ気をつけて、23ヘリ。
H6169  05:25:33.06–05:25:34.50  23ヘリ気をつけて、23ヘリ
C5726  05:25:35.88–05:25:36.76  これ見えんのかな、ここ。
H6170  05:25:35.94–05:25:36.82  これ見えんのかな?
C5727  05:25:36.76–05:25:37.48  1回飯食うわ。
H6171  05:25:36.90–05:25:38.10  1回飯食うわ。
C5728  05:25:38.44–05:25:38.68  OK。
H6172  05:25:38.58–05:25:39.22  オッケー。
C5729  05:25:41.08–05:25:42.12  89上空ヘリ。
H6173  05:25:41.30–05:25:42.58  89上空ヘリ。
C5730  05:25:42.12–05:25:43.24  了解。
C5731  05:25:44.20–05:25:45.00  高めね。
H6174  05:25:44.99–05:25:48.19  ラムち、あの、あれに、トラックに1人は貼り付いてる、
C5732  05:25:45.00–05:25:47.96  ラムチ、あの、あれにトラックに1人は張り付いてる。
C5733  05:25:47.96–05:25:48.92  トラック1人張り付き。
H6175  05:25:48.19–05:25:49.95  トラック1人張り付き1人だけ。
C5734  05:25:48.92–05:25:49.40  1人だけ。
C5735  05:25:49.76–05:25:51.12  地下から出れる場所あるじゃん。
C5736  05:25:51.20–05:25:51.68  24?
H6176  05:25:51.39–05:25:51.87  2 4
C5737  05:25:52.96–05:25:54.08  だけど、どこだっけ?
H6177  05:25:52.99–05:25:54.59  だっけどこだっけ?
C5738  05:25:54.64–05:25:55.36  穴開けるとこ?
C5739  05:25:55.76–05:25:59.12  穴開けてるところを確認。
C5740  05:25:59.92–05:26:00.80  そこでバイク止まって。
```

#### T05:26

```text
C5741  05:26:00.96–05:26:03.04  あとね、24か正面どっちかから出たいんだけど、
H6178  05:26:00.99–05:26:03.31  あとね、24か正面、どっちかから出たいんだけど、
C5742  05:26:03.04–05:26:05.12  今どっちから出るかの情報がなくて。
H6179  05:26:03.39–05:26:05.15  今どっちから出るかがの情報がなってます。
C5743  05:26:05.12–05:26:06.08  左側、左側。
H6180  05:26:05.23–05:26:06.99  左側、左側どの辺
C5744  05:26:06.48–05:26:07.44  どの辺か聞いて。
C5745  05:26:07.92–05:26:09.92  トラックはトラック裏だと思う。
H6181  05:26:08.11–05:26:10.03  トラックはトラックーラーだと思う。
C5746  05:26:09.92–05:26:11.12  それかランプの手前。
H6182  05:26:10.11–05:26:12.43  それかランプの手前、あれ持ってない、ホワイト持ってない?
C5747  05:26:11.12–05:26:11.52  あれ持ってない?
C5748  05:26:11.52–05:26:12.32  ホワイト持ってない?
C5749  05:26:12.32–05:26:13.12  ホワイトで映る。
H6183  05:26:12.51–05:26:13.15  ホワイトで映る。
C5750  05:26:13.52–05:26:16.56  それってさ、そのタイミングでヘリアタックとかは現実的?
H6184  05:26:13.79–05:26:16.51  それってさ、そのタイミングでヘリアタックとかは現実的?
C5751  05:26:16.56–05:26:17.36  現実的ではある。
C5752  05:26:17.36–05:26:18.24  現実的ではあるよ。
H6185  05:26:17.55–05:26:18.91  現実的ではあるよ。
C5753  05:26:19.68–05:26:20.80  正面の状況分かる人いる?
H6186  05:26:19.87–05:26:21.39  正面の状況分かる人いる?
C5754  05:26:23.26–05:26:25.66  正面トラックのとこに1人だけ張り付いてる
H6187  05:26:23.47–05:26:26.11  正面トラックのとこに1人だけ貼り付いてる。
C5755  05:26:26.78–05:26:28.70  この正面のトラック張り付きやれる人いる?
H6188  05:26:26.91–05:26:28.99  この正面のトラック貼り付けあげる人いる?
C5756  05:26:29.74–05:26:33.50  もう一回もう一回正面トラックさ張り付きやれる人いる?
H6189  05:26:29.79–05:26:30.51  もう1回1回
H6190  05:26:31.47–05:26:33.95  正面トラックさ、貼り付けやれる人いる?
C5757  05:26:34.94–05:26:42.14  俺が見ます正面無理だ出て出て左なんだよねホテルホテルホテルホテルこれ降りるかも裏雨と
H6191  05:26:35.07–05:26:35.79  俺が見ます。
H6192  05:26:36.35–05:26:38.11  出て出て左なんだよね。
H6193  05:26:38.27–05:26:39.31  ホテル、ホテルから
H6194  05:26:40.03–05:26:41.07  これ降りるかも。
H6195  05:26:41.39–05:26:44.27  裏雨とたやこれ、あの高速の道
C5758  05:26:43.18–05:26:47.82  高速の道、あのバイクで後ろの道ちょっと行ってほしい進んでてほしい
H6196  05:26:45.14–05:26:47.14  バイクで後ろの道ちょっと行ってほしい。
H6197  05:26:47.22–05:26:48.18  進んでってほしい。
C5759  05:26:48.14–05:26:50.38  まあホテルでもいいよホテルあんまり関係ない
H6198  05:26:48.26–05:26:49.46  ま、ホテルでもいいよ。
H6199  05:26:49.54–05:26:51.06  ホテルあんまり関係ない。
H6200  05:26:51.70–05:26:54.18  ごめんなさい、私、バイク、あの、88に置いちゃってる、
C5760  05:26:51.90–05:26:54.70  私バイク88に置いちゃってる中に入れてない
H6201  05:26:54.18–05:26:54.82  中に入れてない。
C5761  05:26:54.94–05:26:56.62  じゃあじゃあその場でいいや1回タイヤだけでいいや
H6202  05:26:55.06–05:26:55.94  じゃその場でいいよ。
H6203  05:26:56.02–05:26:57.22  1回だけでいいや。
C5762  05:26:58.70–05:27:03.74  でバイク誰だじゃあいや出ない道行くだけ道行くだけそっちにまだね24上いると思う
H6204  05:26:59.06–05:26:59.86  バイク誰だ?
H6205  05:26:59.94–05:27:00.10  じゃあ。
```

#### T05:27

```text
H6206  05:27:00.18–05:27:01.38  いや、全然出ない、道行くだけ。
H6207  05:27:01.46–05:27:01.86  道行くだけ。
H6208  05:27:01.94–05:27:02.42  そっちに行く
H6209  05:27:03.62–05:27:04.26  と思う。
C5763  05:27:04.54–05:27:07.10  ずっと24上ヘリが見てる2台2台
H6210  05:27:04.74–05:27:06.66  ずっと2曜日、ヘリが見てる2台、2台
C5764  05:27:08.46–05:27:13.10  2台だからタイヤそっちに寄せたいあっいるいるいるいるいるそれ5段
H6211  05:27:08.82–05:27:10.42  行けないからタイそっちに寄せたい。
H6212  05:27:10.50–05:27:11.70  あ、いるいる、いる。
H6213  05:27:12.02–05:27:12.42  いる。
H6214  05:27:12.50–05:27:13.62  それ、ボタン。
C5765  05:27:14.22–05:27:16.86  正面さダークとかで行ける人とか何屋
H6215  05:27:14.60–05:27:19.64  正面さ、ダークとかで行ける人とか、何、あの屋上2ピック残ってるとことかあったりする?
C5766  05:27:17.66–05:27:23.02  上2ピック残ってるとことかあったりする私いらない私いらないから俺下ろしてもらっていい?
H6216  05:27:19.72–05:27:21.40  私、いらない、私いらないかもない
H6217  05:27:22.12–05:27:23.16  俺下ろしてもらっていい?
C5767  05:27:23.18–05:27:25.74  これさ89さ89って降りれない1人?
H6218  05:27:23.32–05:27:25.64  これさ、89さ、89って降りれない?
H6219  05:27:25.72–05:27:26.04  1人
H6220  05:27:27.40–05:27:27.72  8 9
C5768  05:27:27.54–05:27:31.38  右張り付いてるよルハさん89あのカゲツ君死んだうんカゲツ
H6221  05:27:28.76–05:27:28.92  さん。
H6222  05:27:29.00–05:27:30.44  89、あのかけて君死んだ。
H6223  05:27:30.60–05:27:31.16  うん、影君
C5769  05:27:31.86–05:27:34.26  君死んだ右サさん乗って乗って乗って乗って乗って
H6224  05:27:32.76–05:27:34.52  さ、23乗って、乗って、乗って、乗って
C5770  05:27:36.66–05:27:37.30  はいってじゃあ
H6225  05:27:37.16–05:27:37.24  いた
C5771  05:27:38.82–05:27:41.62  正面にいる人誰か分かる何色だった髪の色8888
H6226  05:27:39.08–05:27:40.04  正面にいる人、誰か分かる?
H6227  05:27:40.12–05:27:41.88  何色だったかの色88、88
C5772  05:27:45.22–05:27:48.82  のトラックをグレードかすなり車でどかすなりしないとバイクちょっと出れんかもな
H6228  05:27:45.44–05:27:48.00  とトラックをグレード化したり、車へどかせたりしないと、
H6229  05:27:48.00–05:27:49.04  バイクちょっと出れんかもな。
C5773  05:27:49.14–05:27:51.22  リサさんラークに回すリサさんラークに回す
H6230  05:27:49.28–05:27:51.60  リサさん楽に回す、リサさんラクに回す。
C5774  05:27:51.62–05:27:54.10  了解了解これ聞いてほしいかなえさん
H6231  05:27:51.68–05:27:52.56  了解、了解。
H6232  05:27:52.88–05:27:54.40  これ聞いてほしい、金井さん。
H6233  05:27:54.48–05:27:55.28  はいはいはい。
C5775  05:27:54.49–05:27:59.46  はいはいはい多分あのドアを突き破って出るタイプじゃなくって
H6234  05:27:55.36–05:27:56.00  多分、あの
H6235  05:27:56.96–05:27:59.68  ドアを突き破って出るタイプじゃなくって。
H6236  05:27:59.76–05:28:01.28  鍵開けるタイプと正面
```

#### T05:28

```text
C5776  05:28:00.32–05:28:05.76  正面で移動するタイプだと思うえっ移動しない移動しないそれ扉がガレ
H6237  05:28:01.92–05:28:03.84  で移動するタイプだと思う。
H6238  05:28:04.40–05:28:09.12  移動しない移動しないと扉がレージばいいなガレージが必要になって。
C5777  05:28:06.16–05:28:08.72  ージはいないなガレージが1人だけ前回同様なら
C5778  05:28:09.36–05:28:12.48  これさラーク行くんだけど正面玄関のカバー行けばいい?
H6239  05:28:09.44–05:28:12.72  これさ、ラーク行くんだけど、正面玄関のカバ行けばいい?
C5779  05:28:13.36–05:28:19.28  正面の状況外の状況が分かんなくて正面出て右に1人正面出て右1人だけ
H6240  05:28:13.89–05:28:16.85  正面の状況、外の状況がわかんなくて正面出てる右
H6241  05:28:17.57–05:28:18.69  正面出て右。
H6242  05:28:18.77–05:28:19.73  1人だけ。
C5780  05:28:20.09–05:28:22.24  それさラムチそのタイミングでさ一緒に殺しに
H6243  05:28:20.21–05:28:24.45  それさ、ラムス、そのタイミングでさ、一緒に殺しに外行け外で行ってみるね。
C5781  05:28:23.28–05:28:26.00  外行ってみるねちょっと待って1回ぐらい入れる1回ぐらい入れる待って
H6244  05:28:24.53–05:28:25.97  ちょっと1回ぐらい入れる、1回ぐらい入れる、
H6245  05:28:25.97–05:28:26.61  待って。
C5782  05:28:27.20–05:28:29.04  やばい鍵開けない方がいいよねまだ
H6246  05:28:27.25–05:28:27.81  やばい。
H6247  05:28:27.89–05:28:29.65  鍵開けない方がいいよね、まだ。
C5783  05:28:33.28–05:28:34.90  正面右側でいっか。
H6248  05:28:34.05–05:28:35.57  じゃあ、右側でいっか。
C5784  05:28:36.26–05:28:36.66  いいですか?
H6249  05:28:36.37–05:28:37.25  いいですか?
C5785  05:28:38.50–05:28:40.74  ホワイトで激論ね、正面玄関。
H6250  05:28:38.69–05:28:40.61  ホワイト激動ね、正面玄関。
C5786  05:28:40.74–05:28:41.46  ホワイト乗ったのよ。
C5787  05:28:42.50–05:28:42.98  死んでる!
H6251  05:28:42.61–05:28:44.29  死んでる人もいない、立ってるやついない、
C5788  05:28:43.06–05:28:44.18  正面やってるやついない!
C5789  05:28:44.18–05:28:44.66  正面やってるや
H6252  05:28:44.29–05:28:44.93  立ってるやついない。
C5790  05:28:45.70–05:28:46.42  ついない!
H6253  05:28:46.21–05:28:48.77  正面、正面出て、正面出て、正面出て、歩いて出て、
C5791  05:28:46.50–05:28:48.50  正面出て、正面出て、正面出て、歩いて出て、
C5792  05:28:48.58–05:28:51.30  歩いて出て、戦ってホワイトクリアホワイト飲みながら歩いて出て。
H6254  05:28:48.77–05:28:51.57  歩いてて、戦って、ホワイトクラクリアホワイト飲みながら歩いてて、
C5793  05:28:51.30–05:28:51.86  じゃあ歩いていくよ。
H6255  05:28:51.57–05:28:52.21  歩いてたよ。
C5794  05:28:52.18–05:28:52.82  歩いて出る。
H6256  05:28:52.29–05:28:53.25  歩いて出る。
C5795  05:28:53.22–05:28:53.70  出てほしい。
C5796  05:28:53.78–05:28:54.82  俺サーマル邪魔するね。
C5797  05:28:54.82–05:28:56.18  俺サーマル邪魔するよ。
H6257  05:28:54.93–05:28:56.29  俺、サーマル邪魔するオッケー
C5798  05:28:56.66–05:28:57.70  ホワイト出るよ。
H6258  05:28:57.49–05:29:00.21  出るよ、これ金持ち、金持ち、金持ち。
C5799  05:28:57.94–05:28:59.62  じゃあ多分これ金持ち、金持ち、金持ち。
```

#### T05:29

```text
C5800  05:29:00.66–05:29:01.62  じゃあ正面から出てた。
H6259  05:29:01.01–05:29:01.81  正面から出てきた
C5801  05:29:02.26–05:29:04.58  1台煙吹かすか、1台煙吹かすか。
H6260  05:29:03.01–05:29:04.37  煙つかさ、1台煙使った
C5802  05:29:07.82–05:29:08.38  正面の坂
H6261  05:29:08.05–05:29:08.53  正面の
C5803  05:29:09.66–05:29:11.74  34側の坂にいる34側
H6262  05:29:09.97–05:29:10.37  3 4
H6263  05:29:11.65–05:29:11.73  が
C5804  05:29:12.86–05:29:15.18  の坂下何か出るね何か出てる
H6264  05:29:13.65–05:29:15.41  出るね、出た、動く出た、僕、中出てる。
C5805  05:29:16.22–05:29:20.46  それちょっと追うねそれちょっと追うね俺これもうバイク乗っても大丈夫ですか?
C5806  05:29:20.86–05:29:23.34  現場撤収現場撤収出れる人から
C5807  05:29:23.34–05:29:31.10  OKOKOKOK俺ヘリ追われてないから
H6265  05:29:30.14–05:29:31.98  これ、ヘリ追われてないから、現場戻るわ、
C5808  05:29:31.10–05:29:38.94  現場戻るわ1回OKOK金持ちダウンしてるかも金持ちダウンしてる金持ち僕金持ち僕
H6266  05:29:31.98–05:29:32.38  一回。
H6267  05:29:32.46–05:29:33.34  okok
H6268  05:29:35.90–05:29:36.86  金持ちダウンしてるかも。
H6269  05:29:36.94–05:29:37.58  金持ちダウンしてる。
H6270  05:29:38.06–05:29:40.78  金持ち、金持ちok利確完了したら、完了した。
C5809  05:29:39.48–05:29:43.56  理覚完了した理覚完了した了解了解了解了解1人やってる24側1人やってるよ
H6271  05:29:40.86–05:29:41.10  了解。
H6272  05:29:41.90–05:29:42.46  1人やってる。
H6273  05:29:43.02–05:29:43.98  1人やってるよ。
C5810  05:29:44.12–05:29:48.60  9ピックする89ピックする89ピック完了したからねみんな脱出脱出ここから脱出ねOK
H6274  05:29:48.45–05:29:49.33  オッケー、プリッタ
C5811  05:29:48.84–05:29:52.20  プリッツさんプリッツさんから脱出しとこう
H6275  05:29:50.53–05:29:52.45  クリプリスタンから出し、そこ
C5812  05:29:54.92–05:29:55.56  乗った乗った乗った
H6276  05:29:55.25–05:29:55.33  の
C5813  05:29:57.00–05:29:58.92  これクラウン側って今誰が生きてんだっけ
H6277  05:29:57.09–05:29:59.49  これクラウン側って今誰が生きてんだっけ?
H6278  05:29:59.81–05:30:00.13  来てる?
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 05:30–05:40

[05:30](#t0530) · [05:31](#t0531) · [05:32](#t0532) · [05:33](#t0533) · [05:34](#t0534) · [05:35](#t0535) · [05:36](#t0536) · [05:37](#t0537) · [05:38](#t0538) · [05:39](#t0539)

#### T05:30

```text
C5814  05:30:00.04–05:30:01.96  クラウン側生きてる生きてる僕生きてるOKOK
H6279  05:30:00.21–05:30:01.17  クラウン側生きてる生きてる。
H6280  05:30:01.25–05:30:01.65  僕行ってる。
H6281  05:30:01.73–05:30:02.21  オッケー、オッケー
C5815  05:30:02.84–05:30:08.76  そう23232323232人とも乗って2人とも乗って24に圧かけるから拾って
H6282  05:30:02.85–05:30:03.65  そう、23
H6283  05:30:04.45–05:30:09.25  23行くよ、232人とも乗って2人とも乗って24にアイかけるから拾って。
C5816  05:30:10.54–05:30:15.50  多分ね24も1人死んでるから多分これ警察全然いないんだけど2人
H6284  05:30:10.69–05:30:13.09  多分ね、24も1人死んでるから多分。
C5817  05:30:16.14–05:30:18.54  死んでる1人死んでるかもしれないOK
H6285  05:30:16.66–05:30:17.86  1人いるかもしれない。
H6286  05:30:18.42–05:30:18.66  ok
H6287  05:30:19.54–05:30:20.10  一応見といて
C5818  05:30:19.58–05:30:20.06  一応見といて
C5819  05:30:22.30–05:30:25.34  ホテルに1人多分警官降りてるかもしれないから気をつけて一応
H6288  05:30:22.50–05:30:26.02  ホテルに1人多分警官降りてるかもしれないから気をつけて一応。
C5820  05:30:29.18–05:30:30.54  これ下はいないなもう
H6289  05:30:29.22–05:30:31.14  これ下はいないな、もう。
C5821  05:30:37.34–05:30:38.94  西側に1台連れてきた
H6290  05:30:37.54–05:30:39.46  西側に1台連れてきた。
C5822  05:30:48.58–05:30:49.46  マジないけど。
H6291  05:30:48.88–05:30:50.08  マジいないけど。
C5823  05:30:55.14–05:30:56.98  今どっかカバー欲しいとこありますか?
H6292  05:30:55.20–05:30:57.44  今どっかカバー欲しいとこありますか?
```

#### T05:31

```text
C5824  05:31:00.10–05:31:00.74  地下かな?
H6293  05:31:00.32–05:31:02.08  地下かな、これラムチたち。
C5825  05:31:00.74–05:31:01.30  これラムチたち。
C5826  05:31:01.30–05:31:01.54  地
C5827  05:31:02.66–05:31:03.78  下から外出たとこ。
H6294  05:31:02.72–05:31:04.32  地下から外出たとこ?
H6295  05:31:06.88–05:31:07.28  オッケー
C5828  05:31:08.26–05:31:09.14  ラムチ死んでる?
H6296  05:31:08.40–05:31:09.68  ラムチ死んでる?
C5829  05:31:12.14–05:31:12.94  あっ死んだんだ。
H6297  05:31:12.24–05:31:13.52  あ、死んだんだ。
C5830  05:31:15.42–05:31:18.94  一応パスから東側はマジでいないあっごめん西西西
H6298  05:31:15.66–05:31:17.82  一応パスから東側はマジでいない。
H6299  05:31:17.90–05:31:19.50  あ、ごめん、西西。
C5831  05:31:20.62–05:31:21.50  西いない了解
H6300  05:31:20.78–05:31:22.14  シリない了解。
C5832  05:31:22.62–05:31:25.82  テリー1台戻るね現場了解これロムツじゃないの
H6301  05:31:22.78–05:31:24.54  シリー1台戻るね、現場。
H6302  05:31:24.70–05:31:25.02  了解?
H6303  05:31:25.10–05:31:26.46  これラムチじゃないの?
C5833  05:31:26.86–05:31:28.62  ホロンさんリモセン両方いってるまだ。
H6304  05:31:27.10–05:31:28.54  コロンさんにモセ両方行ってる。
H6305  05:31:28.62–05:31:28.94  まだ。
C5834  05:31:28.94–05:31:29.50  できてるよ
H6306  05:31:29.02–05:31:29.98  できてるよ。
H6307  05:31:30.70–05:31:32.22  オッケー、それピック狙う次
C5835  05:31:30.86–05:31:32.06  それピック狙う次
H6308  05:31:33.10–05:31:35.02  段からこれ落下しといた方がいいこれ。
C5836  05:31:33.26–05:31:36.70  これ落下しといた方がいいこれえっと生きれそうだったら。
H6309  05:31:35.34–05:31:37.34  えっと、生きれそうだったら。
C5837  05:31:38.30–05:31:42.38  降りるねじゃあ俺ホロンさんと同じとこにいてじゃあもう降りるよ今
H6310  05:31:38.46–05:31:38.78  降りるね。
H6311  05:31:38.86–05:31:39.26  じゃあ俺。
H6312  05:31:39.34–05:31:41.18  ホロンさんと同じとこにいて。
H6313  05:31:41.34–05:31:42.94  え、じゃあもう降りるよ、今。
H6314  05:31:43.66–05:31:44.54  了解?
C5838  05:31:46.66–05:31:48.58  コロン君はいはいはい。
H6315  05:31:46.94–05:31:47.74  このくん?
H6316  05:31:48.22–05:31:48.62  はいはいはい。
C5839  05:31:48.58–05:31:49.54  これ警察だよな。
H6317  05:31:48.78–05:31:50.14  これ警察だよな。
C5840  05:31:54.82–05:31:56.66  これ今生きてて落ち場していい人いるしたよ
H6318  05:31:54.86–05:31:56.78  これ今生きてても落ちましていい人いるしたよ
C5841  05:31:57.94–05:32:00.90  いいよ下いるんだけどさ、乗った方がいいこれ
H6319  05:31:59.26–05:32:01.50  下いるんだけどさ、登った方がいいこれ。
```

#### T05:32

```text
C5842  05:32:02.50–05:32:04.34  バイク1台追ってきてるさ、裏道
H6320  05:32:02.70–05:32:04.94  バイク1台追ってきてるさ、裏道。
C5843  05:32:08.42–05:32:10.42  そこ下ろすねヘリよけるよける
H6321  05:32:08.46–05:32:09.90  そこ下ろすね、テリー。
H6322  05:32:10.30–05:32:11.02  避ける。
C5844  05:32:13.94–05:32:15.06  生きてんだな、パトカー。
H6323  05:32:14.20–05:32:15.64  生きてんだなパトカー。
C5845  05:32:23.14–05:32:23.54  やべ。
C5846  05:32:25.94–05:32:27.06  パンク入りや。
C5847  05:32:27.85–05:32:28.42  入ってないよ。
H6324  05:32:27.96–05:32:28.60  入ってないよ。
C5848  05:32:28.50–05:32:28.98  まだいるよ。
H6325  05:32:28.68–05:32:29.24  まだいるよ。
C5849  05:32:29.22–05:32:30.58  これ、打ち込み入れてほしい、丸一で。
H6326  05:32:29.32–05:32:30.36  これ、打ち込み入れてほしい。
H6327  05:32:30.44–05:32:32.28  丸1で okok風呂が1台。
C5850  05:32:30.58–05:32:31.46  オッケーオッケー。
C5851  05:32:31.46–05:32:32.82  風呂が一台、風呂が一台。
H6328  05:32:32.36–05:32:33.40  風呂が1台。
C5852  05:32:42.82–05:32:45.86  やべ、うちなんか、自分が生きてると思わなくて。
H6329  05:32:43.10–05:32:47.66  やべ、うちなんか自分が生きてると思わなくて考えてなかったな。
C5853  05:32:46.46–05:32:47.02  なかったな。
H6330  05:32:50.38–05:32:51.26  丸1そろそろつけよう。
C5854  05:32:50.46–05:32:51.10  いつ
H6331  05:32:51.26–05:32:52.14  丸1そろそろつけよう。
C5855  05:32:52.14–05:32:52.38  でもいいよ。
H6332  05:32:52.22–05:32:52.62  でもいいよ。
C5856  05:32:52.78–05:32:53.82  いつでも。
H6333  05:32:53.50–05:32:54.38  いつでも。
C5857  05:32:54.61–05:32:57.74  ぴったり後ろ来てる。
H6334  05:32:56.94–05:32:58.38  ぴったり後ろ来てる。
C5858  05:32:58.94–05:32:59.90  え、ついよ。
H6335  05:32:59.42–05:32:59.90  ついよ
```

#### T05:33

```text
C5859  05:33:00.94–05:33:04.22  てか、もっと遠いかと思った、今これ、サイレン。
H6336  05:33:01.10–05:33:02.86  てか、もっと遠いかと思った。
H6337  05:33:02.94–05:33:04.94  今これサイレンちっか
C5860  05:33:04.22–05:33:04.78  近っ。
C5861  05:33:06.78–05:33:07.26  近かった。
H6338  05:33:07.18–05:33:09.66  かった手前の角だったんや、今。
C5862  05:33:07.58–05:33:09.18  手前の角だったんや、今。
C5863  05:33:13.10–05:33:17.26  あれって思ったら、これもう逃げちゃおう。
H6339  05:33:13.35–05:33:15.59  あれって思ったら、これもう逃げた
H6340  05:33:16.55–05:33:19.27  5秒ぐらいサイレン鳴らしてなかったかもしれないあ、
C5864  05:33:18.94–05:33:19.66  あ、鳴ってなかった。
H6341  05:33:19.27–05:33:23.43  なってなかった、多分バイク追ってた時、あれこれ警察だよなってなってた。
C5865  05:33:19.66–05:33:23.34  多分バイクを追ってた時、あれこれ警察だよなってなってた。
C5866  05:33:23.34–05:33:24.14  多分鳴ってなかった。
H6342  05:33:23.51–05:33:27.67  多分なってなかったあのちょうどクロスしたとこら辺で、
C5867  05:33:24.38–05:33:26.46  あのちょうどクロスしたとこら辺で。
C5868  05:33:27.26–05:33:28.53  あ、サイレン鳴ってない。
H6343  05:33:27.67–05:33:28.47  あ、サイレンなってない
C5869  05:33:29.58–05:33:32.54  あ、でも全然警察だなって分かったから。
H6344  05:33:29.59–05:33:33.03  あ、でも全然警察だなって分かったから。
C5870  05:33:33.34–05:33:34.22  申し訳ない。
H6345  05:33:33.67–05:33:34.71  申し訳ない。
C5871  05:33:37.10–05:33:38.46  あんまり関係なかったかも。
H6346  05:33:37.27–05:33:38.71  あんまり関係なかったかも。
C5872  05:33:42.30–05:33:44.22  あとは殲滅戦になりそうだ。
H6347  05:33:42.50–05:33:44.90  あとは殲滅戦になりそうだ。
C5873  05:33:47.50–05:33:48.06  お願いします。
H6348  05:33:47.78–05:33:49.06  お願いします。
C5874  05:33:52.00–05:33:52.87  お願いします。
H6349  05:33:52.26–05:33:53.22  お願いします。
C5875  05:33:53.84–05:33:54.48  任せますか?
H6350  05:33:54.02–05:33:54.74  任せますか
C5876  05:33:54.48–05:33:54.80  さっ
C5877  05:33:55.92–05:33:56.08  き。
C5878  05:33:56.08–05:33:56.48  お願いします。
C5879  05:33:56.48–05:33:58.24  アルスちゃんがめっちゃ透明。
H6351  05:33:56.66–05:33:58.50  アルスちゃんがめっちゃ透明。
C5880  05:33:59.44–05:34:00.24  お願いします。
H6352  05:33:59.70–05:34:02.02  お願いしますえあ、違う透明なんじゃない、
```

#### T05:34

```text
C5881  05:34:00.24–05:34:02.64  え、あ、違う、透明なんじゃない、ちっちゃいんだ。
H6353  05:34:02.02–05:34:02.82  ちっちゃいんだ。
H6354  05:34:02.90–05:34:04.02  ちっちゃいちっちゃいんだよ
C5882  05:34:03.12–05:34:03.76  ちっちゃいんだよ。
C5883  05:34:05.20–05:34:05.84  ちっちゃ。
H6355  05:34:05.46–05:34:05.78  ちっちゃ
C5884  05:34:07.84–05:34:08.64  サイネシ。
H6356  05:34:08.26–05:34:09.14  いネシー。
C5885  05:34:10.72–05:34:12.00  めっちゃ無言なんだけど。
H6357  05:34:11.06–05:34:12.66  めっちゃ無言なんだけど。
C5886  05:34:13.44–05:34:14.48  めっちゃミュートだった。
H6358  05:34:13.78–05:34:15.22  めっちゃミュートだった私。
C5887  05:34:14.88–05:34:16.00  めっちゃミュートだった。
H6359  05:34:15.30–05:34:18.02  めっちゃミュートだったうるあ先輩
C5888  05:34:16.00–05:34:18.00  あら、先輩。
C5889  05:34:18.48–05:34:19.60  サイネちゃん。
H6360  05:34:19.06–05:34:19.86  ねちゃん。
C5890  05:34:20.08–05:34:21.36  もう私、まだね。
H6361  05:34:20.34–05:34:22.18  もう私まだ根に持ってました
C5891  05:34:26.30–05:34:27.10  何だってごめん。
H6362  05:34:26.74–05:34:28.02  ってごめんえ
C5892  05:34:27.58–05:34:27.82  え?
C5893  05:34:28.78–05:34:30.54  待って、なんかめっちゃ急に声遠いんだけど。
H6363  05:34:28.82–05:34:30.74  待ってなんかめっちゃ急に声遠いんだけど。
C5894  05:34:30.62–05:34:33.10  待って、私、浦先輩のこと置いてきちゃったっぽい。
H6364  05:34:30.82–05:34:33.30  待って、私、うるわ先輩のこと置いてきちゃったっぽい、
C5895  05:34:33.10–05:34:33.42  ちょっと待って。
H6365  05:34:33.30–05:34:33.38  ちょっと
C5896  05:34:34.38–05:34:36.06  あのエレベーターの中にいます。
H6366  05:34:34.42–05:34:37.54  あのエレベーターの中にいます、エレベーターの中に。
C5897  05:34:36.06–05:34:37.18  エレベーターの中に。
C5898  05:34:37.50–05:34:38.30  オッケーです、オッケーです。
H6367  05:34:37.62–05:34:38.66  オッケーです。
C5899  05:34:38.46–05:34:40.46  ちょっと一旦、あ、行けた、行けた、行けた、
H6368  05:34:38.74–05:34:40.66  ちょっと一旦、あ、行けた、いけた、いけた、
C5900  05:34:40.46–05:34:40.70  行けた。
H6369  05:34:40.82–05:34:40.98  よし
C5901  05:34:42.35–05:34:48.59  ウルワ先輩、ちょっと口笛輸送車で私1本取られたこといまだに悔しいですからね。
H6370  05:34:42.58–05:34:48.98  うるは先輩、ちょっとクチプで輸送車で私1本取られたこと未だに悔しいですからね。
C5902  05:34:49.39–05:34:51.07  なんだっけ、口笛輸送車って?
H6371  05:34:49.54–05:34:51.30  なんだっけ、口プ輸送車って?
C5903  05:34:51.23–05:34:54.67  え、かなえさんが「うっちゃうかもよ、うっちゃうかもよ」って言ってた。
H6372  05:34:51.38–05:34:54.26  え、金井さんが打っちゃうかもよ、打っちゃうかもよ。
H6373  05:34:54.34–05:34:54.42  あ
H6374  05:34:54.58–05:34:56.26  あれかそう
C5904  05:34:54.67–05:34:55.63  ああ、あれか!
C5905  05:34:55.87–05:34:56.19  そう。
C5906  05:34:58.04–05:35:04.84  あれなんかそのチェイスの車としてめっちゃ弱い車で多分遊んでたんとき準備できたら
H6375  05:34:58.18–05:35:04.02  あれなんかそのチェイスの車としてめっちゃ弱い車で多分遊んでたあん時。
```

#### T05:35

```text
H6376  05:35:04.98–05:35:08.74  そういうことねそうだからアタックされたら打つしかねえみたいな。
C5907  05:35:05.32–05:35:09.80  そうだからアタックされたら打つしかねえみたいなじゃあ送りますね
H6377  05:35:08.90–05:35:10.74  じゃあ送りますね。
C5908  05:35:10.68–05:35:13.64  そうえっとあれあできたできたできた
H6378  05:35:10.90–05:35:11.06  そう
H6379  05:35:12.26–05:35:12.50  あれ
C5909  05:35:14.12–05:35:18.76  はい短く5分でいくのでいってらっしゃいありがとうございますえっ5分なの?
H6380  05:35:14.26–05:35:16.82  はい、短く5分で行くので行ってらっしゃい
H6381  05:35:17.78–05:35:19.22  え5分なの?
C5910  05:35:19.24–05:35:24.84  いやもともと15分ですよえっプレイヤーキルしたら30だけどえっ30?
H6382  05:35:19.38–05:35:21.30  いや、元々15分ですよ。
H6383  05:35:21.38–05:35:24.10  え、プレイヤーキルしたら30だけど。
H6384  05:35:24.18–05:35:25.06  え、30?
C5911  05:35:25.16–05:35:29.00  そうプレイヤーキルしたら30いやてか大型30じゃなかったっけ?
H6385  05:35:25.38–05:35:29.54  そう、プレイヤーキルしたら30、いやてか大型30じゃなかったっけ?
H6386  05:35:30.02–05:35:31.46  5分で5分でない
C5912  05:35:31.20–05:35:32.08  まあ
H6387  05:35:34.10–05:35:34.66  5分にしてます。
C5913  05:35:34.72–05:35:41.52  まあまあまあまあまあまあまあまあまあ10分でああでもこれあげるからこれあげるからほら
H6388  05:35:34.74–05:35:36.34  まあまあまあまあまあまあまあまあまあ
H6389  05:35:37.38–05:35:38.42  まあ10分で。
H6390  05:35:38.50–05:35:41.38  ああでもこれあげるから、これあげるから。
H6391  05:35:41.46–05:35:43.14  ほらマフィンあげるから。
C5914  05:35:42.08–05:35:43.92  マフィンあげるからどうなったんだろう
H6392  05:35:43.22–05:35:44.02  どうなったんだろう?
C5915  05:35:45.28–05:35:52.16  結構しんどそうでしたよ今回うちらいやパシフィック難しそうだった正面に
H6393  05:35:45.48–05:35:47.00  結構しんどそうでしたよ、今回うちら
H6394  05:35:48.20–05:35:48.76  パシフィック
H6395  05:35:49.72–05:35:50.92  難しそうだった
C5916  05:35:53.44–05:35:56.56  そうだよねいけなかったねそちらあんま
H6396  05:35:53.72–05:35:54.12  そうだよね
H6397  05:35:54.92–05:35:56.76  行けなかったね、そちらあんま
C5917  05:35:59.60–05:35:59.76  なあ
```

#### T05:36

```text
C5918  05:36:02.08–05:36:03.52  ギャング楽しんでません?
H6398  05:36:02.36–05:36:03.96  ギャング楽しんでません?
C5919  05:36:05.44–05:36:08.40  いや緊張してたよめっちゃまた待ってるわけじゃないからそり
H6399  05:36:05.56–05:36:07.08  いや、緊張してたよ、めっちゃ。
H6400  05:36:07.16–05:36:07.24  また
H6401  05:36:08.52–05:36:12.28  そらそうだよなうん責任1回1回重たいですもんね、
C5920  05:36:08.56–05:36:13.84  ゃそうだよなうん責任が一回一回重たいですもんねギャングってそうだし
H6402  05:36:12.28–05:36:12.92  ギャングって。
H6403  05:36:13.65–05:36:17.33  そうだし、もう追われてなかったんだけど、
C5921  05:36:14.72–05:36:16.96  もう追われてなかったんだけど
C5922  05:36:18.16–05:36:20.00  何かこのまま帰って
H6404  05:36:18.29–05:36:19.73  なんかこのまま帰って
C5923  05:36:21.60–05:36:25.20  もう気まずいなって思って何か誰かまだ残ってるかなって
H6405  05:36:21.65–05:36:26.93  もう気まずいなって思って、なんか誰かまだ残ってるかなっても戻ってきたら、
C5924  05:36:25.76–05:36:30.64  戻ってきたらゴーさんマジで強かったあゴーさん引いちゃったか
H6406  05:36:26.93–05:36:28.77  あの、ゴーさんマジで強かった。
H6407  05:36:29.33–05:36:30.85  ゴーさん引いちゃったか
C5925  05:36:31.92–05:36:35.44  マジギャングもお疲れさまゴーさんを引こうとしたんだけど
H6408  05:36:32.13–05:36:35.81  マジギャングもお疲れ様ゴーさんを引こうとしたんだけど、
C5926  05:36:35.66–05:36:38.14  殺されたことによりゴーさんを引いてしまったことになるよね。
H6409  05:36:35.81–05:36:38.77  殺されたことによりゴーさんを引いてしまったことになるよね。
C5927  05:36:38.62–05:36:39.74  あー、なるほど。
H6410  05:36:38.93–05:36:40.77  ああ、なるほどダブルミーニング
C5928  05:36:39.74–05:36:40.70  ダブルミーニング。
C5929  05:36:42.06–05:36:42.46  確かに。
H6411  05:36:42.41–05:36:42.81  確かに
C5930  05:36:42.46–05:36:43.50  うま。
H6412  05:36:45.13–05:36:45.77  うまうん
C5931  05:36:45.26–05:36:48.78  うまかったんで、プレイヤーキルはなしとさせていただきます。
H6413  05:36:46.57–05:36:48.57  うまかったんでプレイはなしとさせていただきます
C5932  05:36:49.10–05:36:50.06  お、ありがとうございます。
C5933  05:36:51.26–05:36:51.90  ありがてー。
H6414  05:36:51.45–05:36:52.01  ありがてえ
C5934  05:36:53.26–05:36:54.22  いや、俺は何も見てない。
H6415  05:36:53.53–05:36:57.29  俺は何も見てないめっちゃ夜何も聞いてないし何も見てないよね何も聞いてないし
C5935  05:36:55.10–05:36:56.46  何も聞いてないし、何も見てないよね。
C5936  05:36:56.46–05:36:58.54  何も聞いてないし、何も見て
```

#### T05:37

```text
C5937  05:37:00.13–05:37:00.30  ない。
C5938  05:37:00.54–05:37:04.86  なんか、まだ、助けるスキンシップとかしてる人たちみたいな気持ちで。
H6416  05:37:02.65–05:37:03.61  警察官みたいな気もする
H6417  05:37:05.37–05:37:13.13  人たち。
C5939  05:37:06.62–05:37:07.18  そうだよね。
C5940  05:37:07.70–05:37:08.74  みんな分かってんだよ。
C5941  05:37:08.74–05:37:09.22  あれ?
C5942  05:37:09.38–05:37:12.50  じゃあ一旦収束でみんな帰りましょう。
C5943  05:37:15.86–05:37:19.30  いや、うちは一人になりたくなくて、ここに来たまである。
H6418  05:37:16.02–05:37:19.86  いや、うちは一人になりたくなくて、ここに来る。
C5944  05:37:20.98–05:37:22.26  その方死んだのかよ。
H6419  05:37:21.38–05:37:22.34  また死んだのかよ。
C5945  05:37:23.46–05:37:24.18  それで言うと。
H6420  05:37:23.70–05:37:24.26  それで言うと。
C5946  05:37:24.19–05:37:24.26  う
C5947  05:37:26.26–05:37:27.94  わ、一人殺せると思ったのに。
C5948  05:37:28.66–05:37:29.86  俺はどうかな、影さん。
C5949  05:37:30.18–05:37:30.50  頑張れ。
C5950  05:37:31.38–05:37:35.62  頑張ったんだけどさ、うちはこれが限界なのかもしれない。
H6421  05:37:31.62–05:37:33.94  頑張ったんだけどさ、じゃあこれが
H6422  05:37:34.58–05:37:36.02  限界なのかもしれねえら。
C5951  05:37:36.10–05:37:37.22  限界決めんな!
H6423  05:37:36.34–05:37:36.66  限界
H6424  05:37:36.82–05:37:45.22  決めんな。
C5952  05:37:39.54–05:37:40.50  いや頑張ったぞよ!
C5953  05:37:46.42–05:37:47.70  Vスポ捕まってるやん。
H6425  05:37:46.61–05:37:48.21  vスポ捕まってるやん。
C5954  05:37:48.90–05:37:49.46  そうなんです。
H6426  05:37:49.33–05:37:50.21  そうなんです。
C5955  05:37:50.98–05:37:51.62  これは誰だ?
H6427  05:37:51.17–05:37:51.81  これは誰だ?
C5956  05:37:51.62–05:37:52.02  そうなんです。
H6428  05:37:51.89–05:37:53.57  そうなんですねるさんか?
C5957  05:37:53.62–05:37:54.34  やばい、なんかもう。
H6429  05:37:53.65–05:37:54.93  やばいなんかもうねるさんです。
C5958  05:37:54.82–05:37:56.58  はい、ネルさん、お店がパンパンだ。
H6430  05:37:55.01–05:37:56.77  はい、ネルセンお兄さんやパンパンだ
C5959  05:37:57.70–05:37:59.22  え、てかさ、ラムチさ。
H6431  05:37:57.73–05:37:59.25  えてかさ、ラムチさ
C5960  05:37:59.22–05:37:59.94  うん。
```

#### T05:38

```text
C5961  05:38:00.90–05:38:05.30  うちがさ、ラムチ後ろから追われてるよって言った時の追われてたのってラムチじゃない。
H6432  05:38:01.01–05:38:05.65  うちがさ、ラムチン後ろから追われてるよって言った時の追われてたのってラムチじゃない?
C5962  05:38:06.74–05:38:07.54  あ、多分違う。
H6433  05:38:06.77–05:38:08.61  あ、多分違う、ラム西の端。
C5963  05:38:07.54–05:38:08.50  ラム西の端。
C5964  05:38:08.50–05:38:10.34  え、そうだよね、ラムチなんかさ、死んだ。
H6434  05:38:08.69–05:38:12.13  え、そうだよね、ラムチなんかさ、死んだっぽい感じだったんだけどさ、
C5965  05:38:10.40–05:38:15.20  っぽい感じだったんだけどさ、うちも本当にどう見てもラムチにしか見えないバイク走って
H6435  05:38:12.13–05:38:15.89  うちもう本当にどう見てもラムチにしか見えないバイク走っててさ。
C5966  05:38:15.20–05:38:15.76  てさ。
C5967  05:38:15.92–05:38:18.56  あ、多分ね、サウさんかもラムがバイク貸したから。
H6436  05:38:16.63–05:38:17.59  多分ね、サウさんかも。
H6437  05:38:17.67–05:38:20.63  ラムがバイク化したからああだからか
C5968  05:38:18.56–05:38:20.56  ああ、だからか。
C5969  05:38:21.52–05:38:23.92  なんか、あれ、ラムチ追われてるって思って。
H6438  05:38:21.75–05:38:24.39  なんか、あれ、ラムチ追われてるって思って。
C5970  05:38:23.92–05:38:25.28  翔太郎だよね。
H6439  05:38:24.71–05:38:26.47  翔太郎だよねえあ、そうそうそうそう
C5971  05:38:25.44–05:38:26.48  え、あ、そうそうそうそう。
H6440  05:38:27.35–05:38:28.07  えサウさん
C5972  05:38:27.36–05:38:27.92  え、サウさん。
C5973  05:38:29.04–05:38:30.80  生きれたらいい、生きれてたらいいな。
H6441  05:38:29.19–05:38:31.03  生きれたらいい、生きれてたらいいな。
C5974  05:38:30.89–05:38:32.00  いや、ゴーさん。
H6442  05:38:31.11–05:38:32.95  いや、どうしてあの十字路で。
C5975  05:38:32.80–05:38:34.64  ゴーさんに追われてたけど。
H6443  05:38:33.03–05:38:34.55  53に追われてたけど
C5976  05:38:35.84–05:38:37.04  もうみんな生きてんじゃないのと。
H6444  05:38:36.15–05:38:37.59  みんな来てんじゃないのと。
C5977  05:38:37.60–05:38:38.08  え、わかんない。
H6445  05:38:37.83–05:38:38.23  わかんない。
H6446  05:38:38.47–05:38:38.87  めっちゃかわいい。
C5978  05:38:38.72–05:38:40.96  誰が生きてて、誰が死んでんのかわからん。
H6447  05:38:38.95–05:38:41.51  誰が生きてて、誰が死んでんのかわからん。
C5979  05:38:41.52–05:38:42.16  可愛かった。
H6448  05:38:41.67–05:38:42.55  可愛かった。
C5980  05:38:42.54–05:38:43.42  めっちゃ可愛い。
H6449  05:38:42.71–05:38:46.23  めっちゃ可愛いさ、アジトにさ、逃げる時さなんかなかなかさ。
C5981  05:38:43.82–05:38:46.22  アジトにさ、逃げるときさ、なんかなかなかさ、
C5982  05:38:46.54–05:38:47.58  二人ぐらい入んなくて。
H6450  05:38:46.74–05:38:49.30  2人ぐらい入んなくて、なんで入んないの?
C5983  05:38:48.14–05:38:49.18  の、なんで入んないの?
C5984  05:38:49.18–05:38:51.50  みたいな言ったら、鍵がないって言って。
H6451  05:38:49.38–05:38:55.06  みたいな言ったら、鍵がないって言って、花分動かして鍵がなくて2人ぐらい入んなかった、
C5985  05:38:52.70–05:38:55.34  鍵がなくて、二人ぐらい入んなかったアジトに。
H6452  05:38:55.06–05:38:55.54  実は。
C5986  05:38:55.34–05:38:55.82  動きすぎ。
C5987  05:38:56.38–05:38:58.30  え、なんかね、勝手に動くんだよね。
H6453  05:38:56.42–05:38:58.58  え、なんかね、勝手に動くんだよね。
C5988  05:38:58.46–05:38:59.10  動きすぎ。
H6454  05:38:58.66–05:39:02.18  動きすぎだやっぱ行きたいという念が強いのかもしれない
C5989  05:38:59.50–05:39:02.14  やっぱ行きたいという念が強いのかもしれない。
```

#### T05:39

```text
C5990  05:39:03.26–05:39:04.14  呼んでないよ。
H6455  05:39:03.46–05:39:04.26  呼んでないよ。
H6456  05:39:04.34–05:39:07.54  諦め鬼になってしまったか最年呼んでないの?
C5991  05:39:04.70–05:39:05.82  鬼になってしまったか。
C5992  05:39:06.30–05:39:08.30  うん、最悪、呼んでないの、急に。
H6457  05:39:07.62–05:39:08.90  ちょっと待って、救急呼んでいいの?
C5993  05:39:08.30–05:39:09.10  呼んでいいの、これ。
H6458  05:39:08.98–05:39:09.62  これ呼ぶ?
C5994  05:39:09.26–05:39:09.58  呼ぶ。
C5995  05:39:09.58–05:39:10.54  呼んでいいよ、呼んでいいよ。
H6459  05:39:09.78–05:39:10.82  呼んでいいよ、呼んでいいよ。
H6460  05:39:10.90–05:39:11.06  うん
C5996  05:39:11.26–05:39:12.30  あ、全然呼んでなかった。
H6461  05:39:11.70–05:39:12.74  全然呼んでなかった。
C5997  05:39:13.34–05:39:14.22  なんかいるもんだと思って。
H6462  05:39:13.46–05:39:14.82  なんかいるもんだと思いすぎ?
C5998  05:39:14.22–05:39:14.62  動きすぎ。
C5999  05:39:15.20–05:39:18.16  すっごいね、違うの、死にたくないの、じゃあ。
H6463  05:39:15.75–05:39:17.67  すっごいね、違うの、死にたくない
H6464  05:39:18.39–05:39:19.67  このピンクやめて
C6000  05:39:19.12–05:39:20.88  やめて、あ、ひどい。
C6001  05:39:21.84–05:39:22.56  あ、僕ですか。
C6002  05:39:22.96–05:39:23.20  はい。
C6003  05:39:23.68–05:39:24.88  あ、初カネルです。
H6465  05:39:24.63–05:39:24.95  るです
C6004  05:39:24.88–05:39:25.28  すみません。
C6005  05:39:26.96–05:39:29.04  性格悪い警察だ、お前。
H6466  05:39:28.87–05:39:29.43  お前様です
C6006  05:39:30.08–05:39:32.08  それ、それ言うために、何やったの。
H6467  05:39:30.71–05:39:32.15  それ言うために何やったの?
H6468  05:39:33.03–05:39:33.99  あなたをお願いします
C6007  05:39:33.36–05:39:34.96  お願いします。
C6008  05:39:35.76–05:39:36.72  しょっぴきって。
C6009  05:39:37.52–05:39:37.92  うん。
C6010  05:39:38.00–05:39:39.60  逮捕することをしょっぴくって。
C6011  05:39:39.60–05:39:40.40  お願いします。
C6012  05:39:40.40–05:39:42.00  お願いします。
H6469  05:39:43.51–05:39:46.15  てか街中の逃げ先。
C6013  05:39:43.52–05:39:46.08  てか、街中の逃げ先。
C6014  05:39:47.26–05:39:49.74  うちも鍵なかったから、うちも入れなかったんだな、
H6470  05:39:47.53–05:39:49.93  うちも鍵なかったから、うちも入れなかったんだな、
C6015  05:39:49.74–05:39:50.62  あそこまで行ってたら。
H6471  05:39:49.93–05:39:51.29  あそこまで行ってたら。
C6016  05:39:51.90–05:39:52.62  ありがとう。
H6472  05:39:52.09–05:39:52.81  ありがとう。
C6017  05:39:54.06–05:39:56.30  やばい、なんかうちゾンビみたいにされるじゃん。
H6473  05:39:54.09–05:39:55.69  やばい、なんか、うちゾンビ見てた
C6018  05:39:56.30–05:39:59.58  さっき動きすぎて、あの筋肉、筋肉震えてたよ。
H6474  05:39:56.41–05:39:58.17  さっき動きすぎて、あの、筋肉
H6475  05:39:58.81–05:39:59.77  筋肉震えてたよ。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 05:40–05:50

[05:40](#t0540) · [05:41](#t0541) · [05:42](#t0542) · [05:43](#t0543) · [05:44](#t0544) · [05:45](#t0545) · [05:46](#t0546) · [05:47](#t0547) · [05:48](#t0548) · [05:49](#t0549)

#### T05:40

```text
C6019  05:40:01.34–05:40:01.50  ね。
C6020  05:40:01.58–05:40:02.30  バケン来た。
H6476  05:40:02.41–05:40:02.89  いってらっしゃい。
C6021  05:40:02.62–05:40:03.66  うん、切った。
H6477  05:40:04.65–05:40:05.93  あ、じゃあ送ってもいいか?
C6022  05:40:05.98–05:40:06.78  あれ、切られた。
H6478  05:40:06.09–05:40:06.89  あれ、切られた?
C6023  05:40:06.78–05:40:07.58  うち本当に切った。
H6479  05:40:06.97–05:40:07.69  うち本当に切った?
C6024  05:40:08.30–05:40:09.18  ログ、ログ見るわ。
C6025  05:40:09.34–05:40:10.22  いや、俺来てないのよね。
H6480  05:40:09.37–05:40:10.33  いや、俺来てないのよね。
C6026  05:40:10.30–05:40:11.42  うちって切られたのかな。
H6481  05:40:10.49–05:40:11.61  うちって切られたのかな?
C6027  05:40:11.42–05:40:11.82  あ、来た。
C6028  05:40:12.14–05:40:12.54  あ、来た。
C6029  05:40:12.54–05:40:13.10  あ、来た。
C6030  05:40:13.10–05:40:15.02  あ、サイネちゃんが切ってくれたか。
H6482  05:40:13.37–05:40:14.97  あ、さねちゃんが来てくれたか。
C6031  05:40:15.10–05:40:16.30  送ってください。
H6483  05:40:15.50–05:40:16.22  送ってください
C6032  05:40:16.86–05:40:18.30  じゃねちゃん、うちのこと切った。
H6484  05:40:17.18–05:40:18.38  ねちゃんうちのこと切った?
H6485  05:40:18.46–05:40:20.70  ラスト緊張するよ切られました
C6033  05:40:19.90–05:40:20.38  切られました。
C6034  05:40:22.14–05:40:23.10  はい、いってらっしゃい。
H6486  05:40:22.30–05:40:23.58  はい、行ってらっしゃい。
C6035  05:40:30.22–05:40:31.02  ああ。
C6036  05:40:34.46–05:40:35.42  お疲れ様でした。
H6487  05:40:34.62–05:40:35.66  お疲れ様です。
C6037  05:40:35.50–05:40:37.74  どこにいんだ、これ一周してもうたわ。
H6488  05:40:35.74–05:40:38.38  どこにいんだこれ一周してもうたわー
C6038  05:40:39.98–05:40:41.18  ありがとうございました。
H6489  05:40:40.30–05:40:41.50  ありがとうございました。
C6039  05:40:43.18–05:40:43.66  お疲れ様でした。
H6490  05:40:43.39–05:40:44.35  お疲れ様でした。
C6040  05:40:44.22–05:40:44.94  ありがとうございました。
H6491  05:40:44.51–05:40:44.99  ありがとうございました
C6041  05:40:45.50–05:40:46.46  ありがとうございました。
C6042  05:40:48.22–05:40:49.26  何の役にも。
C6043  05:40:49.66–05:40:50.54  てか、マジで。
H6492  05:40:49.79–05:40:50.67  てか、マジで
C6044  05:40:51.16–05:40:54.36  事前確認だけに重きを置きすぎてさ。
H6493  05:40:51.31–05:40:54.27  事前確認だけに重きを置きすぎてさ
H6494  05:40:54.99–05:40:59.47  うんパシから出た後、街中の逃げ先ヤジとってどこだっけってなって
C6045  05:40:55.00–05:40:55.40  うん。
C6046  05:40:55.40–05:40:59.32  パシから出た後、街中の逃げ先やじとってどこだっけってなって、
```

#### T05:41

```text
C6047  05:41:00.12–05:41:01.08  心の中で。
H6495  05:41:00.35–05:41:01.55  心の中で。
C6048  05:41:01.49–05:41:01.88  うん。
H6496  05:41:01.71–05:41:02.11  うん
C6049  05:41:04.76–05:41:06.44  めっちゃ冷や汗たらりだった。
H6497  05:41:04.99–05:41:06.43  めっちゃ冷や汗たらりだった
C6050  05:41:08.12–05:41:08.68  ラムさ。
H6498  05:41:08.35–05:41:09.07  ラムさあ
C6051  05:41:10.52–05:41:13.32  なんか五分逃げなきゃと思って走ってたんだけど、
H6499  05:41:10.67–05:41:13.31  なんか5分逃げなきゃと思って走ってたんだけど。
C6052  05:41:13.48–05:41:14.44  別に逃げていいのか。
H6500  05:41:13.74–05:41:16.70  別に握っていいのかそう、あれ逃げてよかった。
C6053  05:41:14.76–05:41:16.20  あ、そう、あれ逃げてよかった。
C6054  05:41:18.52–05:41:21.24  まあ、三台引きつけたし、一生と思って死んだ。
H6501  05:41:18.62–05:41:21.74  まあ、3台引きつけたし、いいっしょと思って死んだ。
C6055  05:41:21.72–05:41:22.68  もう、そのまま。
H6502  05:41:21.82–05:41:23.18  もうそのまま。
C6056  05:41:23.00–05:41:24.04  あ、そうそう、あると帰るね。
C6057  05:41:28.04–05:41:32.92  うちも最初帰ろうかなと思ったけど、やべえ帰り場所わかんねえやと思って帰んなかった。
H6503  05:41:28.30–05:41:33.42  うちも最初帰ろうかなと思ったけど、やべえ帰り場所わかんねえやと思って帰んなかった。
C6058  05:41:35.08–05:41:35.80  アホすぎる。
H6504  05:41:35.34–05:41:36.22  アホすぎる。
C6059  05:41:36.20–05:41:38.04  え、捕まっちゃった金持ち。
H6505  05:41:36.30–05:41:38.46  え、捕まっちゃった金持ち。
C6060  05:41:38.68–05:41:39.96  いや金持ちは帰れたよ。
H6506  05:41:38.78–05:41:40.30  いや、金持ちは帰れたよ。
C6061  05:41:40.52–05:41:41.64  あ、逃げ切れてるはず。
C6062  05:41:41.64–05:41:42.04  うん。
H6507  05:41:41.74–05:41:41.90  うん
C6063  05:41:42.44–05:41:44.36  え、嬉しい気分よ。
H6508  05:41:42.83–05:41:44.59  え、嬉しい気分よ。
C6064  05:41:44.44–05:41:44.84  よかった。
H6509  05:41:44.67–05:41:45.23  よかった
C6065  05:41:45.80–05:41:47.24  マジでよかった。
H6510  05:41:46.11–05:41:47.55  マジで良かった。
C6066  05:41:48.84–05:41:51.08  右先の鍵もらった子ちゃんと。
H6511  05:41:49.07–05:41:51.63  右先の鍵もらっとこちゃんと。
C6067  05:41:53.56–05:41:55.00  多分あのメイズの。
H6512  05:41:53.71–05:41:55.15  多分あのメイズの
C6068  05:41:56.20–05:41:58.28  いろいろやってる時にねもらった。
H6513  05:41:56.35–05:41:58.35  色々やってる時にね、もらった
H6514  05:41:58.99–05:42:00.75  え、あのさなんか
C6069  05:41:59.26–05:42:02.54  あのさなんかアステルさんに輸送された
```

#### T05:42

```text
H6515  05:42:01.39–05:42:05.31  アステルさんに輸送されたからさ、アステルさんから話聞いたんだけどさ、
C6070  05:42:02.70–05:42:07.74  からさアステルさんから話聞いたんだけどさ刑務作業の人反応してあげてピロピロ
H6516  05:42:05.31–05:42:10.19  ゲーム作業の人反応してあげてピロピロゲーム作業してます。
C6071  05:42:09.74–05:42:10.14  してます
C6072  05:42:11.26–05:42:17.58  前にさあのピオンかなんかしゃべっていいのかなんかめっちゃ長引いたらしいのそれが
H6517  05:42:14.30–05:42:14.94  多分喋って
H6518  05:42:15.74–05:42:17.90  なんかめっちゃ長引いたらしいの、それが
C6073  05:42:19.02–05:42:22.14  今4人あれ刑務作業の人のやつだよね
H6519  05:42:19.26–05:42:22.22  今4人あれ、刑務作業の人のやつだよね。
H6520  05:42:22.30–05:42:23.10  できないままだから
C6074  05:42:24.22–05:42:29.58  今4人成功した入り口に大量に押し寄せてドパル作戦みたいなの
H6521  05:42:24.38–05:42:24.46  今
H6522  05:42:25.18–05:42:29.82  成功した入り口に大量に押し寄せて、ドパル作戦みたいなの
C6075  05:42:30.86–05:42:31.74  をやったらしい
H6523  05:42:30.94–05:42:32.30  をやったらしい。
C6076  05:42:33.38–05:42:35.06  ごめん、多分聞こえてなかったよね。
H6524  05:42:33.42–05:42:35.26  ごめん、多分聞こえてなかったよね。
C6077  05:42:35.14–05:42:36.58  いや、そう、もう無線とね。
H6525  05:42:35.50–05:42:37.50  そう、もう無線とね、全然無線で
C6078  05:42:36.82–05:42:37.70  無線無線聞いてた。
C6079  05:42:38.42–05:42:40.02  ごめん、だろうなと思って。
H6526  05:42:39.18–05:42:42.14  だろうなと思ってでも喋り喋るのやめられなかった。
C6080  05:42:40.26–05:42:42.18  でも喋り、喋るのやめられなかった。
C6081  05:42:42.50–05:42:43.14  全然いい。
H6527  05:42:42.87–05:42:43.27  全然いい。
C6082  05:42:43.14–05:42:44.90  いや、どっちかしかやっぱ聞こえないからさ。
H6528  05:42:43.35–05:42:45.43  いや、どっちかしかやっぱ聞こえないからさ、
C6083  05:42:44.90–05:42:47.54  どっちも聞こうと思ったんだけど、無理やった。
H6529  05:42:45.43–05:42:48.07  どっちも聞こうと思ったんだけど、無理やった。
C6084  05:42:48.34–05:42:49.54  うち、こういうとこだよな。
H6530  05:42:48.55–05:42:50.15  私、こういうとこだよな、喋れないよ。
C6085  05:42:49.54–05:42:50.10  喋るのやめ。
C6086  05:42:50.10–05:42:52.90  入り口でドパル作戦なのは聞いたよ。
H6531  05:42:50.23–05:42:53.51  入り口でドパル作戦なのは聞いたよ。
C6087  05:42:54.10–05:42:55.38  そこしか聞けんかった。
H6532  05:42:54.31–05:42:55.75  そこしか聞けんかった。
C6088  05:42:55.78–05:42:58.50  前、それで成功したらしいから、同じ作戦を。
H6533  05:42:55.91–05:42:59.11  前それで成功したらしいから、同じ作戦をあ、
C6089  05:42:58.50–05:42:59.70  ああ、パシフィック。
H6534  05:42:59.11–05:43:00.15  パシフィック?
```

#### T05:43

```text
C6090  05:43:02.74–05:43:04.02  ええもういないんだけど
H6535  05:43:02.87–05:43:04.15  あ、ええ、もういないんだけど。
H6536  05:43:05.43–05:43:06.47  今むしろ多分そうじゃない。
C6091  05:43:05.78–05:43:06.42  多分そうじゃない。
C6092  05:43:06.42–05:43:10.26  いやでもあれ入り口でドパル作戦めっちゃきつそうだったけどな
H6537  05:43:06.55–05:43:10.71  いやでも、あれ、入り口でドパル作戦、めっちゃきつそうだったけどな。
C6093  05:43:11.54–05:43:13.30  まあきつそうだったな。
H6538  05:43:12.07–05:43:13.51  まあ、きつそうだったな。
C6094  05:43:13.30–05:43:15.14  もうガラスでめっちゃ有利だしね
H6539  05:43:13.59–05:43:15.59  もうガラスでめっちゃ有利だしね
C6095  05:43:16.42–05:43:16.74  ねっ
C6096  05:43:18.02–05:43:20.58  あれもうさガレージ側来てなかったから
H6540  05:43:18.15–05:43:20.47  あれもうさあ、ガレージが来てなかったから
C6097  05:43:21.62–05:43:27.86  正面あっそうだからラムチの反対側からカバーしてたから左側に
H6541  05:43:21.91–05:43:26.47  正面打ち、あ、そうだからラムチの反対側からカバーしてたから、
H6542  05:43:26.95–05:43:27.91  左側に
C6098  05:43:30.02–05:43:35.30  抜けた人も打ってたから右も左も多分打たれてかわいそう
H6543  05:43:30.15–05:43:34.47  抜けた人も打ってたから、もう右も左も多分撃たれて。
H6544  05:43:34.95–05:43:35.43  かわいそう
C6099  05:43:45.06–05:43:46.82  ガレージ来ないんだな。
H6545  05:43:45.35–05:43:47.19  ガレージ来ないんだなぁ。
C6100  05:43:47.22–05:43:54.74  ガレージね、一人だけガレージ前のえっとわあそこどこだったんだろうな。
H6546  05:43:47.35–05:43:51.51  ガレージね、1人だけ、ガレージ前の、えっと、
H6547  05:43:52.47–05:43:57.99  わあそこどこだったんだろうなぁトラックーラかなぁ一人だけ映ってたけど、
C6101  05:43:54.74–05:43:55.70  トラック裏かな。
C6102  05:43:56.18–05:43:59.54  一人だけ映ってたけど、マジで本当にああ。
H6548  05:43:57.99–05:43:59.67  マジで本当にああ
```

#### T05:44

```text
C6103  05:44:10.80–05:44:17.92  確かに先に強ポジ取れるギャングの強みだったなあそこの正面右も左も見てたお
H6549  05:44:11.04–05:44:14.80  確かに先に今日ポジ取れるギャングの強みだったな、
H6550  05:44:14.80–05:44:15.76  あそこの正面
H6551  05:44:16.40–05:44:18.00  右も左も見てた青
C6104  05:44:18.80–05:44:20.40  かえりなさいただいま
H6552  05:44:18.80–05:44:19.76  お帰りなさい。
H6553  05:44:19.84–05:44:20.24  ただいま
C6105  05:44:22.24–05:44:25.52  乗れない何でかけたのに何食わんかお前
H6554  05:44:22.48–05:44:22.80  乗れない
H6555  05:44:23.92–05:44:24.16  なんで
H6556  05:44:24.96–05:44:25.52  何食わんか
C6106  05:44:30.88–05:44:36.80  閉めてこれこれどうやって閉めるんこれえっと運転席行ってえっとこうしてこうね
H6557  05:44:31.04–05:44:31.68  閉めて、これ
H6558  05:44:32.96–05:44:33.92  絶対閉めるんこれ。
H6559  05:44:34.08–05:44:37.44  えっと、運転席行って、えっと、こうしてそうね。
C6107  05:44:39.12–05:44:42.28  そこも閉めて来たらパカッと来たらパカね。
H6560  05:44:39.36–05:44:41.28  そこも閉めて、来たらパカッ。
H6561  05:44:41.88–05:44:43.16  来たらまたね。
```

#### T05:45

```text
C6108  05:45:14.92–05:45:16.04  おかえりなさいませ。
H6562  05:45:15.17–05:45:16.61  お帰りなさいませ。
C6109  05:45:17.48–05:45:18.44  ありがとうじいや
H6563  05:45:17.73–05:45:18.77  ありがとじいや
C6110  05:45:22.36–05:45:27.00  もう一人ね、来るんで、奥に詰めていただけますとはいあれこれラムチは?
H6564  05:45:22.45–05:45:25.09  もう1人ね、来るんで奥に詰めていただけますか?
H6565  05:45:25.73–05:45:25.97  はい。
H6566  05:45:26.05–05:45:26.29  あれ?
H6567  05:45:26.37–05:45:27.33  これラムチは?
H6568  05:45:27.41–05:45:29.81  あ、来る来ると今もうすぐ来ますよ。
C6111  05:45:27.56–05:45:31.80  来る来るだ今もうすぐ来ますよラムチが一番喜ぶかこれ
H6569  05:45:30.21–05:45:32.37  ラムチ、1番喜ぶかこれ。
C6112  05:45:33.00–05:45:35.48  確かにキャッキャ笑ってくれるこれキャッキャ笑ってくれる多
H6570  05:45:33.17–05:45:34.93  確かにキャッキャ笑ってくれるよこれ。
C6113  05:45:39.88–05:45:41.00  分待ってあっ
H6571  05:45:40.21–05:45:40.61  待って。
H6572  05:45:40.93–05:45:41.57  あ、
C6114  05:45:42.28–05:45:43.40  ナイスあっ
H6573  05:45:42.45–05:45:42.85  ナイス。
H6574  05:45:43.76–05:45:44.08  あ
C6115  05:45:47.82–05:45:55.74  てかパシって意外と歩いて出れんだなやっぱ屋上なんだね屋上を取れないかぎりは相手は
H6575  05:45:48.08–05:45:52.64  てか、パシって意外と歩いて出れんだな、やっぱ屋上なんだね。
H6576  05:45:52.96–05:45:56.00  ま、屋上取れない限りは、相手は
C6116  05:45:56.62–05:45:59.18  入り口を張れないから張る場所がないから屋上に行ったり
H6577  05:45:56.80–05:45:58.64  入り口を貼れないから、貼る場所がないから、
H6578  05:45:58.64–05:45:59.28  屋上にある。
H6579  05:45:59.44–05:46:05.20  ね、屋上合戦なんだなって、出てきた時に痛感しただってうち歩いて対岸
C6117  05:45:59.50–05:46:07.42  屋上合戦なんだなって出てきた時に痛感しただってうち歩いて対岸まで渡って車乗って
```

#### T05:46

```text
H6580  05:46:05.84–05:46:08.24  まで渡って車乗ってってしてたもんね。
C6118  05:46:07.58–05:46:09.66  ってしてたもんありがとうございましたまたお願いします
H6581  05:46:08.32–05:46:09.12  ありがとうございました。
H6582  05:46:09.20–05:46:10.32  またお願いします。
C6119  05:46:10.38–05:46:11.98  ありがとうございましたありがとうございます
H6583  05:46:10.48–05:46:11.44  ありがとうございました。
H6584  05:46:11.60–05:46:12.64  ありがとうございます。
H6585  05:46:14.52–05:46:16.20  いや、自分は理確
C6120  05:46:18.32–05:46:19.44  マジ良かったねっていうか。
H6586  05:46:18.44–05:46:20.04  マジ良かったねっていうか。
C6121  05:46:19.92–05:46:22.40  いやめちゃくちゃ刺さってたよ作戦。
H6587  05:46:20.20–05:46:22.84  いや、めちゃくちゃ刺さってたよ、作戦。
C6122  05:46:22.80–05:46:24.00  いやマジでナイス。
H6588  05:46:22.92–05:46:24.36  いや、マジでのs。
C6123  05:46:24.32–05:46:28.72  入り口でだってなんかもうわわわわって中間みたいになってたもん相手。
H6589  05:46:24.44–05:46:28.68  入り口でだって、なんかもう、わわわわって中間みたいになってたもん、
H6590  05:46:28.68–05:46:29.40  相手。
C6124  05:46:30.24–05:46:32.08  うちはもうずっとビクビクしてた。
H6591  05:46:30.36–05:46:32.60  うちはもうずっとビクビクしてた。
C6125  05:46:38.80–05:46:40.56  無線良かったなっていうか。
H6592  05:46:39.00–05:46:41.08  無線良かったなっていうか。
C6126  05:46:46.72–05:46:49.52  でも屋上同士はなんか屋上同士で。
H6593  05:46:46.81–05:46:49.77  でも、屋上同士はなんか屋上同士で
C6127  05:46:50.12–05:46:52.44  スーパーシャウトでコミュニケーションとってたから、
H6594  05:46:50.41–05:46:52.97  スーパーシャウトでコミュニケーション取ってたから、
C6128  05:46:52.76–05:46:57.00  その分混戦しなかったのかもありがとうございますありがとうございますあ
H6595  05:46:52.97–05:46:54.81  その分混戦しなかったのかも。
H6596  05:46:54.89–05:46:55.37  ありがとうございます。
H6597  05:46:55.45–05:46:56.09  あ、そうかもね。
H6598  05:46:56.25–05:46:57.05  良かったです。
H6599  05:46:57.13–05:46:58.97  またよろしくお願いします。
C6129  05:46:57.80–05:47:02.12  りがとうございますありがとうございますありがとうございますありがとうございます
H6600  05:46:59.13–05:47:00.17  ありがとうございます。
```

#### T05:47

```text
H6601  05:47:00.25–05:47:01.45  ありがとうございました。
H6602  05:47:01.93–05:47:02.33  ありがとう
H6603  05:47:02.33–05:47:02.73  ございました
C6130  05:47:03.72–05:47:08.76  中もねゲーム内VCでしゃべってたりした時もあったから
H6604  05:47:03.85–05:47:05.05  中もね、
H6605  05:47:05.85–05:47:08.97  ゲームのmvcで喋ってたりした時もあったから。
H6606  05:47:09.05–05:47:10.33  うん近いとね。
C6131  05:47:10.44–05:47:16.20  そう使い同士が使ってないよできるだけ無駄な報告は省いた。
H6607  05:47:10.57–05:47:12.17  そう、近い同士が。
H6608  05:47:13.01–05:47:13.97  使ってないよ。
H6609  05:47:14.37–05:47:16.45  できるだけ無駄な報告は省いた。
C6132  05:47:16.36–05:47:18.20  マジでね腹割り腹割り聞いたわ
H6610  05:47:16.53–05:47:18.93  マジでね、払わ、払わ聞いたわ。
C6133  05:47:19.24–05:47:23.40  ちいやおかえりなさいませちいやいる!
H6611  05:47:19.57–05:47:20.37  じいや!
H6612  05:47:20.69–05:47:21.65  お帰りなさいませ
H6613  05:47:22.61–05:47:23.65  じいやいる!
C6134  05:47:25.72–05:47:26.28  ありがとう。
H6614  05:47:25.89–05:47:26.85  ありがとう!
C6135  05:47:27.64–05:47:30.04  え、運転席もう埋まってるけど。
H6615  05:47:27.65–05:47:30.29  え、これ運転席もう埋まってるけど
C6136  05:47:31.96–05:47:32.28  あ、います。
H6616  05:47:32.05–05:47:32.53  あ、います
C6137  05:47:35.64–05:47:36.28  あるぞ。
C6138  05:47:36.36–05:47:37.08  ありがとうございます。
C6139  05:47:37.88–05:47:38.52  お願いします。
C6140  05:47:38.92–05:47:39.80  お願いします。
C6141  05:47:39.80–05:47:40.52  お願いします。
H6617  05:47:40.05–05:47:41.09  お願いします。
C6142  05:47:41.88–05:47:43.56  いや、気分いいわ。
H6618  05:47:42.42–05:47:43.70  いやあ気分いいわ。
C6143  05:47:43.72–05:47:44.52  よかったし。
C6144  05:47:45.16–05:47:45.80  ナイス。
H6619  05:47:45.46–05:47:45.94  ナイス
H6620  05:47:49.14–05:47:50.90  えどこに逃げたの?
C6145  05:47:49.16–05:47:50.44  え、どこに逃げたの。
C6146  05:47:51.56–05:47:54.20  廊下の正面出て、普通に警察に追われる前に、
H6621  05:47:51.70–05:47:55.70  僕、あの、正面出て、普通に警察に終わる前にもうアジトに入った。
C6147  05:47:54.20–05:47:55.16  もうアジトに入った。
H6622  05:47:56.02–05:47:57.30  あ、へえ、入っていいんだ
C6148  05:47:56.20–05:48:03.24  へえ入っていいんだよあっもし入っていいのかもしいいんだうわ忘れてたそれマジ忘れてた
H6623  05:47:58.02–05:47:59.30  し入っていいのか。
H6624  05:47:59.38–05:48:03.62  そう、マシいいんだうわ、忘れてたそれマジ忘れてた。
```

#### T05:48

```text
C6149  05:48:05.08–05:48:09.96  私はラムチそう直前で言われて気付いた即入りしていくことにあ
H6625  05:48:07.38–05:48:09.62  直前で言われて気づいた、即入りしていくことに。
H6626  05:48:10.36–05:48:15.16  あー、5分逃げなきゃと思って、めっちゃ西に3台に追われて死んだんだけど。
C6150  05:48:10.60–05:48:15.00  あ5分逃げなきゃと思ってめっちゃ西に3台に追われて死んだんだけど
C6151  05:48:15.32–05:48:20.04  それでいうと別にラムチたちはすぐに逃げれるし金持ちの私たちに5分帰るそうだから
H6627  05:48:15.48–05:48:17.64  それで言うと、別にラムチたちはすぐに逃げれるし、
H6628  05:48:17.72–05:48:22.20  金持ちたちの5分そうだから、え、なのになんか5分逃げなきゃと思
C6152  05:48:20.20–05:48:23.16  なのになんか5分逃げなきゃって思って多分
H6629  05:48:22.36–05:48:25.56  って、え、多分5分金持ちが入れないから、
C6153  05:48:23.40–05:48:28.60  5分金持ちが入れないから5分自分だけ逃げないようにしようみたいな多分意識だと思う
H6630  05:48:25.56–05:48:27.88  5分自分だけ逃げないようにしようみたいな、
H6631  05:48:27.88–05:48:28.92  多分意識だと思う。
C6154  05:48:29.54–05:48:31.78  だから必要なかったんだそうそうそう
H6632  05:48:31.16–05:48:32.20  そうそうそう。
C6155  05:48:32.98–05:48:36.18  そっか入っていいんだ何で入っていいんだろうパシだけ?
H6633  05:48:33.16–05:48:34.60  そっか、入っていいんだ。
H6634  05:48:34.68–05:48:35.64  なんで入ってんだろう。
H6635  05:48:35.72–05:48:36.44  パシだけ?
C6156  05:48:36.82–05:48:38.82  何でなんだろう確かに何でなんだろう
H6636  05:48:36.92–05:48:37.72  なんでなんだろう。
H6637  05:48:37.80–05:48:38.92  確かになんでなんだろう。
C6157  05:48:39.54–05:48:46.42  ああそう何か50分って言われて即入りしたけどうん消滅しちゃうからねうん
H6638  05:48:39.95–05:48:40.43  よくわかんない
H6639  05:48:41.71–05:48:43.55  って言われて即切りしたけど。
H6640  05:48:44.11–05:48:45.71  消滅しちゃうからね。
C6158  05:48:58.34–05:49:04.04  めっちゃいいなお迎え気分いい刑務所追われてなかったから多分5分外出てても
H6641  05:48:58.51–05:48:59.71  めっちゃいいな。
```

#### T05:49

```text
H6642  05:49:00.03–05:49:01.63  お迎え気分いい刑務所
H6643  05:49:02.27–05:49:04.27  だから、多分5分外出てても
C6159  05:49:05.48–05:49:09.00  即打ってもどっちも成功してるこれは追われなかったんだ
H6644  05:49:05.71–05:49:07.15  即出てもどっちも成功してる。
H6645  05:49:07.23–05:49:07.63  これは。
H6646  05:49:07.95–05:49:09.39  終われなかったんだ。
C6160  05:49:09.56–05:49:14.12  僕は出る直前に耳体に弾を10発を1個ずつ渡して
H6647  05:49:10.11–05:49:11.39  出る直前にミミターに。
H6648  05:49:12.14–05:49:16.14  弾を10発を1個ずつ渡して、モーションだけ見せて、
C6161  05:49:14.60–05:49:19.56  モーションだけ見せて耳体に24側にバイクで行ってもらってたのうん
H6649  05:49:16.30–05:49:18.70  ミニターに2、4側にバイクで行ってもらってた
H6650  05:49:19.34–05:49:19.66  うん
C6162  05:49:20.60–05:49:25.08  そのあとに正面をブレーブとかしてるからそっちに連れたっぽいってもんちゃんは言ってたあ
H6651  05:49:20.62–05:49:26.06  その後に正面をブレイドとかしてるから、そっちに連れたっぽいってもちゃんは言ってたあね
C6163  05:49:25.80–05:49:29.24  ねっ10発を1発ずつ渡した?
H6652  05:49:27.18–05:49:29.66  10発を1発ずつ渡した?
H6653  05:49:30.06–05:49:32.38  お金をいっぱい渡すよ金持ちって。
H6654  05:49:32.70–05:49:35.42  10発をいっぱい渡すモーションめっちゃ渡すモーションを出したんだ
C6164  05:49:33.14–05:49:35.14  渡すモーション出して。
C6165  05:49:35.62–05:49:36.50  はいはいはい。
C6166  05:49:37.38–05:49:39.30  ああ、勘違いしたんだ。
H6655  05:49:37.66–05:49:41.42  あ勘違いしたんだえモーションまで見えんのサーマルって。
C6167  05:49:39.46–05:49:40.66  え、モーションまで見えんの?
C6168  05:49:40.66–05:49:41.30  サーマルって。
C6169  05:49:41.30–05:49:43.30  サーマルはモーションで判断することあるから。
H6656  05:49:41.58–05:49:43.18  サーマルはモーションで判断することある。
C6170  05:49:45.14–05:49:49.14  あ、モーションの話してたとき、ラムチたまたま1回も近くにいなかった。
H6657  05:49:45.44–05:49:51.36  あ、モーションの話してた時、ラムチたまたま1回も近くにいなかったんだすいませんでした!
C6171  05:49:49.94–05:49:50.58  すいませんでした!
C6172  05:49:51.54–05:49:52.10  すいませんでした!
H6658  05:49:51.68–05:49:52.64  すいませんでした!
C6173  05:49:52.50–05:49:52.98  何の?
H6659  05:49:52.72–05:49:53.20  何の
C6174  05:49:53.94–05:49:54.18  何の?
H6660  05:49:54.00–05:49:54.32  何の
C6175  05:49:54.74–05:49:55.78  すみませんでした!
H6661  05:49:55.04–05:49:55.84  すみませんでした
C6176  05:49:57.78–05:50:00.90  Gはあれ、彼は8級から落下死しました。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 05:50–06:00

[05:50](#t0550) · [05:51](#t0551) · [05:52](#t0552) · [05:53](#t0553) · [05:54](#t0554) · [05:55](#t0555) · [05:56](#t0556) · [05:57](#t0557) · [05:58](#t0558) · [05:59](#t0559)

#### T05:50

```text
C6177  05:50:03.14–05:50:04.10  すみませんでした!
C6178  05:50:06.26–05:50:10.58  落下しだったんだねあのほんとに100回ぐらい確認したんですけど、
H6662  05:50:08.24–05:50:10.80  本当に100回ぐらい確認したんですけど、
C6179  05:50:10.74–05:50:11.38  しましたほんとに
H6663  05:50:10.80–05:50:11.44  しました本当に。
C6180  05:50:13.22–05:50:16.18  でも、最低限の仕事はしてから落下しました。
H6664  05:50:13.56–05:50:13.88  でも
H6665  05:50:14.52–05:50:16.76  最低限の仕事はしてから落下しました。
C6181  05:50:16.50–05:50:17.06  ナイス。
H6666  05:50:16.84–05:50:17.48  ナイス!
C6182  05:50:17.46–05:50:18.82  なので許してほしいです。
H6667  05:50:17.56–05:50:19.32  なので許してほしいです。
C6183  05:50:19.30–05:50:19.86  ナイス。
H6668  05:50:19.48–05:50:20.12  ナイス!
C6184  05:50:19.94–05:50:20.82  マジでナイス。
H6669  05:50:20.20–05:50:21.32  マジでナイス!
C6185  05:50:21.62–05:50:22.42  マジでナイス。
H6670  05:50:21.72–05:50:22.92  マジでナイス。
C6186  05:50:23.06–05:50:27.70  みんな聞いてくれはいはいエアドロが来た
H6671  05:50:23.24–05:50:25.32  みんなナイス聞いてくれ。
H6672  05:50:25.40–05:50:25.96  はいはい
H6673  05:50:26.92–05:50:27.96  エアドロが来た
C6187  05:50:28.66–05:50:31.46  おっダイヤダイヤいこういくか
H6674  05:50:28.76–05:50:31.88  お、ダイヤダイヤ行こう行くか。
H6675  05:50:31.96–05:50:32.20  うん
C6188  05:50:32.74–05:50:35.46  このダイヤが必要だこの場所は欲しい
H6676  05:50:33.16–05:50:36.92  ダイヤが必要だこの場所終わってからにするか反省ちょっと
C6189  05:50:37.30–05:50:38.18  ダイヤが
H6677  05:50:37.40–05:50:39.32  ダイヤがこれは絶対に取りましょう。
C6190  05:50:39.30–05:50:39.78  これでいっていい?
H6678  05:50:39.40–05:50:40.04  これで行っていい?
C6191  05:50:40.78–05:50:41.90  これでいったら怒られるな
H6679  05:50:41.02–05:50:41.98  これで行ったら怒られるな
C6192  05:50:43.26–05:50:44.94  あれ出してほしいトラック。
H6680  05:50:43.66–05:50:45.10  あれ出してほしいトラック
C6193  05:50:47.50–05:50:49.02  待って、車とかみんな。
H6681  05:50:47.82–05:50:49.26  待って車とかみんな
C6194  05:50:50.54–05:50:51.10  待って。
C6195  05:50:57.50–05:50:59.82  確かにトラックトラックもそうか
H6682  05:50:59.02–05:51:00.38  トラックもそうか。
```

#### T05:51

```text
H6683  05:51:03.90–05:51:07.58  えー、春雨裏目さんからお話を聞いていきたいと思います。
C6196  05:51:04.30–05:51:07.34  春雨浦目さんからお話を聞いていきたいと思います。
H6684  05:51:07.74–05:51:11.02  えー、今回のシックについていかがでしたでしょうか?
C6197  05:51:07.82–05:51:10.94  今回のシフィックについていかがでしたでしょうか?
C6198  05:51:11.32–05:51:12.44  あの、そうですね。
H6685  05:51:11.83–05:51:15.67  え、そうですね、今回は、あの、正面の方たちがすごく頑張ってくれたので、
C6199  05:51:12.44–05:51:15.32  今回はあの正面の方たちがすごく頑張ってくれたので、
C6200  05:51:15.32–05:51:17.40  私は特にやることがあまりありませんでした。
H6686  05:51:15.67–05:51:17.67  私は特にやることがあまりありませんでした。
H6687  05:51:17.91–05:51:18.63  めっちゃ遠い。
C6201  05:51:18.68–05:51:22.12  右側を警戒しながら、銃を持ってうろうろしているだけで、
H6688  05:51:18.87–05:51:22.31  右側を警戒しながら銃を持ってうろうろしているだけで、
C6202  05:51:22.12–05:51:23.16  なんか終わっていました。
H6689  05:51:22.31–05:51:23.67  なんか終わっていました。
C6203  05:51:24.04–05:51:24.44  わかりました。
H6690  05:51:24.15–05:51:25.59  わかりました、ありがとうございました。
C6204  05:51:24.52–05:51:25.32  ありがとうございました。
C6205  05:51:25.48–05:51:26.44  ありがとうございます。
H6691  05:51:25.67–05:51:26.79  ありがとうございます。
C6206  05:51:28.04–05:51:29.00  私がミュートだったわ。
H6692  05:51:28.31–05:51:30.55  私が見事だったわラムチはい
C6207  05:51:29.40–05:51:29.96  ラムチ。
C6208  05:51:30.44–05:51:30.68  はい。
C6209  05:51:31.00–05:51:32.92  またお前、デカラムチだったらしいな。
H6693  05:51:31.19–05:51:33.43  またお前でからムチだったらしいな。
C6210  05:51:33.32–05:51:34.36  六人倒した。
H6694  05:51:33.59–05:51:34.87  6人倒した。
C6211  05:51:34.68–05:51:35.56  ナイス。
H6695  05:51:34.95–05:51:39.11  ナイスお前ラムチめっちゃ強くて、マジでやることなかった。
C6212  05:51:36.12–05:51:38.68  ラムチめっちゃ強くて、マジでやることなかった。
C6213  05:51:39.64–05:51:40.76  え、マジでなかった。
H6696  05:51:40.23–05:51:40.87  マジでなかった。
C6214  05:51:44.02–05:51:46.34  僕23キルしかしてないです。
H6697  05:51:44.29–05:51:46.45  僕、あの、僕23キルしかしてない。
C6215  05:51:46.90–05:51:48.90  これSMGを持ってくべきなのか?
H6698  05:51:47.09–05:51:49.17  これ、smgを持ってくべきなのか?
H6699  05:51:49.81–05:51:52.45  実際めっちゃ殺せそうなやついたね
C6216  05:51:50.02–05:51:51.78  めっちゃ殺せそうなやついたんだ
C6217  05:51:52.98–05:51:53.14  けど。
C6218  05:51:53.14–05:51:53.46  ナ
H6700  05:51:53.81–05:51:54.45  正面守り
C6219  05:51:55.06–05:51:55.86  イスだね。
H6701  05:51:55.25–05:51:58.69  ナイスだねてか無線が良かった、今回マジで。
C6220  05:51:56.58–05:51:58.10  無線がよかった、今回、マジで。
H6702  05:51:59.09–05:52:00.37  いや、確かにめっちゃ良かった
C6221  05:51:59.30–05:52:00.42  確かにめっちゃよかった。
```

#### T05:52

```text
C6222  05:52:01.54–05:52:03.62  みんなSMGとアサルトどっち持ってく?
H6703  05:52:01.73–05:52:03.81  みんなsmgとアサルトどっち持ってく?
C6223  05:52:03.62–05:52:04.74  無線できてたよね、みんな。
C6224  05:52:05.22–05:52:05.70  どっちも。
H6704  05:52:05.41–05:52:06.85  どっちもどっち?
C6225  05:52:06.02–05:52:06.82  どっちも。
C6226  05:52:06.82–05:52:08.02  どうせ失わないし。
C6227  05:52:08.10–05:52:08.66  確かに。
H6705  05:52:08.29–05:52:08.93  確かに。
C6228  05:52:08.82–05:52:09.30  確かに。
H6706  05:52:09.01–05:52:11.33  確かに、どっちも持ってくか。
C6229  05:52:09.38–05:52:10.90  どっちも持ってくか。
C6230  05:52:11.86–05:52:12.10  うん。
H6707  05:52:12.27–05:52:14.27  うん、あの、フル装備で行った方がいい。
C6231  05:52:12.58–05:52:14.10  あの、フル装備でいった方がいい。
C6232  05:52:14.10–05:52:14.90  確かに。
H6708  05:52:14.35–05:52:15.55  確かに、確かに、いけるもんな。
C6233  05:52:15.46–05:52:16.34  どうせ取られねえから。
H6709  05:52:15.63–05:52:17.07  どうせ取られねえから。
C6234  05:52:17.56–05:52:21.72  いやこれまたまあもうサバ終わりまで硬直状態にいっちゃうから早く行かなきゃ
H6710  05:52:17.71–05:52:21.95  いや、これまた、まあ、もうサバ終わりまで硬直状態じゃないか行かなきゃ
C6235  05:52:22.92–05:52:24.04  エアドル行かなきゃねえ
H6711  05:52:22.99–05:52:23.95  エアドロ行かなきゃ。
C6236  05:52:25.71–05:52:26.60  取りに行こう取りに行こう
C6237  05:52:31.00–05:52:32.28  薬どうも
H6712  05:52:31.23–05:52:32.75  薬どうも。
C6238  05:52:35.40–05:52:40.44  ロアさん現場青色数台やばいブラックアウトで今何も見えてない何?
H6713  05:52:36.11–05:52:37.71  現場青色数台。
H6714  05:52:37.79–05:52:40.43  やばい、ブラックアウトで今何も見えてない。
H6715  05:52:40.51–05:52:40.83  何?
C6239  05:52:44.44–05:52:47.88  どっかに集まっていくラムチ何か言った?
H6716  05:52:44.76–05:52:46.20  どっかに集まっている
H6717  05:52:46.92–05:52:48.28  ラムチなんか言った?
H6718  05:52:48.60–05:52:50.04  あ、大丈夫だった。
C6240  05:52:48.70–05:52:49.34  大丈夫だった
C6241  05:52:51.02–05:52:52.54  これホントに
H6719  05:52:51.16–05:52:52.36  これ、いや、本当に
C6242  05:52:53.74–05:52:59.66  あっ2人いたいな車回収したらいけます車回収しないとみんなが出そうとしてる。
H6720  05:52:53.80–05:52:54.36  あ2人
H6721  05:52:55.16–05:52:56.28  回収したら行きます。
H6722  05:52:56.60–05:53:00.20  車回収しないと、あ、みんなが出そうとしてる。
```

#### T05:53

```text
C6243  05:53:07.82–05:53:09.82  インパウンドされてるどころか
H6723  05:53:08.12–05:53:09.88  インバウンドされてるどころか
C6244  05:53:11.82–05:53:16.30  パンクしてから直してからじゃないといけねえあ危ないすいません
H6724  05:53:12.12–05:53:14.44  パンクしてっから直してからじゃないといけねえ
H6725  05:53:15.24–05:53:16.76  危ないすいません。
C6245  05:53:27.92–05:53:29.20  青ヘリ3台出てる
H6726  05:53:28.12–05:53:29.72  青ヘリ3台出てる。
H6727  05:53:36.76–05:53:37.96  これ南側から
C6246  05:53:36.80–05:53:40.48  南側から素直に入ってて大丈夫かどんどんガリガリ気
H6728  05:53:38.60–05:53:39.64  素直に入ってって大丈夫かな?
H6729  05:53:39.72–05:53:40.44  どんどんガリガリ
H6730  05:53:41.08–05:53:41.88  ラークいるんで気をつ
C6247  05:53:41.83–05:53:44.96  をつけてください了解ちょっと回ってこうかな
H6731  05:53:42.28–05:53:45.80  つけてください了解、ちょっと回ってこかな。
C6248  05:53:48.24–05:53:54.16  3033の真下の道路にラーク車が12台メカニック激込み
H6732  05:53:48.36–05:53:53.08  1033の真下の道路にラーク者が1、2台でも参加してくれ。
H6733  05:53:53.16–05:53:54.36  メカニック激込み
C6249  05:53:56.64–05:53:58.00  北から行く方が安全?
H6734  05:53:56.84–05:53:58.36  北から行く方が安全?
C6250  05:53:58.40–05:54:03.92  えっと下にね、今ごちゃごちゃしてるからもう結構ちょっと西回って北から行こうかな
H6735  05:53:58.44–05:54:01.64  えっと、下にね、今ごちゃごちゃしてるからもう結構。
```

#### T05:54

```text
H6736  05:54:02.28–05:54:04.60  ちょっと西回って北から行こうかな。
C6251  05:54:04.72–05:54:08.56  でもそれで行くわやばいラムチーみんなでグループするのが安全かも
H6737  05:54:04.76–05:54:05.80  でもそれで行くわ。
H6738  05:54:05.96–05:54:09.16  やばい、これでみんなでグループするのが安全かも。
C6252  05:54:10.32–05:54:13.44  北から押収されてないから乗せてってくんない
H6739  05:54:10.52–05:54:10.68  だから
H6740  05:54:11.66–05:54:13.50  押収されてないから乗せてってくんない
C6253  05:54:15.04–05:54:17.04  西側からグループって言ったら
H6741  05:54:15.26–05:54:18.30  西側からグループって言った側の車ありますよ
C6254  05:54:19.28–05:54:19.44  ある?
H6742  05:54:19.42–05:54:19.66  ある?
C6255  05:54:19.68–05:54:20.40  えっ何かあります?
H6743  05:54:19.74–05:54:20.62  え、なんかあります?
C6256  05:54:20.40–05:54:22.00  西から北回ろうと思う
C6257  05:54:23.04–05:54:28.32  南から北回るちょっと待って、すごいみんなの重なりすぎて今ミミちゃんが
H6744  05:54:24.38–05:54:28.46  ちょっと待って、すごいみんなの重なりすぎて今ミミちゃんが
C6258  05:54:30.30–05:54:32.22  ウルハさんはいはいはい
H6745  05:54:30.86–05:54:31.82  さんはいはいはい
C6259  05:54:33.74–05:54:35.50  私は今メカニック周りにいます。
H6746  05:54:33.82–05:54:35.98  私は今メカニック周りにいます。
C6260  05:54:37.74–05:54:42.78  何がないって言ってましたあっ車がね、押収されてないから誰か乗せてって言ってた。
H6747  05:54:37.90–05:54:39.50  何がないって言ってました?
H6748  05:54:39.58–05:54:42.86  あ、車がね、押収されてないから誰か乗せてって言ってた。
C6261  05:54:43.26–05:54:44.38  今迎えに行きます
H6749  05:54:43.59–05:54:44.47  今迎えに行きます
C6262  05:54:45.66–05:54:47.58  ウルハさんの車らしきものがありましたよ。
H6750  05:54:46.63–05:54:48.07  らしきものがありましたよ。
C6263  05:54:48.14–05:54:51.02  あのね、それパンクしてんだよねああなるほどそ
H6751  05:54:48.15–05:54:49.83  あのね、それパンクしてんだよね。
H6752  05:54:50.31–05:54:51.11  ああ、なるほど
C6264  05:54:52.46–05:54:56.86  っち側も一応ラーク1台いるわ大丈夫そうありがとうみーちゃん待つわありがとうね
H6753  05:54:53.19–05:54:55.91  一応ラーク1台いるわ大丈夫そう、ありがとう、
H6754  05:54:55.91–05:54:56.55  めっちゃ待つわ。
H6755  05:54:56.63–05:54:57.11  ありがとね。
H6756  05:54:57.19–05:54:57.51  はい
C6265  05:54:57.98–05:54:59.50  地上どっかでグループする?
H6757  05:54:58.15–05:54:59.99  地上どっかでグループする?
```

#### T05:55

```text
H6758  05:55:02.39–05:55:03.91  あ、目的地決めよう。
C6266  05:55:02.40–05:55:05.04  目的地決めようむずいルートがこれ
H6759  05:55:03.99–05:55:05.27  むずいルートがこれ
H6760  05:55:06.23–05:55:09.11  なんかサングラスみたいになってるとこはいるから。
C6267  05:55:06.24–05:55:08.80  何かサングラスみたいになってるとこはいるから
C6268  05:55:10.96–05:55:14.40  グループ場所確定したやつも教えてください33の左下?
H6761  05:55:11.03–05:55:11.83  グループ場所確定。
H6762  05:55:12.17–05:55:14.81  設定したやつも33の左下?
C6269  05:55:14.72–05:55:19.68  サングラスはね今はフリーだけど近くに青が1枚ありがとう
H6763  05:55:14.89–05:55:19.93  あ、サングラスはね、今はフリーだけど、近くに青が1台だけいる。
C6270  05:55:21.84–05:55:28.00  5000に向かって走るわじゃあ待ってリロードしてねえやリロードしていいかな一旦ここに
H6764  05:55:22.17–05:55:24.17  1000に向かって走るわ、じゃあ。
H6765  05:55:24.33–05:55:25.45  待って、リロードしてねえやん。
H6766  05:55:25.53–05:55:26.81  リロードしていいかな。
H6767  05:55:26.97–05:55:27.29  一旦。
H6768  05:55:27.45–05:55:28.33  サングラスに
C6271  05:55:29.04–05:55:32.56  南方向から来るとオレンジのグループとぶつかるからそれだけ気をつけて
H6769  05:55:29.29–05:55:31.93  南方向から来ると、オレンジのグループとぶつかるから、
H6770  05:55:31.93–05:55:33.13  それだけ気をつけて。
C6272  05:55:33.30–05:55:34.90  1090からはいける?
H6771  05:55:33.61–05:55:35.05  1090からはいける?
H6772  05:55:35.13–05:55:37.45  19090から来た方がいいかもなら。
C6273  05:55:35.54–05:55:39.30  1090から来た方がいいかもなんだろうじゃあ1090から行くね
H6773  05:55:37.53–05:55:39.77  オッケーじゃあ190から行くね。
C6274  05:55:40.10–05:55:43.06  じゃあ1090の方北から行きます
H6774  05:55:40.73–05:55:43.21  190の方北から行きます。
C6275  05:55:48.82–05:55:49.94  サングラスに1台ね
H6775  05:55:49.00–05:55:50.68  サングラスに1台目。
C6276  05:55:51.62–05:55:56.50  オレンジと青が1台ずつサングラスにいるそれより西はいないはいよ
H6776  05:55:51.80–05:55:54.44  オレンジと青が1台ずつサングラスのにいる。
H6777  05:55:54.52–05:55:55.56  それより西はいない
H6778  05:55:56.52–05:55:56.68  よ
H6779  05:55:58.60–05:56:01.16  えこれオレンジハンド凶暴してる感じ?
C6277  05:55:58.66–05:56:00.98  えっこれオレンジ青が凶暴してる感じ?
```

#### T05:56

```text
H6780  05:56:01.24–05:56:02.84  裏これ似合ってるね。
C6278  05:56:01.46–05:56:05.06  いや見合ってるねここにありますあっそういうことねありがとうありがとう
H6781  05:56:02.92–05:56:03.48  ここにあります。
H6782  05:56:03.56–05:56:05.56  あ、そういうことね、あ、ありがとう、ありがとう。
H6783  05:56:05.72–05:56:07.00  これじゃメカニックも
C6279  05:56:06.16–05:56:07.03  じゃあメカニック持って
H6784  05:56:07.64–05:56:08.44  見えないんですけど。
C6280  05:56:08.40–05:56:12.00  いやパンクしてるこれメカニック持ってくわじゃあ
H6785  05:56:08.52–05:56:09.80  いや、パンクしてる。
H6786  05:56:10.28–05:56:12.12  これメカニック持ってくわじゃあ。
C6281  05:56:13.36–05:56:17.76  あっ乗ってくじゃあ乗ってくOKです
H6787  05:56:13.64–05:56:15.40  あ、乗ってたメカニック出たから。
H6788  05:56:15.48–05:56:16.28  じゃあ乗ってく
H6789  05:56:17.40–05:56:20.12  オッケーですこれ19バスにグループぐらいがいいかもな、
C6282  05:56:17.92–05:56:21.52  これ19バスにグループぐらいがいいかもなとりあえずあっそうここにねあんのは
H6790  05:56:20.12–05:56:20.44  とりあえず。
H6791  05:56:20.52–05:56:22.68  あ、そう、ここにね、あんのは知ってたんだよね、
C6283  05:56:21.68–05:56:24.00  してね知ってたんだよねここで降りたからそう
H6792  05:56:22.76–05:56:23.80  ここで降りたから。
H6793  05:56:23.88–05:56:24.52  そう。
H6794  05:56:25.80–05:56:27.40  あ、ここで捕まっちゃったんですか?
C6284  05:56:25.84–05:56:27.76  あっここで捕まっちゃったんですかそう
H6795  05:56:27.72–05:56:28.28  そう。
C6285  05:56:28.88–05:56:29.60  ここで死んだ
H6796  05:56:28.92–05:56:30.12  ここで死んだ。
H6797  05:56:31.56–05:56:34.28  え、でも今回めっちゃ生存したらしいから。
C6286  05:56:31.60–05:56:36.00  でも今回めっちゃ生存したらしいから19バスって4019
H6798  05:56:34.36–05:56:36.28  え、1級橋って4019
C6287  05:56:36.88–05:56:44.24  ピン立てた1010909090了解すごいそれどうやってピン刺してんの
H6799  05:56:37.08–05:56:40.12  ピン立てた101090。
H6800  05:56:41.30–05:56:42.26  1090両
H6801  05:56:42.98–05:56:44.50  すごいそれどうやってピンさしてんの?
C6288  05:56:45.04–05:56:48.88  これ何かヘリの特権みたいですよへえおもろいね
H6802  05:56:45.14–05:56:47.38  これなんかヘリの特権みたいですよ。
H6803  05:56:48.02–05:56:48.90  へえ、おもろいね
C6289  05:56:50.16–05:56:55.20  遠っ場所が初めて使いました今日今日からだもんねこれね
H6804  05:56:50.50–05:56:50.58  と
H6805  05:56:51.38–05:56:53.22  場所が、あの、初めて使いました
H6806  05:56:54.42–05:56:55.78  今日からだもんねこれね。
C6290  05:56:55.84–05:56:58.00  一応昨日の後半からだったんですけど、
H6807  05:56:56.10–05:57:01.06  一応昨日の後半からだったんですけど、今日はみんな使ってもいいよみたいな感じ。
C6291  05:56:58.64–05:57:02.56  今日はみんな使ってもいいよみたいな感じああシステムはあったんだ
```

#### T05:57

```text
H6808  05:57:01.14–05:57:03.14  ああ、なんかシステムはあったんだ。
C6292  05:57:17.10–05:57:18.30  あっすいません、見てなかったです。
H6809  05:57:17.18–05:57:18.54  あ、すいません、見てなかったです。
C6293  05:57:18.54–05:57:25.26  いえいえ、大丈夫です川渡る時ってさ5004の橋以外から渡る方法ってあるその真南以外
H6810  05:57:18.62–05:57:24.06  いえいえ、大丈夫です川渡る時ってさ、5004の橋以外から渡る方法ってある?
H6811  05:57:24.14–05:57:25.74  その真南以外。
H6812  05:57:32.46–05:57:34.46  5004から渡ります。
C6294  05:57:33.02–05:57:33.90  5004から渡ります。
C6295  05:57:37.98–05:57:41.74  うちもよくやってるやつや何々か分かります?
H6813  05:57:38.14–05:57:39.58  うちもよくやってるやつや。
H6814  05:57:40.46–05:57:41.90  何々か分かります?
C6296  05:57:42.78–05:57:46.62  OK何々で了解ですなんかマップ見ないとわかんない。
H6815  05:57:43.10–05:57:46.78  オッケー、何々で了解ですなんかマップ見ないとわかんない
C6297  05:57:46.62–05:57:48.14  わかんない。
H6816  05:57:47.82–05:57:48.54  わかんない。
C6298  05:57:48.62–05:57:51.66  私、私も今運転中だから、マップ開けようという。
H6817  05:57:48.86–05:57:55.50  私も今運転中だからマップ開けすまペッパーに連絡しないとなみたいなこと考えてたわ。
C6299  05:57:51.74–05:57:55.18  うちも今ペッパーに連絡しないとなみたいなこと考えてたわ。
C6300  05:57:55.90–05:57:56.06  これ
```

#### T05:58

```text
C6301  05:58:01.10–05:58:02.38  もしかして警察もいるのか。
H6818  05:58:01.10–05:58:03.02  これもしかして警察もいるのか?
C6302  05:58:04.06–05:58:04.70  エアドロ。
C6303  05:58:05.34–05:58:07.10  あ、エアドロって警察もいんのか。
H6819  05:58:05.58–05:58:07.34  エアドロって警察もいんのか?
C6304  05:58:07.26–05:58:08.14  あ、いますいます。
H6820  05:58:07.42–05:58:09.02  あ、いますいます、この間いましたね。
C6305  05:58:08.14–05:58:08.78  この間いましたね。
C6306  05:58:09.26–05:58:10.38  あ、確かにいたね。
H6821  05:58:09.42–05:58:11.82  あ、確かにいたね、あの誰も。
C6307  05:58:10.46–05:58:11.58  あの、誰も。
C6308  05:58:12.78–05:58:15.42  誰も近づけないエアドロのやつね、消えたやつ。
H6822  05:58:13.09–05:58:15.57  誰も近づけないやつね、消えたやつ。
H6823  05:58:15.65–05:58:17.57  そう確かにゴーさんいたな。
C6309  05:58:15.88–05:58:19.96  確かにゴーさんいたなゴーさん手を挙げて真ん中いたな駐車場に。
H6824  05:58:17.65–05:58:17.97  ゴーサ
H6825  05:58:18.61–05:58:20.13  バカいたな、駐車場に
C6310  05:58:21.16–05:58:24.12  だからあのあとオレンジめっちゃ打ってきたからびっくりしたんだ
H6826  05:58:21.25–05:58:23.73  だからあの後オレンジめっちゃ打ってきたから、
H6827  05:58:23.73–05:58:24.37  びっくりしちゃった。
C6311  05:58:29.72–05:58:33.24  えっこれからあっ待ってここから行ったらダメなんか。
H6828  05:58:32.21–05:58:33.49  ここから行ったらダメなんか
C6312  05:58:34.76–05:58:36.84  あっここから行ったらダメそう古賀さん
H6829  05:58:35.09–05:58:36.53  ここから行ったらダメそう。
C6313  05:58:37.08–05:58:40.84  えっとえっとここに渡れるよ一応もう一個あっピンさせないわ。
H6830  05:58:37.17–05:58:39.89  えっと、えっと、ここに渡れるよ、一応もう1個。
H6831  05:58:39.97–05:58:41.01  あ、ピンさせないわ。
C6314  05:58:41.64–05:58:46.60  このまっすぐ行った先で彼と危ないから気をつけてねピンクの人たちあっオッケー?
H6832  05:58:41.84–05:58:44.88  このまっすぐ行った先で彼氏と危ないから気をつけてね、
H6833  05:58:44.88–05:58:46.00  ピンクの人たち。
H6834  05:58:46.32–05:58:46.64  オッケー
C6315  05:58:47.94–05:58:48.50  えっと、どこだ。
C6316  05:58:48.50–05:58:50.10  もう緑が線路までいるから。
H6835  05:58:48.88–05:58:50.40  緑が線路までいるから。
C6317  05:58:51.38–05:58:52.01  これ行けんの、それ。
C6318  05:58:53.06–05:58:55.06  この今指してる場所から行くと危ないって話。
H6836  05:58:53.20–05:58:56.24  この今さしてる場所から行くと危ないってこと西側から来ないと、
C6319  05:58:55.06–05:58:55.22  はい。
C6320  05:58:55.62–05:58:57.38  かなり回
H6837  05:58:56.24–05:58:58.80  絶対な誰かの車にはぶつかると思うよ。
H6838  05:58:59.44–05:58:59.76  了解
```

#### T05:59

```text
H6839  05:59:04.00–05:59:04.56  回ってくれ
C6321  05:59:04.02–05:59:04.26  ってくる。
C6322  05:59:05.38–05:59:06.98  え、なんで、えっと、立ち合っちゃった。
H6840  05:59:06.16–05:59:08.48  と立ち合っちゃったガチ北から行った方がいい。
C6323  05:59:07.46–05:59:08.41  ガチ北から行った方がいい。
C6324  05:59:08.41–05:59:09.46  信じてくれます、私の。
H6841  05:59:08.56–05:59:09.60  信じてくれます私の。
C6325  05:59:09.94–05:59:11.22  あ、全然信じてますよ。
C6326  05:59:11.86–05:59:12.26  だって、これ。
H6842  05:59:11.98–05:59:14.22  だって、これ死んでも押収されないし
C6327  05:59:12.90–05:59:14.02  死んでも押収されないし。
C6328  05:59:16.58–05:59:17.38  命無料。
H6843  05:59:16.86–05:59:17.50  命無料
C6329  05:59:18.32–05:59:18.96  医療費ぐらい。
H6844  05:59:18.38–05:59:18.94  医療費ぐらい
C6330  05:59:18.96–05:59:19.68  ここは大丈夫。
C6331  05:59:20.00–05:59:21.92  青いグラスでいけるか分かんないですけど。
H6845  05:59:21.74–05:59:25.42  ですけど待って、902緑来た902緑。
C6332  05:59:22.24–05:59:24.08  待って、90に緑来た。
C6333  05:59:24.08–05:59:24.96  90に緑。
C6334  05:59:26.00–05:59:27.04  緑やるかじゃ
H6846  05:59:26.22–05:59:27.58  緑やるかじゃあ。
C6335  05:59:30.40–05:59:30.48  あ。
C6336  05:59:30.48–05:59:32.24  RPRが全部回収した。
H6847  05:59:30.78–05:59:32.46  rprが全部回収した。
C6337  05:59:34.08–05:59:34.48  青かも。
C6338  05:59:34.56–05:59:35.28  どっち行ったか分かん
H6848  05:59:36.30–05:59:37.10  どっち行ったことある?
C6339  05:59:36.96–05:59:37.04  ない。
C6340  05:59:37.04–05:59:38.24  ヘリピックだ、ヘリピック。
C6341  05:59:38.88–05:59:40.16  ああ、ヘリか。
C6342  05:59:40.56–05:59:41.20  ヘリか。
C6343  05:59:41.84–05:59:44.56  今動き始めた。
H6849  05:59:42.19–05:59:44.51  今動き始めた
C6344  05:59:45.68–05:59:46.24  乗ってる、それ。
H6850  05:59:45.79–05:59:47.39  乗ってるそれ今から乗る?
C6345  05:59:46.24–05:59:46.88  今から乗る?
C6346  05:59:48.00–05:59:48.96  動いて乗ってる。
H6851  05:59:48.19–05:59:49.47  動いて乗ってる。
C6347  05:59:51.04–05:59:51.60  追ってる。
H6852  05:59:51.23–05:59:55.47  追ってる、90側行ってる90だからビビーかこれ。
C6348  05:59:51.80–05:59:55.32  90側行ってる90だからBBかこれ
C6349  05:59:55.48–06:00:00.04  ワンチャンフェイクかもしんないけど追うわ一応OK北側行っちゃってんのかも。
H6853  05:59:55.55–05:59:57.15  まあ、ワンチャンフェイクかもしんないけど、
H6854  05:59:57.15–05:59:58.27  追うわ一応。
H6855  05:59:58.59–06:00:00.51  ok北側行っちゃってんのかも。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 06:00–06:10

[06:00](#t0600) · [06:01](#t0601) · [06:02](#t0602) · [06:03](#t0603) · [06:04](#t0604) · [06:05](#t0605) · [06:06](#t0606) · [06:07](#t0607) · [06:08](#t0608) · [06:09](#t0609)

#### T06:00

```text
C6350  06:00:00.52–06:00:06.36  いや今90から何か90から何か何か了解90から何か砂漠方面行ってる。
H6856  06:00:00.59–06:00:03.15  いや、今90からなんか90からなん
H6857  06:00:03.31–06:00:03.47  か
H6858  06:00:04.43–06:00:06.91  90からなんか砂漠方面行ってる。
C6351  06:00:07.00–06:00:07.96  砂漠方面。
H6859  06:00:07.23–06:00:08.19  砂漠方面
C6352  06:00:09.96–06:00:11.00  山越えて砂
H6860  06:00:10.19–06:00:11.15  山越えて。
C6353  06:00:13.00–06:00:14.44  漠側何か中
H6861  06:00:13.26–06:00:15.90  博川なんか中心できたらいいのになこれ。
C6354  06:00:15.64–06:00:17.16  西側向かってるかも
H6862  06:00:15.98–06:00:17.74  西側向かってるかも?
C6355  06:00:21.00–06:00:26.82  西側向かってるんだったら5000番通過ねえ今どっかで見えす
H6863  06:00:21.18–06:00:24.38  西側向かってるんだったら5000番通過
H6864  06:00:25.18–06:00:25.34  ね
H6865  06:00:26.78–06:00:26.86  え
C6356  06:00:27.30–06:00:31.46  東側にいる東側砂漠東
H6866  06:00:27.50–06:00:32.22  東側行ってる東側、砂漠東側行くって早くない?
H6867  06:00:32.38–06:00:33.82  もう私たちが曲がってきてる。
C6357  06:00:33.14–06:00:35.38  側砂漠降りそう砂漠降りそう
H6868  06:00:33.90–06:00:35.90  砂漠降りそう、砂漠降りそう。
C6358  06:00:36.82–06:00:37.54  街行きそう
H6869  06:00:37.02–06:00:38.14  街行きそう。
C6359  06:00:39.46–06:00:45.54  砂漠今降りた砂漠今降りた4000番台あたり40144014
H6870  06:00:39.90–06:00:40.78  砂漠今降りた。
H6871  06:00:40.86–06:00:41.90  砂漠今降りた。
H6872  06:00:42.64–06:00:45.68  4000番台あたりに4014014
C6360  06:00:47.06–06:00:49.54  砂漠降りた4014もうすぐ行けるえっそれって
H6873  06:00:48.24–06:00:51.60  01もうすぐ行けるえ、それって徒歩1人徒歩いる
C6361  06:00:51.06–06:00:51.30  徒歩?
C6362  06:00:51.30–06:00:56.88  4014あっでもミミちゃんがさしたとこらへんなマジでもう着く。
H6874  06:00:53.44–06:00:55.76  あでもゆみちゃんが刺したとこら辺だマジで。
H6875  06:00:58.56–06:01:01.12  あ、車に乗り換えて逃走してる今。
C6363  06:00:58.72–06:01:00.56  車に乗り換えて逃走してる今。
```

#### T06:01

```text
C6364  06:01:02.16–06:01:03.12  青の車?
H6876  06:01:02.32–06:01:02.88  青の車?
C6365  06:01:03.60–06:01:04.32  青の車。
H6877  06:01:03.68–06:01:08.16  青の車それね、山ね、山山
C6366  06:01:04.40–06:01:04.80  それね。
C6367  06:01:05.12–06:01:05.92  山ね。
C6368  06:01:05.92–06:01:06.32  山ね。
C6369  06:01:06.32–06:01:06.80  山ね。
C6370  06:01:07.28–06:01:07.92  山山。
C6371  06:01:08.48–06:01:08.96  山か。
C6372  06:01:09.52–06:01:10.80  このヘリが追いかけてるとこだ。
H6878  06:01:09.68–06:01:11.44  このヘリが追いかけてるとこだ。
C6373  06:01:16.64–06:01:18.80  さあ、いろんな走れるか?
H6879  06:01:16.91–06:01:17.31  さあ、今
H6880  06:01:18.27–06:01:20.43  走れるかやれるのか?
C6374  06:01:19.12–06:01:19.92  やれるのか?
C6375  06:01:20.72–06:01:22.88  みんな一生懸命ヘリがついてってる。
H6881  06:01:20.99–06:01:23.39  みんな一生懸命ヘリがついてってる。
C6376  06:01:23.20–06:01:25.68  違かったら距離だけど、多分これだと思う。
H6882  06:01:23.55–06:01:25.79  なかったら無理だけど、多分これだと思う。
H6883  06:01:25.87–06:01:28.43  でも青ヘリもまた追っかけていってるよ。
C6377  06:01:25.92–06:01:27.92  青ヘリもまた追っかけてってるよ。
H6884  06:01:28.75–06:01:30.19  ok見てる見てる。
C6378  06:01:28.98–06:01:29.78  見てる見てる。
C6379  06:01:30.66–06:01:35.22  すごいダイスああ5001アジト5001チャージと前50001アジト前に
H6885  06:01:30.99–06:01:34.19  すごい台数5001アジト5001チャージ前、
H6886  06:01:34.19–06:01:34.91  5001チャット前
C6380  06:01:36.66–06:01:40.18  50001もうちょっとで向こうでこのアイコンの方向かってる。
H6887  06:01:37.23–06:01:39.47  もうちょっとですよ。
C6381  06:01:40.18–06:01:42.42  鼻のアイコンの方向かってるああ了解了解了解了
H6888  06:01:40.35–06:01:41.15  鼻のアイコン向かっ。
H6889  06:01:41.78–06:01:42.18  ああ、了解
C6382  06:01:43.06–06:01:47.61  解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了解了
H6890  06:01:43.06–06:01:46.02  なんか中ね、南下中、このままだと高級住宅街の方行く。
H6891  06:01:46.10–06:01:46.50  あ、高級
H6892  06:01:47.14–06:01:47.62  の方行く?
C6383  06:01:49.46–06:01:51.46  解このままマジで同じ道路だな。
H6893  06:01:49.86–06:01:51.62  このままマジで同じ道路だな。
C6384  06:01:51.46–06:01:54.50  あれ、あのステージの前通過したフェス会場みたいなとこ
H6894  06:01:51.70–06:01:55.06  あれ、あの、ステージの前通過したフェス会場みたいなとこ。
C6385  06:01:56.10–06:01:56.50  なるほど
C6386  06:01:58.18–06:02:01.06  何か目の前に黒が走ってる黒のパラゴン
H6895  06:01:58.26–06:02:01.62  なんか、目の前に黒が走ってる、黒のパラゴン。
```

#### T06:02

```text
C6387  06:02:02.56–06:02:07.20  今高級住宅入るよ高級住宅入る1人振り直してるこの鼻のとこで
H6896  06:02:02.58–06:02:05.14  今、高級住宅入るよ、高級住宅入る。
H6897  06:02:05.46–06:02:07.78  1人直してる、この鼻のとこで。
C6388  06:02:07.92–06:02:11.36  高級住宅入った高級住宅入ったでもいいんじゃないリサちゃんそれ
H6898  06:02:08.02–06:02:09.94  高級住宅入った、高級住宅入った。
H6899  06:02:10.26–06:02:10.74  でもいいんじゃない?
H6900  06:02:10.82–06:02:11.78  リサちゃん、それ。
C6389  06:02:12.56–06:02:17.68  ごめんめっちゃ素通りしちゃったわそろそろパシュ前の方行くパシュ前の方西側
H6901  06:02:12.81–06:02:14.49  ごめん、めっちゃ掃除しちゃったわ。
H6902  06:02:14.65–06:02:15.85  そろそろパス前の方行く。
H6903  06:02:15.93–06:02:16.49  パス前の方
H6904  06:02:17.29–06:02:18.09  岸側。
C6390  06:02:19.60–06:02:25.52  高級住宅街西側向かってる高級住宅街の南側を西に向かってる今そろ
H6905  06:02:19.69–06:02:20.89  高級住宅街。
H6906  06:02:21.05–06:02:24.97  西側向かってる、高級住宅街の南側を西に向かってる今。
H6907  06:02:25.29–06:02:25.61  了解
C6391  06:02:26.96–06:02:29.68  そろテニス場そろそろテニス場そろそろテニス場
H6908  06:02:27.37–06:02:29.85  のテニス場、そろそろテニス場、そろそろテニス場
C6392  06:02:31.44–06:02:33.52  結構西側まで行ってんなえっ青?
H6909  06:02:31.69–06:02:34.97  結構西側まで行ってんなえ青テニス場通過、
C6393  06:02:33.92–06:02:35.68  テニス場通過そう青青ね
H6910  06:02:34.97–06:02:36.25  そう、青青ね。
H6911  06:02:36.65–06:02:39.21  テニスゾーンテニス場通過。
C6394  06:02:37.26–06:02:38.78  テニス場通過
H6912  06:02:40.72–06:02:45.92  さあ、南側向かってる南側、テニス場を南に左折。
C6395  06:02:41.74–06:02:47.18  南側向かってる南側テニス場を南に右折左折やばいややこしすぎる何だこれ
H6913  06:02:46.00–06:02:46.96  やばい、ややこすぎる。
H6914  06:02:47.04–06:02:47.84  なんだこれ。
H6915  06:02:48.64–06:02:51.28  また南、また西側西側に入ってる、街側に入ってる?
C6396  06:02:49.10–06:02:52.62  また西側に入ってる町側に入ってる町側に入ってるよ
H6916  06:02:51.36–06:02:53.20  もう街側に入ってるよ。
C6397  06:02:54.54–06:02:58.06  ゴルフ場前あっ今ちょっと入ったかな
H6917  06:02:54.56–06:02:56.08  あ、ゴルフ場前。
H6918  06:02:56.24–06:02:58.56  あ、今ちょっと入ったかな?
```

#### T06:03

```text
C6398  06:03:01.34–06:03:08.30  入っちゃったかアジトその辺なんだああ何かでっかいアジトあるかあそこ
H6919  06:03:01.44–06:03:02.64  入っちゃったか?
H6920  06:03:02.88–06:03:04.24  アジトその辺なんだ。
H6921  06:03:04.32–06:03:04.56  ああ
H6922  06:03:05.36–06:03:06.56  なんかでか入ったけど。
H6923  06:03:06.64–06:03:08.80  1回アジトあるかあそこ。
H6924  06:03:09.28–06:03:10.64  もう入っちゃったかな。
C6399  06:03:09.38–06:03:10.18  入っちゃったかな
C6400  06:03:11.46–06:03:12.10  あ忘れてた
H6925  06:03:11.60–06:03:12.24  忘れてた。
C6401  06:03:13.30–06:03:16.26  わそのピンでけえけども入っちゃったか。
H6926  06:03:13.50–06:03:16.46  ま、そのピンでけーけども、入っちゃったから。
C6402  06:03:16.26–06:03:17.62  多分入っちゃったな。
H6927  06:03:16.54–06:03:18.22  多分入っちゃったな。
C6403  06:03:18.18–06:03:19.78  入っちゃったか了解了解
H6928  06:03:18.38–06:03:19.10  入っちゃったか
H6929  06:03:19.82–06:03:20.22  了解
C6404  06:03:21.62–06:03:23.06  あ入っちゃったっぽいな。
H6930  06:03:22.54–06:03:23.66  っちゃったっぽいな。
H6931  06:03:27.50–06:03:29.34  そう、そ、そこら辺ピンクの人たち。
C6405  06:03:27.54–06:03:30.50  そうそこらへんピンクの人達ああオッケーオッケーオッケー。
H6932  06:03:29.42–06:03:30.46  ああ、オッケー、オッケー。
C6406  06:03:30.50–06:03:32.98  いやちょっと今代々木公園みたいなとこいる
H6933  06:03:30.62–06:03:33.58  いや、ちょっと今、代々木公園みたいなとこいる。
C6407  06:03:35.06–06:03:37.38  代々木公園のね横が人っぽいわ。
H6934  06:03:35.18–06:03:37.58  代々木公園のね、横がちょっとっぽいわ。
C6408  06:03:37.46–06:03:43.24  あれね代々木公園の赤丸のピンアジト襲撃したら殺されるよね、
H6935  06:03:37.66–06:03:38.78  あれね、代々公園
H6936  06:03:40.14–06:03:40.54  のピン。
H6937  06:03:41.02–06:03:43.42  これ、味と襲撃したら殺されるよね。
C6409  06:03:43.24–06:03:47.32  もう社会的に社会的に殺される社会的に抹殺される
H6938  06:03:43.50–06:03:44.38  もう社会的に
H6939  06:03:45.10–06:03:45.98  社会的に殺す。
H6940  06:03:46.06–06:03:47.50  社会的に摩擦される。
C6410  06:03:50.36–06:03:52.12  一時一時的なあの
H6941  06:03:51.34–06:03:52.38  一時的なの
C6411  06:03:54.20–06:03:55.08  あっこれ持っていきます
H6942  06:03:54.54–06:03:55.26  これ持ってきちゃ
C6412  06:03:57.88–06:03:59.16  あっ持って帰ろうかな。
H6943  06:03:57.90–06:03:59.42  あ持って帰ろうかな。
C6413  06:03:59.32–06:04:00.20  ありがとう。
H6944  06:03:59.50–06:04:00.46  ありがとう。
```

#### T06:04

```text
C6414  06:04:01.64–06:04:02.52  ありがとうね
H6945  06:04:01.74–06:04:02.94  ありがとうね。
C6415  06:04:04.92–06:04:09.72  ガジト戻りますねみんなあのちょっとエアドロー取れなくて、
H6946  06:04:05.18–06:04:06.94  ガジと戻りますね。
H6947  06:04:07.10–06:04:08.70  みんなのちょっとエアドロ
H6948  06:04:09.26–06:04:12.62  取れなくて悔しいなーって思ってるかも知れないんですけど、
C6416  06:04:09.72–06:04:12.44  悔しいなって思ってるかもしれないんですけど
C6417  06:04:13.88–06:04:16.52  一ついい報告がありまして、
H6949  06:04:14.22–06:04:14.62  一つ
H6950  06:04:15.26–06:04:16.94  いい報告がありまして、
C6418  06:04:18.36–06:04:19.24  あのラッターさんが
H6951  06:04:18.38–06:04:20.14  あの、ラッターさんが、
H6952  06:04:20.78–06:04:25.98  あのー、590個のダイヤモンドを6000万で売ってくれるらしくて、
C6419  06:04:21.40–06:04:25.72  590個のダイヤモンドを6000万で売ってくれるらしくて、
H6953  06:04:25.98–06:04:26.86  え、あと、あの
C6420  06:04:26.20–06:04:26.84  あとあの
C6421  06:04:27.88–06:04:29.16  激安なんじゃないの?
H6954  06:04:28.14–06:04:28.94  激安なんじゃない
C6422  06:04:29.16–06:04:29.80  そんなことないの?
C6423  06:04:29.80–06:04:32.92  鉱石系も含めて丸々6000万。
H6955  06:04:31.34–06:04:33.02  も含めて丸々6000万
C6424  06:04:37.32–06:04:37.56  なので、
H6956  06:04:37.50–06:04:38.22  なので、
C6425  06:04:38.84–06:04:39.16  はい。
H6957  06:04:38.86–06:04:39.02  はい。
C6426  06:04:43.48–06:04:44.92  終了お願いします。
H6958  06:04:43.75–06:04:44.87  終了お願いします
H6959  06:04:46.15–06:04:47.03  歯磨きの声がする
C6427  06:04:48.18–06:04:48.42  えっ?
H6960  06:04:48.23–06:04:48.39  え
C6428  06:04:50.02–06:04:50.98  ラトル
H6961  06:04:50.39–06:04:51.27  らとる
C6429  06:04:52.58–06:04:52.74  えっ?
C6430  06:04:53.14–06:04:55.62  フル歯磨きの声がするなラトル
H6962  06:04:53.59–06:04:55.11  歯磨きの声がするな。
H6963  06:04:55.27–06:04:55.83  ラトル
C6431  06:04:56.26–06:05:02.98  電話した今日今日電話してねえよお前になんかしてただろしてたすまんさっき来た
H6964  06:04:56.47–06:04:57.67  電話した今日。
H6965  06:04:57.99–06:05:01.99  今日電話してねえよお前になんかしてただろしてた。
```

#### T06:05

```text
H6966  06:05:02.15–06:05:03.59  すまん、さっき来た。
C6432  06:05:03.70–06:05:09.30  ひどいよ遅いよひどいね遅い忍はもう電話した時出なかったしみんな
H6967  06:05:03.91–06:05:05.35  ひどいよ、遅いよ。
H6968  06:05:05.43–06:05:06.31  ひどいね。
H6969  06:05:06.39–06:05:07.19  遅い。
H6970  06:05:07.35–06:05:08.47  しのみも電話した時
H6971  06:05:08.47–06:05:09.43  出なかったし、みんな。
C6433  06:05:09.62–06:05:14.02  うちの電話になんか出ないんや違うんですよほんと出たかったほんとに出たかった言い訳は
H6972  06:05:09.92–06:05:11.52  うちの電話になんか出ないんや。
H6973  06:05:12.08–06:05:13.68  本当出たかった、本当だよ。
H6974  06:05:13.76–06:05:15.20  言い訳は聞きたくない。
C6434  06:05:14.02–06:05:17.62  聞きたくない言い訳は聞きたくない親ドロップ終わった
H6975  06:05:15.28–06:05:17.76  言い訳は聞きたくない、大宿ブロップ終わった
C6435  06:05:19.06–06:05:19.70  タヤはタヤ
H6976  06:05:19.20–06:05:19.92  たやはたや
C6436  06:05:20.90–06:05:23.14  タヤは今アジトにいるかな?
H6977  06:05:21.04–06:05:23.68  たやは今、アジトにいるかな?
C6437  06:05:24.98–06:05:28.10  ピンクギャング様に今日のファーム分を売るんだ。
H6978  06:05:25.28–06:05:28.32  ピンクギャング様に今日のファーノ分を売るんだ。
C6438  06:05:28.26–06:05:31.94  いやそう聞いためっちゃ安値で売ってくれるみたいなやつだよね。
H6979  06:05:28.40–06:05:29.36  いや、そう、聞いた。
H6980  06:05:29.44–06:05:32.24  めっちゃ安値で売ってくれるみたいなやつだよね。
C6439  06:05:32.02–06:05:32.98  安値なのか?
H6981  06:05:32.32–06:05:33.36  安値なのか?
C6440  06:05:33.30–06:05:33.94  わかんねえ。
H6982  06:05:33.44–06:05:35.04  わかんねえ安値なんだ。
C6441  06:05:33.94–06:05:34.66  安値なんだ。
C6442  06:05:34.98–06:05:35.62  安値なんだ。
H6983  06:05:35.12–06:05:35.84  安値なんだ。
C6443  06:05:35.78–06:05:36.50  稼いでんの?
H6984  06:05:36.00–06:05:36.72  稼いでんの?
C6444  06:05:36.98–06:05:37.70  いや全く。
H6985  06:05:37.04–06:05:37.28  いや、
H6986  06:05:37.44–06:05:38.16  全く?
C6445  06:05:40.42–06:05:42.18  相場がわかんないそもそも。
H6987  06:05:40.74–06:05:42.74  相場がわかんない、そもそも。
C6446  06:05:42.98–06:05:46.34  でも今6000万で前回他のギャングとやったんで。
H6988  06:05:43.06–06:05:46.82  あでもま6000万で前回他のギャングとやったんで。
C6447  06:05:46.98–06:05:48.42  じゃあそれが相場なのかも。
H6989  06:05:47.14–06:05:48.82  じゃそれが相場なのかも。
C6448  06:05:48.58–06:05:49.54  それぐらいでいいですよ。
H6990  06:05:48.90–06:05:50.10  それぐらいでいいですよ。
C6449  06:05:50.28–06:05:51.16  声かっこいい。
H6991  06:05:50.42–06:05:51.54  声かっこいい。
C6450  06:05:51.72–06:05:52.44  来た来た来た来た。
H6992  06:05:51.78–06:05:52.66  来た来た来た来た。
C6451  06:05:52.68–06:05:53.48  声かっこいい。
H6993  06:05:52.82–06:05:53.86  声かっこいい。
C6452  06:05:53.96–06:05:54.44  はい、もしもし。
H6994  06:05:54.10–06:05:54.82  はい、もしもし
C6453  06:05:56.12–06:05:56.52  はい。
H6995  06:05:59.22–06:06:00.02  6箇所目か。
C6454  06:05:59.88–06:06:01.64  すごい戦いの後。
```

#### T06:06

```text
H6996  06:06:00.26–06:06:02.10  すごい戦いの後。
C6455  06:06:01.96–06:06:04.68  警察車両っぽいけど、修理でいいですか、これ。
H6997  06:06:02.26–06:06:04.66  警察車両っぽいけど、修理でいいんですか、
H6998  06:06:04.66–06:06:05.22  これ。
C6456  06:06:05.16–06:06:08.44  うん、これ、修理、お願いします。
H6999  06:06:05.38–06:06:08.50  うん、彼氏修理をお願いします。
C6457  06:06:08.52–06:06:12.04  これ、ちょっと、なごみすぎるわ、声が。
H7000  06:06:08.58–06:06:08.66  これ
H7001  06:06:09.70–06:06:10.10  できない。
H7002  06:06:10.82–06:06:11.78  和みすぎるわ。
H7003  06:06:11.86–06:06:13.30  声がらしい。
C6458  06:06:12.28–06:06:12.68  らしい。
C6459  06:06:13.40–06:06:15.00  あの、エアドロップ行ってきたから。
H7004  06:06:13.46–06:06:15.54  あの、エアドラップ行ってきたから。
C6460  06:06:16.76–06:06:17.72  修理できない。
C6461  06:06:19.24–06:06:19.96  めっちゃできる。
H7005  06:06:19.46–06:06:19.94  めっちゃできる
H7006  06:06:21.14–06:06:22.18  ハさんokです。
C6462  06:06:22.02–06:06:23.22  ありがとうございました。
H7007  06:06:22.26–06:06:23.70  ありがとうございました。
C6463  06:06:24.18–06:06:26.34  これちょっとバグでボディーが直ってないときあるんで、
H7008  06:06:24.26–06:06:26.58  これちょっとバグでボディが直ってない時あるんで、
C6464  06:06:26.34–06:06:27.86  ちょっと確認だけお願いしますのって。
H7009  06:06:26.58–06:06:28.90  ちょっと確認だけお願いしますってokです
C6465  06:06:27.86–06:06:28.90  あっ、OKです。
C6466  06:06:31.46–06:06:32.50  直ってそう。
H7010  06:06:31.78–06:06:32.74  直ってそう。
C6467  06:06:32.58–06:06:34.42  あっ、これボディーってどれですか?
H7011  06:06:32.82–06:06:34.58  あ、これボディってどれですか?
C6468  06:06:34.42–06:06:35.22  左から2番目?
H7012  06:06:34.66–06:06:35.54  左から2番目。
H7013  06:06:35.62–06:06:35.70  はい
C6469  06:06:36.18–06:06:37.46  左から2番目やと思います。
H7014  06:06:36.34–06:06:38.34  左から2番目やと思います?
C6470  06:06:38.34–06:06:40.18  ボディー68ですわ、これ。
H7015  06:06:38.58–06:06:40.26  ボディ68ですわ、これ。
C6471  06:06:40.34–06:06:41.22  ああ、出た出た出た。
H7016  06:06:40.42–06:06:41.14  ああ、出た出た出た。
C6472  06:06:41.22–06:06:42.98  ちょっともう一回蹴って直しますね。
H7017  06:06:41.47–06:06:43.15  ちょっともう1回蹴って直しますね。
C6473  06:06:43.06–06:06:43.94  ありがとうございます。
H7018  06:06:43.31–06:06:44.03  ありがとうございます。
C6474  06:06:44.10–06:06:44.82  なるほどね。
H7019  06:06:44.11–06:06:45.47  あ、なるほどね。
H7020  06:06:45.79–06:06:46.43  そう。
H7021  06:06:49.63–06:06:50.43  なんで終わんねこれ。
C6475  06:06:49.78–06:06:54.18  そっか、警察の人来ないやつみたいなやつなのね。
H7022  06:06:50.59–06:06:54.67  そっか、警察の人来ないやつみたいなやつなんだね。
C6476  06:06:55.08–06:06:56.36  うん、そうです。
H7023  06:06:55.15–06:06:56.83  うん、そうです。
H7024  06:06:58.75–06:07:00.91  え、何がもらえるんですか、あれ。
C6477  06:06:58.84–06:07:00.28  え、何がもらえるんですか?
```

#### T06:07

```text
C6478  06:07:00.36–06:07:01.56  あれ、エアドロップ。
H7025  06:07:00.99–06:07:02.11  いや、トロッコ。
C6479  06:07:02.84–06:07:04.04  正直あんまり分かってません。
H7026  06:07:02.99–06:07:04.67  正直あんまり分かってません。
C6480  06:07:05.08–06:07:06.44  あ、分かってないけど楽しいかな。
H7027  06:07:05.15–06:07:07.15  あ、分かってないけど、楽しいかな。
C6481  06:07:07.64–06:07:11.48  そう、みんなが来そうだから、いいものが来てもらえるかな。
H7028  06:07:07.79–06:07:09.71  そう、みんなが来そうだから。
H7029  06:07:10.30–06:07:12.14  いいものが来てもらえるかな。
C6482  06:07:12.92–06:07:14.12  これでいかがでしょうか?
H7030  06:07:13.10–06:07:14.46  これでいかがでしょうか。
C6483  06:07:14.28–06:07:14.84  お金かな?
H7031  06:07:14.54–06:07:15.10  お金かな。
C6484  06:07:15.48–06:07:16.68  今見てみます。
H7032  06:07:15.74–06:07:16.86  今見てみます。
C6485  06:07:17.08–06:07:17.40  お願いします。
H7033  06:07:17.18–06:07:18.06  お願いします。
C6486  06:07:17.40–06:07:19.96  うーん、きっとお金なのかな。
C6487  06:07:21.80–06:07:22.60  ばっちりです。
H7034  06:07:22.14–06:07:22.78  ばっちりです。
C6488  06:07:22.60–06:07:23.56  ありがとうございます。
H7035  06:07:22.86–06:07:23.74  ありがとうございます。
C6489  06:07:23.56–06:07:24.04  あ、OKです。
H7036  06:07:23.82–06:07:24.22  okです。
C6490  06:07:24.04–06:07:24.76  よかったです。
H7037  06:07:24.30–06:07:25.74  よかったですでは気をつけて。
C6491  06:07:24.76–06:07:25.64  では、お気をつけて。
C6492  06:07:25.72–06:07:26.76  はい、ありがとうございました。
H7038  06:07:25.82–06:07:27.34  はい、ありがとうございました。
C6493  06:07:33.56–06:07:33.88  やばい。
H7039  06:07:33.74–06:07:36.30  やばいなんかパシフィックでめっちゃ緊張したから、
C6494  06:07:33.88–06:07:36.04  なんかパシフィックでめっちゃ緊張したから、
C6495  06:07:36.04–06:07:37.56  なんか変に具合悪いわ。
H7040  06:07:36.30–06:07:38.14  なんか変に具合悪いわ。
C6496  06:07:38.44–06:07:39.96  緊張すると具合悪くね。
H7041  06:07:38.62–06:07:39.98  緊張すると具合悪くね?
C6497  06:07:40.84–06:07:41.80  緊張終わった後。
H7042  06:07:41.14–06:07:42.18  緊張終わった後
C6498  06:07:46.84–06:07:50.12  やっぱ日常生活であんま緊張することってないからな。
H7043  06:07:47.14–06:07:50.74  日常生活であんま緊張することってないからなぁ。
H7044  06:07:57.30–06:07:57.94  あれやな
C6499  06:07:58.36–06:08:01.64  プールラッカー練習しといた方が念のためええかもな。
H7045  06:07:58.58–06:08:02.10  プール落下は練習しといた方が念のためええかもな。
```

#### T06:08

```text
C6500  06:08:02.04–06:08:03.40  プールラッカー熱いよね。
H7046  06:08:02.26–06:08:03.46  プール落下暑いよね。
H7047  06:08:03.54–06:08:05.94  で、まずトラちゃんがお、落ちればいいんじゃない?
C6501  06:08:03.56–06:08:05.48  まずトラちゃんが落ちればいいんじゃない?
C6502  06:08:07.08–06:08:07.48  おっと?
H7048  06:08:07.22–06:08:07.70  おっと?
C6503  06:08:08.36–06:08:09.48  お前バケモンなの?
H7049  06:08:08.62–06:08:10.06  お前化け物なの?
C6504  06:08:10.04–06:08:10.60  なんだい?
H7050  06:08:10.38–06:08:10.86  なんだい
C6505  06:08:11.64–06:08:11.88  どうだった?
H7051  06:08:11.82–06:08:12.62  どうだった?
C6506  06:08:12.60–06:08:12.76  中?
C6507  06:08:15.16–06:08:18.20  中はお前さ、頭おかしい?
H7052  06:08:15.34–06:08:15.98  中は
H7053  06:08:17.26–06:08:17.42  本当に
H7054  06:08:19.34–06:08:21.02  あの何がおかしいの?
C6508  06:08:19.40–06:08:21.72  あの、静かだった。
H7055  06:08:21.10–06:08:21.82  静かだった
C6509  06:08:22.28–06:08:22.44  や
H7056  06:08:22.94–06:08:23.34  ことさえ
C6510  06:08:23.56–06:08:24.44  ばい、頭悪めてきた。
H7057  06:08:23.98–06:08:24.14  頭
C6511  06:08:24.84–06:08:25.40  静かだった。
H7058  06:08:25.34–06:08:25.50  だった。
H7059  06:08:25.58–06:08:29.58  じゃあ何のために正面から警察何人か来て、
C6512  06:08:26.52–06:08:29.32  正面から警察何人か来て、
C6513  06:08:30.36–06:08:31.64  ラムチが殺して、
H7060  06:08:30.54–06:08:31.58  ラムチが殺して
C6514  06:08:33.94–06:08:36.34  ガレージは来なかったね。
H7061  06:08:34.14–06:08:35.02  ガレージは
H7062  06:08:35.66–06:08:36.54  来なかったね。
C6515  06:08:37.30–06:08:38.82  ああ、口の聞き方すんだ。
H7063  06:08:37.49–06:08:39.01  ああ、口の利き方すんな
C6516  06:08:39.30–06:08:39.78  うん。
C6517  06:08:41.70–06:08:42.74  一番いいよね、そういうの。
H7064  06:08:41.81–06:08:43.49  一番いいよね、そういうの。
C6518  06:08:43.62–06:08:44.02  うん。
H7065  06:08:44.13–06:08:46.37  え、ラムちゃんさ、どこでそんなキル取ったの?
C6519  06:08:44.18–06:08:46.26  え、ラムちゃんさ、どこでそんなキル取ったの?
C6520  06:08:46.26–06:08:46.90  正面は、
H7066  06:08:46.53–06:08:47.17  正面は
C6521  06:08:48.10–06:08:50.82  普通に警察きつそうだった。
H7067  06:08:48.29–06:08:48.93  普通に
H7068  06:08:49.81–06:08:51.49  警察きつそうだった。
C6522  06:08:51.70–06:08:52.90  うーん、なるほどね。
H7069  06:08:51.97–06:08:52.69  うん、なるほど
C6523  06:08:52.90–06:08:57.86  普通に、もう、もう、ガン振りみたいなところで、
H7070  06:08:56.37–06:09:00.45  ガン振りみたいなところで警察が見てたってことずっと。
C6524  06:08:58.26–06:08:58.90  警察が。
```

#### T06:09

```text
C6525  06:09:00.42–06:09:05.54  パラゴン詰めてる奥から見てて、めっちゃドワーって入ってきて。
H7071  06:09:00.61–06:09:05.49  パラゴン詰めてる奥から見てて、めっちゃドワーって入ってきて。
C6526  06:09:05.70–06:09:06.90  あ、それをやれたんだ。
H7072  06:09:05.81–06:09:06.93  あ、それをやれたんだ。
C6527  06:09:07.32–06:09:10.68  順番になんかすげえなでも結構
H7073  06:09:07.67–06:09:13.43  順番になんかすげえなえでも結構、結構いい感じで頭入ったかも。
C6528  06:09:11.32–06:09:17.16  結構いい感じで頭入ったかもいやでもナイスマジでほんとにマジでナイスだねよかった
H7074  06:09:13.51–06:09:15.91  いや、でもナイスマジで本当にさ
H7075  06:09:16.79–06:09:21.83  よなら終わってた相手も強いから、なんなら頭ピンって抜かれたかもしんないしね。
C6529  06:09:17.96–06:09:21.56  相手も強いから何なら頭ピンって抜かれたかもしんないしね
H7076  06:09:21.91–06:09:26.71  え、そうだからなんかね、結構、うわ、これじゃんけんぽんやなみたいな瞬間めっちゃあった。
C6530  06:09:21.96–06:09:27.08  そうだから何かね結構うわこれじゃんけんポンやなみたいな瞬間めっちゃあったナイスじゃ
H7077  06:09:26.79–06:09:28.07  ナイスじゃんけん勝ち。
C6531  06:09:27.08–06:09:30.44  んけん勝ちじゃんけん勝ったんだじゃんじゃんけん勝ったんだすばらしい
H7078  06:09:28.15–06:09:28.79  じゃんけんかったんだ
H7079  06:09:28.87–06:09:28.95  じゃあ
C6532  06:09:30.84–06:09:33.96  すばらしいマジで素晴らしいマジで素晴らしいよそれ
H7080  06:09:31.03–06:09:31.51  素晴らしい。
H7081  06:09:31.59–06:09:32.79  マジで素晴らしい。
H7082  06:09:32.95–06:09:34.23  マジで素晴らしいよ、それ。
C6533  06:09:34.52–06:09:39.10  ありがとうそれ次回もやってねちなみに次回はもうパシだけやろうぜ。
H7083  06:09:34.71–06:09:35.43  ありがとう。
H7084  06:09:35.51–06:09:36.15  それ次回も。
H7085  06:09:36.59–06:09:37.39  やってね、ちなみに。
H7086  06:09:37.47–06:09:39.71  うん、次回もパシだけやろうぜ。
C6534  06:09:41.10–06:09:44.46  それでは今回の功労者となった白波ラムネさん、
H7087  06:09:41.23–06:09:44.75  それでは、今回の功労者となった白波ラムネさん、
C6535  06:09:44.46–06:09:49.98  今回のパシフィックについて、あの何かあの気をつけていた点などはありますか?
H7088  06:09:44.75–06:09:47.87  今回のパシフィックについて、あの、何か、
H7089  06:09:47.87–06:09:50.11  あの、気をつけていた点などはありますか?
C6536  06:09:50.86–06:09:51.50  そうですね。
H7090  06:09:51.15–06:09:55.63  そうですね、今回は、ま、グレの定点は教わっていたんですが、
C6537  06:09:51.58–06:09:55.50  今回はグレの点々は教わっていたんですが、
C6538  06:09:55.98–06:09:59.18  ワンチャントロールするかもなということでグレは使わず、
H7091  06:09:56.03–06:09:58.35  ま、ワンチャントロールするかもなということで、
H7092  06:09:58.35–06:10:02.43  グレは使わず、あの、銃をずっと握りしめることを意識していました。
C6539  06:09:59.18–06:10:02.14  あの銃をずっと握りしめることを意識していました。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 06:10–06:20

[06:10](#t0610) · [06:11](#t0611) · [06:12](#t0612) · [06:13](#t0613) · [06:14](#t0614) · [06:15](#t0615) · [06:16](#t0616) · [06:17](#t0617) · [06:18](#t0618) · [06:19](#t0619)

#### T06:10

```text
C6540  06:10:02.78–06:10:05.34  わー、それは素晴らしい心構えですね。
H7093  06:10:02.99–06:10:03.07  ま
H7094  06:10:03.15–06:10:05.15  あ、それは素晴らしい心構えですね。
C6541  06:10:05.74–06:10:09.02  結果的にちょっと余裕が出てきたあたりで投げてみたんですが、
H7095  06:10:05.74–06:10:09.90  ま、結果的にちょっと余裕が出てきたあたりで投げてみたんですけど、
C6542  06:10:10.22–06:10:14.62  真下に引っかかって真下に落ちたんで、もう投げることはないです。
H7096  06:10:10.22–06:10:13.26  あの、真下に今引っかかって真下に落ちたんで、
H7097  06:10:13.26–06:10:14.70  もう投げることはないです
C6543  06:10:16.46–06:10:17.26  次に行きたいですね。
C6544  06:10:17.82–06:10:18.06  はい。
C6545  06:10:18.22–06:10:20.70  次はどこなんだろう?
C6546  06:10:21.10–06:10:25.26  今みんな集まんなそうだから、ペツピーに電話しとこう。
H7098  06:10:21.66–06:10:26.22  みんな集まんなそうだから、ペチピーに電話しとこういるかな
C6547  06:10:25.50–06:10:25.98  いるかな?
C6548  06:10:29.02–06:10:29.74  わかんねえな。
H7099  06:10:29.26–06:10:29.90  わかんねえな
C6549  06:10:31.58–06:10:32.46  いないのよね。
H7100  06:10:31.74–06:10:36.62  いないのよね、本当に、もしかして大金してんのかな?
C6550  06:10:34.30–06:10:36.38  これ本当に、もしかしたら退勤してんのかな?
C6551  06:10:36.87–06:10:38.86  退勤じゃなくて、普通いないのかな?
H7101  06:10:37.13–06:10:39.53  たい、平均じゃなくて、普通にいないのかな。
C6552  06:10:39.84–06:10:43.76  もう着信履歴は誰が誰なのかマジでわからないんだけど。
H7102  06:10:40.01–06:10:44.49  もう着信履歴は誰が誰なのかマジで分からないんだけど、
C6553  06:10:44.72–06:10:45.04  これ。
H7103  06:10:44.97–06:10:45.61  これ?
C6554  06:10:48.88–06:10:49.68  マジでわからん。
H7104  06:10:49.13–06:10:50.33  マジでわからん。
C6555  06:10:55.92–06:10:57.44  すごい、もう落ちちゃったかもね。
H7105  06:10:56.09–06:10:58.01  確かにもう落ちちゃったかもね。
C6556  06:10:59.44–06:11:00.80  まあ、次インしてるの。
H7106  06:10:59.85–06:11:01.05  次いい視線の
```

#### T06:11

```text
C6557  06:11:01.36–06:11:01.76  はい。
C6558  06:11:01.76–06:11:02.88  見つけた時に。
H7107  06:11:02.73–06:11:04.65  どこで3人やったんですか、逆に。
C6559  06:11:02.88–06:11:04.48  三人やったんですか、逆に。
C6560  06:11:04.88–06:11:06.48  ヘリ、ヘリってやったってこと。
H7108  06:11:05.05–06:11:06.65  ヘリヘリってやったってこと?
C6561  06:11:06.80–06:11:10.72  本当に、あの、喋ること自体恐れ多いんですけど。
H7109  06:11:07.13–06:11:07.77  本当に、あの
H7110  06:11:08.51–06:11:13.31  喋ること自体恐れ多いんですけど、すごい罪を感じすぎてる。
C6562  06:11:11.12–06:11:12.80  すごい罪を感じすぎてる。
C6563  06:11:13.16–06:11:19.64  照明照明入り口の前で詰まってる警察官を23名ほど倒させていただきましたおすごい
H7111  06:11:13.47–06:11:16.91  照明、署名入り口の前で詰まってる警察官を、
H7112  06:11:16.91–06:11:18.99  ま、2、3名ほど倒させていただきました。
H7113  06:11:19.07–06:11:20.11  おお、すごい。
C6564  06:11:20.68–06:11:21.80  それを聞いたらまあ
H7114  06:11:20.99–06:11:24.27  それを聞いたら、まあ、助かったる、助かってるな、
C6565  06:11:23.40–06:11:25.40  助かってるなうちらありがとうだな
H7115  06:11:24.27–06:11:25.87  うちらありがとうだな。
C6566  06:11:26.12–06:11:32.52  だがしかしだがしかしそこを見ようとしてる段階でもビビってはおったんですけど
H7116  06:11:26.19–06:11:32.35  だがしかし、だがしかし、そこを見ようとしてる段階でもうビビってはおったんですけど
C6567  06:11:33.00–06:11:36.92  おったんですけどおったんですけど大変申し訳ないんですが、
H7117  06:11:35.47–06:11:36.83  大変申し訳ないんですが。
C6568  06:11:37.16–06:11:38.20  あの落ちてしまいました
H7118  06:11:37.45–06:11:38.89  あの、落ちてしまいました。
C6569  06:11:39.24–06:11:41.56  まあ落ちたとこぐらいか悪いとこは
H7119  06:11:39.53–06:11:41.69  まあ、落ちたとこぐらいか、悪いとこは
C6570  06:11:42.12–06:11:49.08  本当にそうでございますでもただ落ちたのか先頭で落ちたのか分けきたいですね。
H7120  06:11:42.41–06:11:46.41  本当にそうでございますねえでも、ただ落ちたのか、
H7121  06:11:46.41–06:11:47.77  戦闘で落ちたのか
H7122  06:11:48.41–06:11:49.29  は聞きたいですね。
C6571  06:11:49.32–06:11:50.76  戦闘ではないですね。
H7123  06:11:49.37–06:11:51.21  ま、戦闘ではないですね。
C6572  06:11:51.16–06:11:52.04  ただ落ちた。
H7124  06:11:51.37–06:11:52.25  ただ落ちた。
C6573  06:11:52.12–06:11:54.60  ただ落ちただけの人物でございます。
H7125  06:11:52.33–06:11:54.65  ただ落ちただけのただ落ち着いて
C6574  06:11:54.60–06:11:56.36  打たれて焦って落ちたとかでもない。
H7126  06:11:55.37–06:12:00.41  焦って落ちたとそんなことないです、もう道路に警察いないかなっていうのを、
C6575  06:11:56.44–06:11:57.16  そんなことないです。
C6576  06:11:57.24–06:12:00.12  もう道路に警察いないかなっていうのを、
```

#### T06:12

```text
H7127  06:12:00.41–06:12:03.69  あの、打たれたら嫌だから、走りながら確認しようとしたところ、
C6577  06:12:00.44–06:12:03.88  あの打たれたら嫌だから走りながら確認しようとしたところ落ちました。
H7128  06:12:03.69–06:12:04.65  落ちました。
C6578  06:12:05.96–06:12:06.44  なるほどね。
H7129  06:12:06.09–06:12:06.49  なるほどね。
C6579  06:12:06.44–06:12:08.04  正面入り口側に落ちたってこと。
H7130  06:12:06.65–06:12:08.25  正面入り口側に落ちたってこと?
C6580  06:12:08.52–06:12:09.32  そうでございます。
H7131  06:12:08.84–06:12:09.64  そうでございます。
C6581  06:12:09.56–06:12:11.24  僕ちなみに僕なんか見た気がします。
H7132  06:12:09.72–06:12:12.36  僕、ちなみに僕なんか見た気がします、こいつが落ちてるね
C6582  06:12:11.24–06:12:11.56  こいつ。
C6583  06:12:11.56–06:12:12.04  うるさいね。
C6584  06:12:13.96–06:12:19.48  あとはあの本当に言い訳一つしとくと、あの対面側の屋上に警察いたんで。
H7133  06:12:14.12–06:12:16.84  あとは、あの、本当に言い訳一つしとくと、
H7134  06:12:16.84–06:12:22.68  あの、対面側の屋上に警察いたんで、それに打たれると嫌だなと思いながら走ってたら、
C6585  06:12:19.76–06:12:22.32  それに打たれると嫌だなと思いながら走ってたら、
C6586  06:12:22.40–06:12:23.28  本当に落ちちゃいました。
H7135  06:12:22.68–06:12:23.80  本当に落ちちゃいました。
C6587  06:12:23.92–06:12:26.00  その対面はどこですか?
H7136  06:12:24.12–06:12:25.40  その対面はどこですか?
H7137  06:12:25.48–06:12:25.96  どこですか?
C6588  06:12:26.16–06:12:27.36  対面というか、あそこですね。
H7138  06:12:26.36–06:12:27.48  対面というか、あそこですね
C6589  06:12:28.24–06:12:28.72  24?
H7139  06:12:28.36–06:12:31.96  24、24から24ああにそう下確認する時、
C6590  06:12:28.72–06:12:29.20  24かな?
C6591  06:12:29.20–06:12:29.68  24。
C6592  06:12:29.84–06:12:31.13  ああ、24。
C6593  06:12:31.13–06:12:32.88  下確認するとき、絶対車線通っちゃうんだよ、
H7140  06:12:31.96–06:12:33.72  絶対車線通っちゃうんだよ、そこ。
C6594  06:12:32.88–06:12:33.12  そこ。
C6595  06:12:33.60–06:12:34.00  はいはい。
C6596  06:12:34.09–06:12:34.32  いや、
H7141  06:12:34.12–06:12:34.44  いや、そう
H7142  06:12:35.96–06:12:38.52  止まりたくなかったんだよな、そういう時は例えば
C6597  06:12:36.96–06:12:40.56  そういうときは、例えば、じゃあ、クラウン側に、
H7143  06:12:39.28–06:12:41.36  じゃあクラウン側に、え、じゃに、
C6598  06:12:40.72–06:12:44.24  じゃあ、24の車線をちょっと通してみたいに言えばいいじゃないですか。
H7144  06:12:41.36–06:12:44.64  2424の車線ちょっと通してみたり言えばいいじゃないですか。
C6599  06:12:44.48–06:12:45.28  さようでございます。
H7145  06:12:44.72–06:12:45.36  さようでございます。
C6600  06:12:45.44–06:12:46.16  マジです、来た。
H7146  06:12:45.44–06:12:48.64  これマジです来た2を守ってたのはどなたですか?
C6601  06:12:46.48–06:12:48.64  24守ってたのはどなたですか?
C6602  06:12:48.80–06:12:49.84  24は、えっと、
H7147  06:12:48.96–06:12:51.20  24は、えっと、俺、俺
C6603  06:12:50.88–06:12:55.38  俺も打てるし、23も打てるし、クラウンも打てるし、
H7148  06:12:51.20–06:12:55.60  も打てるし、ま、一応2、3も打てるし、クラウンも打てるし、
C6604  06:12:55.38–06:12:56.82  クラウン下も打てるね、別に。
H7149  06:12:55.60–06:12:57.04  クラウン下も打てんね別に
C6605  06:12:57.22–06:12:58.02  最後でございます。
H7150  06:12:57.76–06:12:58.00  ございます。
C6606  06:12:58.02–06:13:02.26  だから誰かにその車線通してもらって、その間打ちたいって言ってくれたら、
H7151  06:12:58.16–06:13:02.40  だから、誰かにその車線通してもらって、その間打ちたいって言ってくれたら、
```

#### T06:13

```text
C6607  06:13:02.26–06:13:03.70  もう全然やれるのに。
H7152  06:13:02.40–06:13:05.68  もう全然やれるのに、なんか見てくださいよ、
C6608  06:13:04.34–06:13:06.26  なんか見てください、俺、ラメチこれ。
H7153  06:13:05.84–06:13:06.56  ラミチこれ。
C6609  06:13:06.98–06:13:10.34  俺がかっこつけようって、俺が全部やろうって思っちゃった。
H7154  06:13:07.27–06:13:10.47  俺がかっこつけようって、俺が全部やろうって思っちゃった。
C6610  06:13:10.66–06:13:13.94  僕レベルなら落ちないとか思ってたわけではないんですけど。
H7155  06:13:10.71–06:13:14.47  僕オフレベルなら落ちないとか思ってたわけではないんですけど。
C6611  06:13:18.74–06:13:21.62  僕とクソキャラコンで落ちさせていただきました。
H7156  06:13:18.87–06:13:21.75  僕とクソキャラコンで落ちさせていただきました
C6612  06:13:22.10–06:13:24.10  では、うちらのこともっと信じてよ。
H7157  06:13:22.15–06:13:25.75  ではうちらのこともっと信じてよきちんと味方を、
C6613  06:13:24.10–06:13:28.58  ね、きちんと味方を、その頼るという行為はできそうでしょうか。
H7158  06:13:25.75–06:13:29.03  その頼るという行為はできそうでしょうか?
C6614  06:13:29.40–06:13:30.28  さようでございます。
H7159  06:13:29.51–06:13:30.71  さようでございます。
C6615  06:13:30.84–06:13:33.00  さようでございます。
H7160  06:13:31.19–06:13:32.23  さようでございます
C6616  06:13:33.80–06:13:35.88  Q&Aがあんまり成り立ってない。
H7161  06:13:34.63–06:13:36.15  &aがあんまり成り立ってない。
C6617  06:13:36.76–06:13:37.96  意味がわかんないんだけどね。
H7162  06:13:36.98–06:13:38.50  意味がわかんないんだけどね、
C6618  06:13:38.92–06:13:39.48  日本語は。
H7163  06:13:39.14–06:13:39.86  日本語が
C6619  06:13:40.76–06:13:41.16  全然。
H7164  06:13:40.98–06:13:41.38  全然
C6620  06:13:41.80–06:13:43.32  日本語とかも教えるで。
H7165  06:13:42.02–06:13:43.86  日本語とかも教えるで。
H7166  06:13:43.94–06:13:44.82  あ、いいんですか?
C6621  06:13:43.95–06:13:44.44  あら。
C6622  06:13:45.00–06:13:45.40  それはもう。
H7167  06:13:45.06–06:13:46.26  それは全然教えるで。
C6623  06:13:45.40–06:13:46.12  全然教えるで。
C6624  06:13:46.36–06:13:48.20  言われた通りにやらせていただきます。
H7168  06:13:46.50–06:13:48.74  言われた通りにやらせていただきます、本当に。
C6625  06:13:48.20–06:13:48.52  本当に。
C6626  06:13:48.60–06:13:49.72  英語知らない人じゃん。
H7169  06:13:48.82–06:13:50.34  英語知らない人じゃん。
C6627  06:13:51.96–06:13:53.32  無理すんな、本当に。
H7170  06:13:52.10–06:13:53.46  無理すんな、本当に。
C6628  06:13:53.96–06:13:55.16  いや、もう、本当にもう。
H7171  06:13:54.10–06:13:56.74  いや、もう本当にもうまたやります。
C6629  06:13:55.88–06:13:56.52  またやります。
C6630  06:13:56.84–06:13:57.32  戻ります。
H7172  06:13:56.98–06:13:57.30  戻ります
C6631  06:13:59.80–06:14:00.76  表を上げよ。
```

#### T06:14

```text
H7173  06:14:00.02–06:14:01.38  表をあげよ。
C6632  06:14:02.24–06:14:02.56  いいえ。
H7174  06:14:02.34–06:14:03.14  いいえ、
C6633  06:14:04.80–06:14:05.12  いいえ。
H7175  06:14:04.98–06:14:06.66  いいえ、あげる顔がありません。
C6634  06:14:05.60–06:14:06.56  あげる顔がありません。
C6635  06:14:08.40–06:14:09.12  そんなに?
H7176  06:14:08.85–06:14:09.73  そんなに?
C6636  06:14:11.36–06:14:14.08  まあでも、まあね、2、3キルしてるから、
H7177  06:14:11.49–06:14:14.29  まあ、でも、まあね、23キルしてるから、
C6637  06:14:14.08–06:14:16.24  まあ中盤から後半にかけて落ちた感じだと思う。
H7178  06:14:14.29–06:14:16.61  ま、中盤から後半にかけて落ちた感じだと思う。
C6638  06:14:16.64–06:14:18.79  でももう序盤に落ちてたらやめてたゲーム。
H7179  06:14:16.77–06:14:19.01  でも、もう序盤に落ちてたらやめですね、ゲーム、
C6639  06:14:18.88–06:14:19.60  おぉ。
H7180  06:14:19.01–06:14:19.41  一旦。
C6640  06:14:20.40–06:14:22.32  落ちてたらね、危ない。
H7181  06:14:20.53–06:14:22.37  落ちてたらね、危ない
C6641  06:14:24.08–06:14:24.88  本気でやばかった。
H7182  06:14:24.13–06:14:25.33  本気でやばかった。
C6642  06:14:25.12–06:14:28.56  屋上の人たちが頑張ってくれてたからでかいんだよ。
H7183  06:14:25.49–06:14:28.77  屋上の人たちが頑張ってくれてたからでかいんだよ。
C6643  06:14:29.12–06:14:29.44  そうよ。
H7184  06:14:29.25–06:14:29.57  そうよ。
C6644  06:14:29.44–06:14:35.44  まあでも、よかったよね、この成功できていっぱい生存で。
H7185  06:14:29.65–06:14:32.93  まあでも、なんだよかったよね、この
H7186  06:14:33.73–06:14:35.89  成功できて、いっぱい生存で。
C6645  06:14:36.42–06:14:40.82  渋原にいい報告が持って帰れる確かにっていうか渋原いたや
H7187  06:14:36.66–06:14:38.90  いや、渋原に報告が持って帰れる。
H7188  06:14:38.98–06:14:40.98  確かに確かにていうか、しばらくいたやん
C6646  06:14:41.94–06:14:43.30  ん今いた心にいた
H7189  06:14:42.34–06:14:46.18  いた心にいたいっぱいめっちゃいっぱいいた。
C6647  06:14:44.58–06:14:45.70  めっちゃいっぱいいた
C6648  06:14:47.22–06:14:47.70  あれみたいか
H7190  06:14:47.38–06:14:47.94  あれみたい
C6649  06:14:49.38–06:14:52.10  かしだハウルのこれすごくね
H7191  06:14:49.54–06:14:50.26  かかしだ
H7192  06:14:50.90–06:14:51.38  ハウルの。
H7193  06:14:51.46–06:14:52.58  これすごくね?
C6650  06:14:52.98–06:14:58.66  ハウルのかかしめちゃくちゃ腕力やばいやんかぶねかぶかぶそうえ
H7194  06:14:53.22–06:14:54.58  ハウルのかかし。
H7195  06:14:55.54–06:14:56.90  めちゃくちゃ腕力やばいやん。
H7196  06:14:56.98–06:14:57.94  カブね、カブ。
H7197  06:14:58.02–06:14:58.74  カブ、そう
```

#### T06:15

```text
C6651  06:15:01.06–06:15:01.46  えやろ
H7198  06:15:01.30–06:15:01.70  やろ
C6652  06:15:03.86–06:15:05.46  トラちゃんトラちゃん起きて
H7199  06:15:04.18–06:15:05.78  とらちゃん、トラちゃん起きて。
C6653  06:15:06.86–06:15:08.62  今日もね、寝ちゃったの?
H7200  06:15:06.99–06:15:07.63  今日もね、
C6654  06:15:09.34–06:15:09.82  今日
H7201  06:15:09.55–06:15:10.03  拒否された
H7202  06:15:10.99–06:15:12.67  お願い、1回1回声かけてみて。
C6655  06:15:12.86–06:15:14.22  はね、寝ちゃったの?
H7203  06:15:12.91–06:15:14.43  今日はね、寝ちゃって落ちたの?
C6656  06:15:16.38–06:15:16.78  お願い。
C6657  06:15:18.22–06:15:19.58  なんでマラソンしてんだよ。
H7204  06:15:18.27–06:15:20.59  なんでマナさんにしてんだよあ、そうそうそう
C6658  06:15:20.14–06:15:20.78  あ、すみません、すみません。
C6659  06:15:21.34–06:15:21.50  あ、
C6660  06:15:22.62–06:15:23.18  優しい。
H7205  06:15:23.63–06:15:23.95  だよ
H7206  06:15:25.39–06:15:27.07  なみんなにはバレないように
C6661  06:15:25.50–06:15:28.86  みんなにはバレないようにしゃべってるの?
H7207  06:15:27.95–06:15:30.59  聞こえてるよ聞こえてるよ、余裕で。
C6662  06:15:28.86–06:15:29.98  聞こえてるよ、余裕
C6663  06:15:31.34–06:15:31.50  で。
C6664  06:15:31.50–06:15:34.29  トラちゃんってさ、ごめん、打っても判定あんの?
H7208  06:15:31.71–06:15:34.75  トラちゃんってさ、ごめん、言っても判定あんのこれ。
C6665  06:15:34.38–06:15:34.46  これ。
C6666  06:15:35.74–06:15:37.02  やめて、その判定ないから、たぶん。
H7209  06:15:35.90–06:15:37.34  やめて、その判定ないから、多分。
C6667  06:15:37.34–06:15:38.06  一回打ってみるね。
H7210  06:15:37.42–06:15:39.02  1回打ってみるね、それで言うと
C6668  06:15:38.06–06:15:38.62  それで言うと。
C6669  06:15:39.50–06:15:40.62  なんか痛そう、痛そう。
H7211  06:15:39.90–06:15:40.22  いたそう
C6670  06:15:40.94–06:15:41.82  チャーシュー打ってたけど。
H7212  06:15:41.10–06:15:43.02  チャーシューってたけど、可哀想かわいそう
C6671  06:15:41.82–06:15:42.94  かわいそう、かわいそう。
C6672  06:15:43.58–06:15:44.14  大丈夫だった。
H7213  06:15:43.66–06:15:47.18  大丈夫このゲームってさ、そのでかいマスクとかつけると、
C6673  06:15:44.14–06:15:48.38  このゲームってさ、でかいマスクとかつけるとヘッドショット判定でかくなるのかな?
H7214  06:15:47.26–06:15:49.02  ヘッドショット判定でかくなるのかな?
C6674  06:15:49.18–06:15:51.58  いや、プリッツさんの天井、ヘッショじゃないっしょ、
H7215  06:15:49.18–06:15:51.66  いや、マリッツさんの天井一緒じゃないでしょ、
C6675  06:15:51.58–06:15:51.66  これ。
H7216  06:15:51.66–06:15:52.14  これ。
C6676  06:15:52.06–06:15:52.38  うん。
H7217  06:15:52.22–06:15:54.62  うん、確かにさすがにね。
C6677  06:15:52.78–06:15:54.06  あ、もう確かに、さすがにね。
C6678  06:15:54.54–06:15:54.94  ここね。
C6679  06:15:54.94–06:15:57.82  おぉ、分かりづらくしてる、どこが顔か。
H7218  06:15:56.22–06:15:57.10  分かりづらくしてる。
H7219  06:15:57.18–06:15:58.46  どこが買うか。
C6680  06:15:58.62–06:15:59.02  ああ。
H7220  06:15:58.78–06:15:59.02  ああ
C6681  06:15:59.66–06:16:00.94  頂点狙う可能性あるってこと?
H7221  06:15:59.82–06:16:01.34  頂点狙う可能性あるってこと?
```

#### T06:16

```text
C6682  06:16:01.50–06:16:02.22  そうそうそう。
H7222  06:16:01.66–06:16:02.62  そうそうそう。
C6683  06:16:02.38–06:16:03.34  ああ、まあまあまあ。
H7223  06:16:03.26–06:16:04.46  ニルさんスタイル。
C6684  06:16:05.34–06:16:05.82  なるほどね。
H7224  06:16:05.42–06:16:05.98  なるほどね。
C6685  06:16:07.42–06:16:08.78  確かに、かぼちゃに刺さないと。
H7225  06:16:07.71–06:16:09.07  確かにかぼちゃいますかね
C6686  06:16:10.12–06:16:10.36  あれ?
H7226  06:16:10.27–06:16:11.39  あれは?
C6687  06:16:10.36–06:16:10.92  タイヤは?
C6688  06:16:11.32–06:16:11.80  ボス?
H7227  06:16:11.55–06:16:12.35  ボス?
C6689  06:16:12.84–06:16:13.48  ボス?
H7228  06:16:12.99–06:16:13.55  ボス
C6690  06:16:16.92–06:16:18.76  ああ、あれかな?
H7229  06:16:17.07–06:16:17.31  ああ
H7230  06:16:18.11–06:16:21.23  れ、あれかな、なんかラッターさんに鉱石とか
C6691  06:16:18.92–06:16:22.28  なんかラッターさんに鉱石とかそうかもね。
H7231  06:16:21.95–06:16:25.79  もあるっていうのを、なんかすごい激安で売ってもらえるみたいなので、
C6692  06:16:22.44–06:16:25.56  っていうのをなんかすごい激安で売ってもらえるみたいなので、
C6693  06:16:25.56–06:16:27.08  それで今買いに行ってくれてるのかもね。
H7232  06:16:25.79–06:16:27.23  それで今買いに行ってくれてるのかもね
C6694  06:16:28.20–06:16:28.76  ボスは。
H7233  06:16:28.35–06:16:29.31  ボスは。
C6695  06:16:29.56–06:16:31.08  で、裏目は本当にわからん。
H7234  06:16:29.63–06:16:31.31  で、裏面は本当に分からん。
C6696  06:16:31.32–06:16:33.32  あ、なんかね、あのメカニック行くってさ。
H7235  06:16:31.39–06:16:33.55  あ、なんかね、あのメカニック行くってさ。
C6697  06:16:33.40–06:16:34.12  ああ、なるほど。
H7236  06:16:33.63–06:16:34.67  ああ、なるほど。
C6698  06:16:39.32–06:16:39.88  いやー。
H7237  06:16:39.66–06:16:39.82  いや
H7238  06:16:40.86–06:16:41.90  えかのは
C6699  06:16:40.96–06:16:43.36  かなかなはどんな感じだった?
H7239  06:16:42.62–06:16:44.14  ど、どんな感じだった?
C6700  06:16:45.28–06:16:46.72  かなかなんとこはどんな感じだった?
H7240  06:16:45.34–06:16:47.18  カナカのとこはどんな感じだった?
C6701  06:16:46.96–06:16:49.60  いやまあ僕が説明しても理解できるか分かんないな。
H7241  06:16:47.66–06:16:49.74  僕が説明しても理解できるかわかんないな
H7242  06:16:51.02–06:16:53.42  んでそんなこと言うのできるかもしんないじゃん。
C6702  06:16:51.04–06:16:53.20  そんなこと言うのできるかもしんないじゃん。
C6703  06:16:53.20–06:16:55.44  ちょっともうちょっと多すぎてね、小手先のことが。
H7243  06:16:53.50–06:16:56.14  ちょっともうちょっと多すぎてね、小手先のことが。
C6704  06:16:56.16–06:16:57.20  小手先のことが?
H7244  06:16:56.30–06:16:57.66  小手先のことが。
H7245  06:16:57.74–06:16:59.74  うんアドリブ系が多かったってこと?
C6705  06:16:58.24–06:16:59.60  アドリブ系が多かったってこと?
C6706  06:16:59.60–06:17:01.52  アドリブ系多いんだけど基本的に。
H7246  06:16:59.82–06:17:01.74  アドリブ系多いんだけど基本的に。
```

#### T06:17

```text
C6707  06:17:01.68–06:17:02.64  はいはいはいはい。
H7247  06:17:01.90–06:17:02.62  はいはいはいはいはい
C6708  06:17:03.68–06:17:08.40  けど、基本的にまあ中に入って、え、パシだよね、
H7248  06:17:03.74–06:17:03.90  けど
H7249  06:17:04.54–06:17:05.90  うん基本的にまあ
H7250  06:17:06.84–06:17:07.40  中に入
H7251  06:17:08.12–06:17:09.16  パシだよね、これ。
C6709  06:17:08.40–06:17:08.64  これ。
C6710  06:17:08.96–06:17:09.76  パシ。
H7252  06:17:09.24–06:17:14.84  パシパシだよね中に入って、まあ、予定通り金持ちやるじゃんで
C6711  06:17:09.92–06:17:10.48  パシだよね。
C6712  06:17:12.92–06:17:18.60  あの予定どおり金持ちやるじゃんで思ってるも正面アクション耐えてたから
H7253  06:17:15.56–06:17:19.40  思ったよりも正面アクション帰ったから、うん、
C6713  06:17:19.48–06:17:23.80  ギミック手伝おうと思ってレーザーのとこで遊んでたのギミックやって遊んでたのね一旦ね
H7254  06:17:19.48–06:17:22.20  あの、ギミック手伝おうと思ってレーザーのとこで遊んでたの、
H7255  06:17:22.20–06:17:23.40  ギミック遊んでたのね
C6714  06:17:24.76–06:17:29.80  そしたらで奥にもギミックあるから先やっていいよって気付いたら金井さんが金持ちやって
H7256  06:17:24.92–06:17:28.52  したら、で、僕にもギミックから先やっていいよって、
H7257  06:17:28.52–06:17:31.56  気づいたら金井さんが金持ちやってって、中で突然の告白
C6715  06:17:29.80–06:17:31.48  って中で突然の告白確か
C6716  06:17:32.76–06:17:36.12  に確かに急に変わったよね突然のね
H7258  06:17:34.12–06:17:35.40  急に変わったよね。
H7259  06:17:35.48–06:17:36.60  突然のね。
C6717  06:17:37.88–06:17:42.76  で中で全部渡されてでまあ右右曲折あり正面出てきて
H7260  06:17:38.12–06:17:43.24  で、なんか全部渡されて、で、まあ、紆余曲折ありそう正面でてきて、
H7261  06:17:43.56–06:17:49.96  で、どっちから出ようってなった時に、その時から24が取られるみたいなぐらいのタイプで、
C6718  06:17:43.62–06:17:45.62  どっちから出ようってなった時に
C6719  06:17:45.94–06:17:51.70  そんどこら辺かな24が取られるみたいなぐらいのタイミングでいったん正面に来て、
H7262  06:17:50.36–06:17:52.12  一旦正面に来て、
C6720  06:17:52.50–06:17:54.42  どっちから出るか分かんないけど、
H7263  06:17:52.76–06:17:57.00  どっちから出るかわかんないけど、正面を1台1枚貼られてるけど、
C6721  06:17:54.42–06:17:59.22  正面を1枚貼られてるけど24はめっちゃいるよみたいな南からの報告があって、
H7264  06:17:57.00–06:17:58.20  24はめっちゃいるよみたいな稲
H7265  06:17:58.92–06:18:02.04  があって、そこでまず、あの、正面でを決意
C6722  06:17:59.70–06:18:01.70  そこでまず、あの正面出を決意
```

#### T06:18

```text
C6723  06:18:03.22–06:18:07.30  で早に弾を一発をこうやって、
H7266  06:18:03.32–06:18:05.64  で、早に弾を
H7267  06:18:06.40–06:18:10.40  一発をこうやって、あの、こうやって、
C6724  06:18:08.34–06:18:09.86  あの、こうやって
C6725  06:18:10.90–06:18:15.52  ああはいはいはいはいめっちゃ渡してるモーションを出したってことだね。
H7268  06:18:11.04–06:18:11.92  ああ、はいはいはい
H7269  06:18:12.72–06:18:13.68  めっちゃ渡してる
H7270  06:18:14.64–06:18:15.60  モーションを出したってことだね。
C6726  06:18:15.52–06:18:16.64  一発はババババって渡して。
H7271  06:18:15.68–06:18:16.80  一発をババババって渡して
C6727  06:18:16.64–06:18:17.84  一発ずつ渡してね。
C6728  06:18:18.56–06:18:21.44  でやって、タヤを地下の隠し通路あるじゃん。
H7272  06:18:18.80–06:18:21.68  やって、パヤをその地下の隠し通路あるじゃん。
C6729  06:18:21.60–06:18:23.12  そこにバイクで向かわせて。
H7273  06:18:21.76–06:18:23.52  そこにバイクで向かわせて。
C6730  06:18:23.52–06:18:24.08  はいはいはい。
H7274  06:18:23.60–06:18:24.08  はいはいはいはい
C6731  06:18:25.68–06:18:26.48  で、その間に。
H7275  06:18:25.68–06:18:28.16  で、その間にだからあんな24にヘリいたんだ。
C6732  06:18:26.48–06:18:27.92  だからあんな24に減りたんだ。
C6733  06:18:28.08–06:18:30.88  あ、そう、正面に、あのラムジに
H7276  06:18:28.24–06:18:32.88  あ、そう、しょう、正面にあのラムジにホワイトクリアホワイトで見てもらって、
C6734  06:18:31.12–06:18:34.48  クリアホワイトで見てもらって1台しかいないっていうのを聞いて、
H7277  06:18:32.88–06:18:35.52  1台しかいないっていうのを聞いて、グレで殺して。
C6735  06:18:34.48–06:18:38.88  グレで殺して、トラックどかして、正面からバイクでビャッて出た。
H7278  06:18:36.18–06:18:39.30  うん、トラックどかして、正面からバイクでビュって出た、
C6736  06:18:39.04–06:18:40.16  そのタヤが出る前に。
H7279  06:18:39.30–06:18:40.58  そのタイが出る前に。
C6737  06:18:40.72–06:18:41.76  なるほどね。
H7280  06:18:40.90–06:18:41.54  なるほどね
C6738  06:18:42.08–06:18:43.36  完璧なプランじゃないですか。
H7281  06:18:42.34–06:18:43.70  完璧なプランじゃないですか
C6739  06:18:47.24–06:18:51.80  トラックさどかさなすぎてさむずくね逆に
H7282  06:18:47.30–06:18:47.54  なんか
H7283  06:18:48.34–06:18:52.42  トラックさどかさなすぎてさ、むずくね、逆に。
C6740  06:18:52.84–06:18:53.72  あれ何なの?
C6741  06:18:54.20–06:18:58.20  あれ中からねグレー1本でどかせられるからパラゴンもグレー1個でどかす
H7284  06:18:54.34–06:18:56.74  あれ中からね、グレ1本でどかせられるから、
H7285  06:18:56.74–06:18:58.58  そうパラゴンもグレイク動かすそうなんだ
C6742  06:18:58.52–06:19:01.32  んだよトラックもグレー1個でどかすんだよちょっとむずい
H7286  06:18:58.98–06:19:01.46  トラックもグレイクどかすんだよちょちょっとむずい
```

#### T06:19

```text
C6743  06:19:02.52–06:19:06.20  あれ何であの向きかっていうとエンジンタンクが手前側に来るようにしてて
H7287  06:19:02.58–06:19:06.26  あれなんであの向きかっていうと、エンジンタンクが手前側に来るようにしてて。
C6744  06:19:06.52–06:19:12.52  あっ言ってたわ言ってた爆破した時にエンジンタンクが近いと簡単に爆破できるし
H7288  06:19:06.74–06:19:07.70  あ、言ってたわ。
H7289  06:19:08.02–06:19:08.90  言ってた。
H7290  06:19:09.06–06:19:12.82  爆破した時にエンジンタンクが近いと簡単に爆破できるし、
C6745  06:19:12.68–06:19:15.40  なおかつ奥に飛ばして縦にできるの横になったりとか
H7291  06:19:12.82–06:19:15.30  なおかつ奥に飛ばして、こう、縦にできるの横になってる
C6746  06:19:17.24–06:19:20.78  ねトラックも一緒で、あのグレーを手前に落とすと、
H7292  06:19:17.78–06:19:23.62  トラックも一緒で、あの、グレーを手前に落とすと奥に向かって爆風が飛んでくから、
C6747  06:19:21.18–06:19:23.18  奥に向かって爆風が飛んでいくから。
C6748  06:19:23.58–06:19:25.34  その傾きが奥に一回で行くじゃん。
H7293  06:19:23.62–06:19:25.86  その傾きが奥に1回行くじゃん。
C6749  06:19:25.82–06:19:28.70  その後トラック自身の爆破でもう一回同じ方向にドンって行くのよ。
H7294  06:19:25.94–06:19:28.90  その後トラック自身の爆破でもう1回同じ方向にドンって行くのよ。
C6750  06:19:28.86–06:19:30.62  まあ確かに確かに二段階爆破する。
H7295  06:19:28.98–06:19:29.70  あ、確かに確
H7296  06:19:29.70–06:19:34.18  かに2段階爆発するそうそうグレの爆破とトラック自体の爆破でどんどん。
C6751  06:19:30.62–06:19:31.26  そうそうそう。
C6752  06:19:31.26–06:19:33.98  グレーの爆破とトラック自体の爆破でドンドン。
C6753  06:19:33.98–06:19:36.06  あ、虎杖雄二みたいな感じね。
H7297  06:19:34.26–06:19:36.26  あ、虎杖悠仁みたいな感じね。
C6754  06:19:36.22–06:19:36.78  そうそうそう。
H7298  06:19:36.34–06:19:37.30  そうそうそう。
C6755  06:19:37.82–06:19:38.54  遅れてくるね。
H7299  06:19:38.15–06:19:41.51  遅れてくるんだよね、重量が確かに経験ね。
C6756  06:19:39.02–06:19:39.26  重力。
C6757  06:19:39.26–06:19:39.66  確かに。
C6758  06:19:39.98–06:19:40.94  経営権ね。
C6759  06:19:41.34–06:19:41.66  うん。
C6760  06:19:41.66–06:19:41.82  へえ。
H7300  06:19:41.83–06:19:42.23  へえ
C6761  06:19:42.70–06:19:44.06  あそこで国戦決めて。
H7301  06:19:42.87–06:19:46.23  あそこで国選決めて、でもう2人はその正直、
C6762  06:19:44.46–06:19:49.02  でもう二人はその正直もう僕の安全確保だけだから歩いて持ってて出てって言って。
H7302  06:19:46.23–06:19:49.51  もう僕の安全確保だけだから、歩いて持ってて出てって言ってた
C6763  06:19:49.26–06:19:49.82  うん。
C6764  06:19:52.98–06:19:54.66  あれ最後グレで死んだのか?
H7303  06:19:53.03–06:19:54.71  あれ、最後グレで死んだのか
C6765  06:19:56.26–06:19:59.14  1人ずっとずっといたってことは多分グレだと思うよ
H7304  06:19:56.47–06:19:58.07  1人ずっとずっといたって。
H7305  06:19:58.39–06:19:59.35  多分グレだと思うよ。
C6766  06:19:59.38–06:20:05.14  あそこ張り付いてたらトラックの爆発よけられないと思うちょっとグレピン抜いたし中でうん
H7306  06:19:59.43–06:20:01.83  あそこ張り付いてたら、トラックの若蹴らないと思う。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 06:20–06:30

[06:20](#t0620) · [06:21](#t0621) · [06:22](#t0622) · [06:23](#t0623) · [06:24](#t0624) · [06:25](#t0625) · [06:26](#t0626) · [06:27](#t0627) · [06:28](#t0628) · [06:29](#t0629)

#### T06:20

```text
H7307  06:20:01.91–06:20:04.55  ちょっとグレーピン抜いたし、中で。
C6767  06:20:08.34–06:20:14.34  やっぱ正面マジ硬かったねでも何かおかげでマジ残ってる警察全然いなかったよ
H7308  06:20:08.65–06:20:09.45  ナイスだ。
H7309  06:20:09.53–06:20:10.97  正面マジ硬かったね。
H7310  06:20:11.05–06:20:14.81  ねでもなんかおかげでマジ残ってる警察全然いなかったよ。
C6768  06:20:14.58–06:20:19.70  マジでいなかった屋上はねやっぱ取れないと正面無理だからなんならうちが屋
H7311  06:20:14.89–06:20:16.33  マジでいなかった。
H7312  06:20:16.65–06:20:18.97  屋上がね、やっぱ取れないと正面無理だからけど。
H7313  06:20:19.05–06:20:20.65  なんならうちが屋上を辞
C6769  06:20:19.86–06:20:24.52  上をやめて徒歩ラークした時正面1人しかいなかったじゃんそうなんだ。
H7314  06:20:20.65–06:20:23.93  めて徒歩ラークした時、正面1人しかいなかったじゃん。
H7315  06:20:24.01–06:20:24.57  あ、そうなんだ。
H7316  06:20:24.73–06:20:25.13  玄関。
C6770  06:20:24.91–06:20:25.32  うん。
H7317  06:20:25.21–06:20:25.53  うん。
C6771  06:20:25.40–06:20:25.56  うん。
H7318  06:20:25.69–06:20:29.69  うんそう、2、4にね、もうたやのベイトは多分めっちゃ聞いてたよ。
C6772  06:20:26.52–06:20:29.48  そう、24にね、もうタヤのベイトが多分めっちゃ効いてたよね。
C6773  06:20:29.80–06:20:30.52  うんうんうん。
H7319  06:20:30.01–06:20:30.65  うんうんうん
C6774  06:20:32.12–06:20:35.48  え、その弾一発渡すの賢。
H7320  06:20:32.33–06:20:34.81  その弾1発渡すの賢。
C6775  06:20:35.48–06:20:35.80  ねえ。
C6776  06:20:36.28–06:20:36.92  すごい。
H7321  06:20:36.87–06:20:37.27  すごい。
C6777  06:20:37.16–06:20:38.28  思いついたわ、この途中で。
H7322  06:20:37.35–06:20:40.23  思いついたこの途中で、これ別班にしかできないんだよね、
C6778  06:20:38.44–06:20:40.20  これ別班にしかできないんだよね、これ。
C6779  06:20:40.20–06:20:40.52  ねえ。
H7323  06:20:40.23–06:20:40.55  これね。
C6780  06:20:40.60–06:20:40.92  すごいね。
H7324  06:20:40.79–06:20:41.19  すごいね
C6781  06:20:41.56–06:20:42.44  ノーマルで見る。
H7325  06:20:41.91–06:20:44.55  覚えてるよねタヤからブラックマネーをもらった時に、
C6782  06:20:42.44–06:20:44.36  タヤからブラックマネーをもらったときに、
C6783  06:20:44.36–06:20:46.04  どういうモーションされたかの回数を。
H7326  06:20:44.55–06:20:47.75  どういうモーションされたかの回数を別班だと。
C6784  06:20:46.60–06:20:47.16  別班だと。
C6785  06:20:47.80–06:20:49.24  日々別班が生まれてる。
H7327  06:20:48.07–06:20:49.27  日々別班が生まれてる。
C6786  06:20:49.24–06:20:50.84  一回見たものを忘れないからね、別班。
H7328  06:20:49.43–06:20:51.11  1回見たものを忘れないからね、別班
C6787  06:20:50.84–06:20:51.80  そう、中肉中で。
H7329  06:20:52.31–06:20:53.11  だよね確かに
C6788  06:20:52.60–06:20:53.00  確かに。
C6789  06:20:54.20–06:20:55.88  俺たちはそれを忘れねえからな。
H7330  06:20:54.39–06:20:56.07  俺たちはそれを忘れねえからな。
H7331  06:20:56.79–06:20:58.15  いいって今やんなくてプリント
```

#### T06:21

```text
C6790  06:21:01.26–06:21:02.14  なろうとしてる。
H7332  06:21:01.35–06:21:02.79  になろうとしてるなろうとして
C6791  06:21:03.50–06:21:06.14  正面突破されないのは、オフショーがマジ耐えた。
H7333  06:21:03.75–06:21:06.39  正面突破されないのは屋上がマジ耐えた。
C6792  06:21:07.50–06:21:08.54  ナイスだね。
H7334  06:21:07.52–06:21:08.64  うん、ナイスだね。
C6793  06:21:08.54–06:21:10.94  いや、もう本当に、僕が落下しなかったら、
H7335  06:21:08.72–06:21:12.16  いや、もう本当に僕が落下しなかったらもっとすごかった。
C6794  06:21:10.94–06:21:11.66  もっとすごかった。
C6795  06:21:12.54–06:21:15.26  でも、それ、あれじゃないですか、あの、タヤが。
H7336  06:21:12.72–06:21:15.68  でも、それあれじゃないですか、あの、たやが
C6796  06:21:16.62–06:21:19.34  いや、ごめんなさい、しょうもないこと言おうとしたんで。
H7337  06:21:18.32–06:21:19.52  しょうもないこと言おうとしたんで。
C6797  06:21:19.50–06:21:20.30  僕もしょうもない。
C6798  06:21:22.06–06:21:26.22  タヤがそれ、銃弾じゃなくて、本当にお金もらってるって思って、
H7338  06:21:22.16–06:21:24.24  たやがそれ銃弾じゃなくて、本当に
H7339  06:21:25.12–06:21:27.76  お金もらってるって思って逃げてると思って、
C6799  06:21:26.22–06:21:28.30  逃げてると思って、最後。
H7340  06:21:27.76–06:21:31.28  うん、最後、たやが帰ってきて、めっちゃキレて、
C6800  06:21:28.97–06:21:33.22  タヤが帰ってきてめっちゃ切れて私にウソはつかないで!
H7341  06:21:31.44–06:21:33.60  私に嘘はつかないで!
C6801  06:21:35.38–06:21:38.34  リュウミーシェンリュウミーシェンリュウミーシェンね
C6802  06:21:39.54–06:21:42.98  ビンタされた怖いわ怖いなあ
H7342  06:21:39.70–06:21:40.26  ビンタされた
H7343  06:21:41.22–06:21:43.06  怖いわー怖いな
C6803  06:21:44.34–06:21:47.78  か月のポジションね絶対誰か1人落ちてくんだよね分かんないけど
H7344  06:21:44.58–06:21:47.30  ヶ月のポジションね、絶対誰か1人落ちてくんだよね、
H7345  06:21:47.46–06:21:48.42  わかんないけど。
C6804  06:21:48.42–06:21:54.66  いやもうホントにもう僕は絶対に落ちてたからねえっフチないの
H7346  06:21:48.58–06:21:49.54  いや、もう本当に
H7347  06:21:50.50–06:21:53.78  僕は絶対に落ちたあそこで落ちてたからね。
H7348  06:21:53.86–06:21:54.74  え、縁ないの
C6805  06:21:56.66–06:22:00.08  フチ落ちやすいんだよね実際ちょっと登るとかじゃないよね、
H7349  06:21:56.90–06:21:59.14  ね、落ちやすいんだよね、実際ちょっと、ま、
H7350  06:21:59.30–06:22:00.90  登るとかじゃないよね、モーションで。
```

#### T06:22

```text
C6806  06:22:00.08–06:22:00.72  モーションで。
C6807  06:22:00.96–06:22:01.76  ああ、そうなんだ。
H7351  06:22:01.54–06:22:06.18  登るとかじゃなくて、ダンスみたいな出っ張ってるとこ影さんが落ちたって。
C6808  06:22:01.76–06:22:03.84  ダンサーブニョンみたいな。
C6809  06:22:03.84–06:22:04.96  あ、出っ張ってるとこ?
C6810  06:22:05.04–06:22:05.84  影さんが落ちた。
C6811  06:22:05.84–06:22:06.48  そうそうそう。
C6812  06:22:06.64–06:22:07.76  はいはいはいはい。
H7352  06:22:06.82–06:22:07.70  はいはいはいはいはい
C6813  06:22:07.92–06:22:11.36  僕は、あの、24側の屋上に行けると。
H7353  06:22:09.36–06:22:11.28  そう、2、4側の屋上に
C6814  06:22:12.08–06:22:12.16  あ
H7354  06:22:12.40–06:22:16.40  落ちるんだそう、あそこ走ってると絶対落ちる気するわ
C6815  06:22:13.28–06:22:16.16  そこ走ってると絶対落ちる気するわ。
C6816  06:22:17.68–06:22:18.08  キャラの
H7355  06:22:17.76–06:22:19.20  キャラ呪われてんだよあそこ
C6817  06:22:20.32–06:22:21.76  メリーも気にしてたんだけど。
H7356  06:22:20.64–06:22:24.48  めっちゃ気にしてたんだけど時計台みたいな感じでサーバーに来ると、
C6818  06:22:22.08–06:22:23.36  時計台みたいな感じなんだけど。
C6819  06:22:23.36–06:22:26.72  そのサーバーにすると、あの、落ちて、トトミックス、
H7357  06:22:24.48–06:22:28.40  あの、トミ落ちてトトミクス所長かなもう落ちて、
C6820  06:22:26.88–06:22:27.36  所長かな?
C6821  06:22:27.68–06:22:29.52  もう落ちて、その後にキルマ君ってわかる?
H7358  06:22:28.40–06:22:30.08  その後にキルマ君って分かる?
C6822  06:22:30.08–06:22:32.96  はい、彼もかなり長いストグラーやってる子なんだけど、
H7359  06:22:30.24–06:22:30.40  はい
H7360  06:22:31.04–06:22:33.20  彼もかなり長いストグラーやってる子なんだけど、
C6823  06:22:32.96–06:22:33.76  彼も落ちてた。
H7361  06:22:33.20–06:22:33.92  彼も落ちてた
C6824  06:22:34.16–06:22:37.28  ええ、じゃあ、やっぱ落ちるんだよ、そこは。
H7362  06:22:35.84–06:22:37.44  やっぱ落ちるんだよ、そこは。
C6825  06:22:37.28–06:22:39.28  かなえさん、そこは奥を唱ってください。
H7363  06:22:37.52–06:22:39.28  金井さん、そこは奥を止まってください。
H7364  06:22:41.00–06:22:43.16  いや、すごい怒られたがってるやん。
C6826  06:22:41.12–06:22:41.44  すごい。
C6827  06:22:41.52–06:22:42.96  怒られたがってるやん。
C6828  06:22:43.36–06:22:44.32  落ちるんだよね。
H7365  06:22:43.56–06:22:44.76  落ちるんだよね。
C6829  06:22:44.64–06:22:44.80  でも。
C6830  06:22:45.63–06:22:47.23  カレーさん、途中のディスコ何だったの?
H7366  06:22:46.68–06:22:47.64  ディスコ何だったの?
C6831  06:22:48.11–06:22:49.63  いや、なんでもないです。
H7367  06:22:48.28–06:22:49.72  いや、なんでもないです。
C6832  06:22:49.63–06:22:50.03  なんでもないです。
H7368  06:22:49.80–06:22:50.28  何でもないです。
C6833  06:22:50.03–06:22:51.39  いや、なんでもないです。
H7369  06:22:50.92–06:22:51.40  何でもないです。
H7370  06:22:51.48–06:22:52.60  いや、なんでもないです。
C6834  06:22:51.55–06:22:52.27  ディスコ?
C6835  06:22:52.75–06:22:53.87  いや、なんでもないです。
H7371  06:22:52.92–06:22:54.52  いや、何もなんでもないです、何でもないです。
C6836  06:22:53.87–06:22:54.27  何でもないです。
C6837  06:22:54.75–06:22:56.11  カレーさん、何でもないです。
C6838  06:22:56.11–06:22:57.15  何でもないです。
C6839  06:22:57.15–06:22:57.79  何でもないです。
C6840  06:22:57.87–06:22:58.43  それ違う。
C6841  06:22:58.43–06:22:58.75  それ違う。
C6842  06:22:58.75–06:22:59.07  それ違う。
C6843  06:22:59.07–06:22:59.63  それ違う。
C6844  06:22:59.63–06:22:59.87  それ違う。
C6845  06:22:59.87–06:23:01.47  それ違う。
```

#### T06:23

```text
C6846  06:23:01.63–06:23:02.43  それ違う。
H7372  06:23:01.80–06:23:04.20  そう、違う違う、違う、優しい言葉が来てた。
C6847  06:23:02.43–06:23:02.75  それ違う。
C6848  06:23:03.07–06:23:04.10  優しい言葉が来てた。
C6849  06:23:04.88–06:23:06.72  金谷さんがやっぱね、大変そうだったから、
H7373  06:23:05.00–06:23:07.00  金屋さんがやっぱね、大変そうだったから、
C6850  06:23:06.72–06:23:08.16  ちょっと一言入れとこうかなって。
H7374  06:23:07.00–06:23:08.44  ちょっと一言入れとこうかなって。
C6851  06:23:08.96–06:23:09.36  確かに。
H7375  06:23:09.25–06:23:10.05  確かにいいやつやん。
H7376  06:23:10.13–06:23:10.61  そうそうそう。
C6852  06:23:10.48–06:23:11.36  いつもありがとうって。
H7377  06:23:10.69–06:23:12.77  いつもありがとうっていつもありがとうってね。
C6853  06:23:11.36–06:23:12.48  いつもありがとうってね。
C6854  06:23:12.48–06:23:13.36  いつもありがとう。
H7378  06:23:12.85–06:23:13.49  いつもありがとう
H7379  06:23:17.33–06:23:19.41  いやでもね、成功したんでね、今日は。
C6855  06:23:17.36–06:23:19.20  いや、でもね、成功したんでね、今日は。
H7380  06:23:19.49–06:23:21.81  どどどうなんすか、その金の方は。
C6856  06:23:19.60–06:23:21.12  ど、ど、どうなんですか、その金の方は。
C6857  06:23:22.80–06:23:23.52  三田屋さん。
H7381  06:23:23.09–06:23:24.05  見てやさん。
C6858  06:23:24.08–06:23:25.36  あ、ごめん。
H7382  06:23:24.21–06:23:24.93  あ、ごめん、
C6859  06:23:25.36–06:23:26.48  素材もらってきてた。
H7383  06:23:25.57–06:23:26.93  素材もらってきてた。
C6860  06:23:26.72–06:23:27.44  ありがとう。
H7384  06:23:27.01–06:23:27.41  ありがとう。
H7385  06:23:27.49–06:23:28.05  お帰りなさい。
C6861  06:23:27.68–06:23:28.40  ありがとう。
H7386  06:23:28.13–06:23:28.45  ありがとう。
H7387  06:23:28.53–06:23:29.01  ありがとう。
C6862  06:23:28.96–06:23:30.00  ありがとう、本当に。
H7388  06:23:29.17–06:23:29.57  ありがとう。
H7389  06:23:29.73–06:23:30.45  本当にありがとう。
C6863  06:23:30.32–06:23:31.28  ありがとうございます。
H7390  06:23:30.53–06:23:31.57  ありがとうございます。
C6864  06:23:38.54–06:23:39.18  あ、先生。
H7391  06:23:38.61–06:23:39.33  あ、先生。
C6865  06:23:39.74–06:23:39.98  はい。
H7392  06:23:39.89–06:23:40.13  はい。
C6866  06:23:41.02–06:23:43.58  え、何、これ、桁、え、待って。
H7393  06:23:41.29–06:23:42.57  え、何これ?
H7394  06:23:42.65–06:23:43.69  桁え待って
C6867  06:23:44.14–06:23:44.70  は、え。
H7395  06:23:44.33–06:23:44.73  は?
H7396  06:23:44.81–06:23:47.05  え?
C6868  06:23:45.50–06:23:45.66  ん。
C6869  06:23:48.62–06:23:49.18  コロン君。
H7397  06:23:48.65–06:23:49.77  コロン君?
C6870  06:23:51.98–06:23:54.22  え、これが、ガチ、これが。
H7398  06:23:52.01–06:23:53.37  え、これが?
H7399  06:23:53.45–06:23:53.93  ガチ?
H7400  06:23:54.01–06:23:54.41  これが?
H7401  06:23:54.49–06:23:56.25  ガチガチ、今回の2択
C6871  06:23:56.94–06:23:59.66  え、え、そんなに、おいくらなんですか。
H7402  06:23:57.05–06:23:58.49  え?
H7403  06:23:58.73–06:23:59.69  おいくらなんですか?
C6872  06:23:59.66–06:24:00.30  発表してください。
H7404  06:23:59.77–06:24:02.09  発表してください、発表してくださいデデン
```

#### T06:24

```text
C6873  06:24:00.30–06:24:00.94  発表してください。
C6874  06:24:01.42–06:24:01.90  ででん。
C6875  06:24:04.70–06:24:05.89  二十九億です。
H7405  06:24:04.89–06:24:06.01  29億です
C6876  06:24:05.98–06:24:06.46  うわ!
C6877  06:24:10.78–06:24:11.74  えっ!?
H7406  06:24:11.34–06:24:13.90  えー、一発30億いけんのこれ。
C6878  06:24:11.74–06:24:13.74  一発30億いけんのこれ!
C6879  06:24:14.14–06:24:15.26  マジで!
H7407  06:24:14.54–06:24:14.94  マジ?
C6880  06:24:16.22–06:24:16.86  やべえ!
H7408  06:24:16.54–06:24:19.26  やべえ、これ引っかかったからさ最高じゃん
C6881  06:24:17.82–06:24:19.26  最高じゃん!
C6882  06:24:20.14–06:24:21.50  ぶっ壊れじゃん!
H7409  06:24:20.54–06:24:21.58  ぶっ壊れじゃん。
C6883  06:24:21.50–06:24:23.42  やっぱり罰金めっちゃ少なかったね今回。
H7410  06:24:21.82–06:24:23.66  これ罰金めっちゃ少なかったよね、今回。
C6884  06:24:23.50–06:24:25.82  いやしかもそう、全く罰金ない。
H7411  06:24:23.74–06:24:27.50  いや、しかもそう、全く罰金ないめっちゃ生きてたって聞いたよ。
C6885  06:24:25.82–06:24:27.34  めっちゃ生きてたって聞いたよ。
C6886  06:24:27.74–06:24:29.50  牧場組ほぼ全員逃げました
H7412  06:24:27.82–06:24:30.14  屋上組ほぼ全員逃げましたよなんと
C6887  06:24:31.26–06:24:31.74  よ。
H7413  06:24:31.50–06:24:36.06  よくよく生きたね、ヘリ1台であそこまで稲見とか最後の最後の報告があって。
C6888  06:24:31.74–06:24:33.98  よく生きたねヘリ1台であそこまでいなみ。
C6889  06:24:33.98–06:24:35.58  最後の最後の報告があって。
C6890  06:24:36.22–06:24:40.22  いやでもね、屋上やっぱ硬すぎて、ヘリ全然近寄れなそうだった。
H7414  06:24:36.22–06:24:40.46  いやでもね、屋上やっぱ硬すぎて、ヘリ全然近寄れなそうだった。
C6891  06:24:40.38–06:24:41.34  変な軍団が。
H7415  06:24:40.54–06:24:41.66  変な軍団が。
C6892  06:24:42.78–06:24:43.98  お疲れ様です。
H7416  06:24:43.12–06:24:44.16  お疲れ様です。
C6893  06:24:43.98–06:24:45.58  かなり困ってたように見えますね。
H7417  06:24:44.24–06:24:46.24  かなり困ってたように見えますね。
C6894  06:24:46.86–06:24:48.22  お疲れ様です。
H7418  06:24:47.12–06:24:47.84  お疲れ様
H7419  06:24:47.84–06:24:53.56  で
C6895  06:24:49.10–06:24:49.58  誰だ。
C6896  06:24:50.62–06:24:52.14  ダイヤのウーバーに来ました。
C6897  06:24:52.30–06:24:55.58  あ、あ、あ、あ、あ、ウーバーダイヤ。
H7420  06:24:53.56–06:24:59.28  す。
C6898  06:24:55.98–06:24:57.42  ウーバー。
C6899  06:24:57.42–06:24:58.70  届けてくれたんだ。
```

#### T06:25

```text
C6900  06:25:00.62–06:25:01.74  結構ね、素材が。
H7421  06:25:00.72–06:25:04.16  結構ね、素材が今さ2000キロ持ってて、
C6901  06:25:01.82–06:25:04.78  今さ、2000キロ持ってて、腹の中に。
H7422  06:25:04.16–06:25:06.40  腹ん中に何か受け取ってもらって
C6902  06:25:06.38–06:25:07.10  はいはいはい。
C6903  06:25:07.10–06:25:08.70  リミタさん、ちょっと先にいいですか。
H7423  06:25:07.28–06:25:08.64  耳たさんちょっと先にいいですか
C6904  06:25:09.44–06:25:11.52  なんかギャングボス会議をするらしくて。
H7424  06:25:11.17–06:25:13.33  するらしくて、あ、そう聞いた、聞いた、聞いた、
C6905  06:25:11.52–06:25:13.76  あ、そう、聞いた聞いた聞いた聞いたんだけど、
H7425  06:25:13.33–06:25:15.89  聞いたんだけど、ちょっと今バタついてて、
C6906  06:25:13.76–06:25:15.44  ちょっと今、ばたついてて。
C6907  06:25:15.68–06:25:18.40  ちょっとあの、外いないのに、外の状況分かった。
H7426  06:25:15.89–06:25:16.21  ちょっと
C6908  06:25:18.48–06:25:19.36  はいはいはいはい。
C6909  06:25:19.36–06:25:21.44  90キロぐらいしか持てないけど。
H7427  06:25:19.65–06:25:21.57  90キロぐらいしか持ってないけど
C6910  06:25:22.80–06:25:27.04  これ、あの、報酬分配、あの、参加しといてください。
H7428  06:25:24.93–06:25:25.25  分配
H7429  06:25:26.05–06:25:27.17  参加しといてください。
C6911  06:25:27.28–06:25:28.64  これ、全部ですか?
H7430  06:25:27.41–06:25:28.93  これ全部ですか?
C6912  06:25:29.28–06:25:29.84  半分。
H7431  06:25:29.49–06:25:32.69  半分お願いしていいですか半分を取ればいい
C6913  06:25:31.28–06:25:31.84  半分。
H7432  06:25:33.73–06:25:33.81  から
C6914  06:25:34.32–06:25:35.12  どっちから取ってる?
H7433  06:25:34.61–06:25:35.33  どっちから取ってる?
C6915  06:25:35.12–06:25:36.08  右から取ってる?
H7434  06:25:35.41–06:25:36.85  右から取ってる右から取ります
C6916  06:25:36.08–06:25:36.80  右から取ります。
C6917  06:25:36.80–06:25:41.04  さっき傭兵で来てくれた4人いるじゃん?
H7435  06:25:38.93–06:25:41.25  さっき傭兵で来てくれた4人いるじゃん。
C6918  06:25:41.20–06:25:41.60  うん。
H7436  06:25:41.33–06:25:41.57  うん
C6919  06:25:42.54–06:25:49.34  全部結構取れんだけどあっうん分かったじゃああのえっ罰金取られた人いない?
H7437  06:25:42.61–06:25:44.61  あ、全部結構取れんだけど。
H7438  06:25:44.93–06:25:45.81  あ、うん、わかった。
H7439  06:25:45.89–06:25:49.57  じゃあ、あの、え、罰金取られた人いない?
C6920  06:25:49.34–06:25:52.62  えっとネルチとサウちゃんかな2人かな2人?
H7440  06:25:49.97–06:25:51.41  ねるちとさうちゃんかな?
H7441  06:25:51.49–06:25:52.37  2人かな?
H7442  06:25:52.45–06:25:53.17  2人?
C6921  06:25:54.22–06:25:55.90  配信外会議ガチすぎるだろ
```

#### T06:26

```text
C6922  06:26:01.66–06:26:03.50  あ何かスペースがきか
H7443  06:26:01.73–06:26:03.81  ああ、なんかスペースが効かん。
C6923  06:26:05.10–06:26:05.34  ん
C6924  06:26:08.14–06:26:09.26  代表者だから
H7444  06:26:09.01–06:26:09.97  だからさ
C6925  06:26:11.26–06:26:15.10  うん頭いていってらっしゃい
H7445  06:26:12.28–06:26:12.76  止まって
C6926  06:26:22.28–06:26:22.84  あっそうなの?
H7446  06:26:22.36–06:26:23.56  あ、そうなの?
C6927  06:26:25.71–06:26:26.52  じゃあみんなでいく?
H7447  06:26:25.80–06:26:27.08  じゃあみんなで行く?
H7448  06:26:29.64–06:26:30.60  こっちがネルチ。
C6928  06:26:29.80–06:26:33.80  ああそういうことねちょっと待ってね全然持てなくてさ往復するわめっちゃ
H7449  06:26:30.76–06:26:32.04  ああ、そういうことね、ちょっと待ってね、
H7450  06:26:32.04–06:26:34.44  全然持てなくてさ、往復するらめっちゃ。
C6929  06:26:35.40–06:26:36.28  お願いします往復
H7451  06:26:35.56–06:26:36.60  お願いします、往復
C6930  06:26:37.88–06:26:38.84  えっと
C6931  06:26:40.60–06:26:45.48  あっこれ全部持てるこれのこの右左で分かれてるダイヤの右ですよね
H7452  06:26:40.92–06:26:41.80  これ全部持てる。
H7453  06:26:42.44–06:26:45.88  これの、この右左で分かれてるダイヤの右ですよね。
H7454  06:26:46.20–06:26:47.32  そうは取れました。
C6932  06:26:46.52–06:26:48.44  は取りました右のダイヤは全部取った
H7455  06:26:47.40–06:26:48.76  右のダイヤは全部取った。
C6933  06:26:49.48–06:26:49.96  ありがとう
H7456  06:26:49.80–06:26:50.60  ありがとう。
C6934  06:26:53.04–06:26:58.64  うんやばっそう1回のボイスでね宣伝それ来たわひなのから
H7457  06:26:54.12–06:26:54.92  やばそう
H7458  06:26:55.88–06:26:55.96  ですね
```

#### T06:27

```text
C6935  06:27:03.76–06:27:08.88  だからかあいつ電話かけてきたのお前パシャルな詰め練習しないと
H7459  06:27:07.40–06:27:09.56  パスあるなら詰め練習しないと。
C6936  06:27:11.60–06:27:15.52  電話がかかってきて計算したおかげで分かるこのダイヤの2つだから
H7460  06:27:11.87–06:27:14.91  電話がかかってきて計算したおかげで分かる問題
C6937  06:27:16.96–06:27:18.96  いや入ってないとあと1人誰?
H7461  06:27:17.71–06:27:19.47  入ってないとあと1人誰?
C6938  06:27:19.44–06:27:21.68  ごめん待ってうちだうちだはいOKです
H7462  06:27:19.55–06:27:21.71  ごめん待ってうちだうちだはいあokです
C6939  06:27:23.04–06:27:23.76  電話かけちゃっていい?
C6940  06:27:24.01–06:27:24.24  うん。
C6941  06:27:25.36–06:27:26.16  場所分かれば。
H7463  06:27:25.55–06:27:26.19  場所分かれば
H7464  06:27:26.91–06:27:27.39  o k o k
C6942  06:27:30.40–06:27:32.00  あ、かげつさん、いけるいける。
H7465  06:27:30.43–06:27:32.11  あ、かさんいけるいける。
C6943  06:27:32.00–06:27:34.96  これも運んだ方がいいものって残ってます?
H7466  06:27:32.19–06:27:35.55  これもう運んだ方がいいものって残ってます?
C6944  06:27:36.08–06:27:37.20  あ、これもお願いします。
H7467  06:27:36.19–06:27:37.63  あ、これもお願いします。
C6945  06:27:37.44–06:27:37.92  ここの、
H7468  06:27:37.79–06:27:40.51  ここのね丸これのウストどっちだろう下?
C6946  06:27:39.04–06:27:40.16  これの上下どっちだろう?
C6947  06:27:40.16–06:27:40.48  下?
C6948  06:27:41.12–06:27:42.08  723、OK。
H7469  06:27:41.38–06:27:44.34  7236の筋トレの場所で会議的な
C6949  06:27:43.28–06:27:43.36  あ
C6950  06:27:44.40–06:27:45.04  りがとうございます。
C6951  06:27:50.08–06:27:52.96  まあ、行きたい人は、行きたい人は、分かる人は、
H7470  06:27:50.26–06:27:50.42  まあ
H7471  06:27:51.14–06:27:53.38  いいっぽい、行きたい人は分かる人はっぽい
C6952  06:27:52.96–06:27:53.28  ぽい。
C6953  06:27:56.32–06:27:56.80  行くか。
H7472  06:27:56.74–06:27:57.06  か
C6954  06:27:59.68–06:28:00.88  え、これみんな全員行くのこれ。
H7473  06:27:59.86–06:28:01.46  これみんな全員行くのこれ?
```

#### T06:28

```text
C6955  06:28:01.76–06:28:02.80  これ何行くって言ってた今。
H7474  06:28:01.78–06:28:03.70  これ何行くって言ってた今行かない
C6956  06:28:02.80–06:28:04.80  ボス会議だって。
C6957  06:28:06.56–06:28:07.36  ボス会議。
H7475  06:28:06.90–06:28:10.58  ボス会議36のなんだジムみたいなとこでボス会議?
C6958  06:28:07.36–06:28:10.56  三六のなんだ、ジムみたいなとこでボス会議。
C6959  06:28:14.24–06:28:15.76  やばい、ダイアン。
H7476  06:28:14.35–06:28:14.99  やばい、ダイヤ
H7477  06:28:15.63–06:28:15.87  モンド
C6960  06:28:16.24–06:28:19.04  レストランフロアってところの階層でやります。
H7478  06:28:16.51–06:28:18.99  レストランフロアってところの回想でやります
C6961  06:28:19.52–06:28:20.00  って言ってました。
H7479  06:28:19.63–06:28:20.35  って言ってました
C6962  06:28:21.76–06:28:23.12  え、見に行っていいの。
C6963  06:28:23.44–06:28:26.08  ボス会議なのに見に行っていいの。
H7480  06:28:24.59–06:28:26.35  ボス会議なのに見に行っていいの?
C6964  06:28:27.25–06:28:27.58  ごめ
C6965  06:28:29.02–06:28:29.18  ん
C6966  06:28:30.22–06:28:30.30  ね。
C6967  06:28:30.30–06:28:30.62  あ、待って。
C6968  06:28:31.74–06:28:35.18  いや、なんかさ、え、乗るやつ押したら、ここなんだけど、
H7481  06:28:31.79–06:28:35.47  いや、なんかさ、え、乗るやつを押したらここなんだけど、
C6969  06:28:35.18–06:28:36.30  最初からなんで。
H7482  06:28:35.47–06:28:36.83  最初っからなんで?
C6970  06:28:38.06–06:28:39.42  一番優先されてる。
H7483  06:28:38.27–06:28:39.71  一番優先されてる。
C6971  06:28:40.30–06:28:41.50  マジでいい、ラムチのその。
H7484  06:28:40.60–06:28:45.48  マジでいいラムチのその見ていいよね可愛い可愛いちょっと透けてるけど、
C6972  06:28:42.22–06:28:42.46  いいよね。
C6973  06:28:43.02–06:28:43.90  かわいい。
C6974  06:28:43.90–06:28:44.30  かわいい。
C6975  06:28:44.30–06:28:45.66  ちょっと透けてるけど、人も。
H7485  06:28:45.48–06:28:47.00  人も本当だ。
C6976  06:28:45.98–06:28:46.38  本当だ。
H7486  06:28:47.32–06:28:48.28  話したいことあって
H7487  06:28:50.20–06:28:52.60  ロさん、グレごめんね、危なかった。
C6977  06:28:52.62–06:28:57.02  あ、いや、全然、うち、てか、あそこガレージ来てなかったら、
H7488  06:28:52.68–06:28:57.32  あ、いや、全然、うちてか、あそこガレージ来てなかったら、
C6978  06:28:57.02–06:28:59.02  正面カバーできんのめっちゃいいわ。
H7489  06:28:57.32–06:29:00.84  正面カバーできんのめっちゃいいわね。
C6979  06:28:59.60–06:29:00.72  ね、めっちゃめっちゃ。
```

#### T06:29

```text
C6980  06:29:00.72–06:29:04.24  カバーできるし、ガラス越しに見て言えるから。
H7490  06:29:00.92–06:29:02.12  カバーできるし、
H7491  06:29:02.12–06:29:04.52  ガラス越しに見て言えるから。
C6981  06:29:04.64–06:29:05.60  乗ってていいよ、乗ってていいよ。
C6982  06:29:06.24–06:29:08.32  はい、じゃあ、もう着替えしよう。
H7492  06:29:06.36–06:29:08.84  はい、じゃあもうお着替えしよう。
H7493  06:29:10.28–06:29:10.92  はい、オッケー。
C6983  06:29:10.32–06:29:11.04  はい、オッケー。
C6984  06:29:11.68–06:29:13.60  ガラス越しに見えんの、つえ、あれ。
H7494  06:29:11.96–06:29:13.80  ガラス越しに見えんの杖あれ
C6985  06:29:14.56–06:29:18.64  左にラムチからで置いていてもらって、うちがガラス越しに見てみたいな。
H7495  06:29:14.76–06:29:19.16  左にラムチかで置いていってもらって、うちがガラス越しに見てみたいな。
C6986  06:29:19.28–06:29:20.24  クリアホワイトとかでも。
H7496  06:29:19.48–06:29:20.44  クリアホワイトとかでも。
C6987  06:29:20.24–06:29:22.64  マジ強かったな、あそこなんか。
H7497  06:29:20.60–06:29:23.08  マジ強かったなあそこなんか
C6988  06:29:23.92–06:29:27.12  いや、負けられないな、もう逆にあそこ。
H7498  06:29:24.04–06:29:28.20  いや、負けられないな、もう逆にあそこなんかすごいガンガン
C6989  06:29:27.12–06:29:28.00  なんかすごいガンガン。
C6990  06:29:28.00–06:29:28.64  何。
C6991  06:29:33.66–06:29:35.10  やばいかなえさんの車が
H7499  06:29:33.80–06:29:35.40  やばい、かなえさんの車が
C6992  06:29:40.78–06:29:42.86  ごめんこのビルのレストランフロアだよね
H7500  06:29:40.84–06:29:41.24  ごめん。
H7501  06:29:41.58–06:29:43.66  このビルのレストランフロアだよね。
C6993  06:29:43.90–06:29:49.34  かなえさんの車がすごいゴンゴン押されてたけど結構素材の話がすごいから警察だった
H7502  06:29:43.98–06:29:46.70  かないさんの車はすごいゴンゴンゴンされてたけど。
H7503  06:29:46.86–06:29:49.82  結構素材の話すごいから警察だったよ。
C6994  06:29:49.50–06:29:54.13  よ何ならその素材系の話分かる人の方がいいかも分かんない何か
H7504  06:29:50.30–06:29:53.50  なんかも、なんならその素材系の話分かる人の方がいいかも。
H7505  06:29:53.58–06:29:54.62  え、わかんないなんかな
C6995  06:29:55.26–06:29:56.38  何か言ってたけど
H7506  06:29:55.42–06:29:56.78  んか言ってたけど、
C6996  06:29:57.66–06:30:02.78  聞き取れんかった素材系って何だろう普通に武器とか作るときのこと?
H7507  06:29:57.90–06:29:59.18  聞き取れんかった。
H7508  06:29:59.66–06:30:02.78  素材系ってなんだろう普通に武器とか作る時のってこと?
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 06:30–06:40

[06:30](#t0630) · [06:31](#t0631) · [06:32](#t0632) · [06:33](#t0633) · [06:34](#t0634) · [06:35](#t0635) · [06:36](#t0636) · [06:37](#t0637) · [06:38](#t0638) · [06:39](#t0639)

#### T06:30

```text
H7509  06:30:03.02–06:30:07.42  素材やとかバンドとかそういうクラフト系とかが嫌いなんじゃない、
C6997  06:30:06.52–06:30:07.96  嫌いなんじゃないかなえさんのこと。
H7510  06:30:07.42–06:30:08.06  金井さんのこと。
C6998  06:30:10.04–06:30:10.84  逃げたしね。
H7511  06:30:10.14–06:30:11.26  逃げたしね。
C6999  06:30:12.36–06:30:12.52  ね。
C7000  06:30:13.80–06:30:17.88  やっても多分、ふりかげ、私結構、あとティチャか。
H7512  06:30:14.08–06:30:14.48  やってんの
H7513  06:30:15.12–06:30:19.44  ふりかけ、私結構あとティチャかだと思うけど、
C7001  06:30:18.28–06:30:20.68  だと思うけど、うち二人ぐらいいればいいじゃん。
H7514  06:30:19.44–06:30:20.80  うち2人ぐらいいればいいじゃん。
C7002  06:30:20.76–06:30:21.96  ちょっと待って、今俺行ってる。
C7003  06:30:23.16–06:30:23.64  頼むわ。
H7515  06:30:23.36–06:30:24.32  頼むわ。
C7004  06:30:24.68–06:30:26.20  やばい、文句言いに来てない、ここに。
H7516  06:30:24.72–06:30:26.00  やばい、文句言いに来てない?
H7517  06:30:26.08–06:30:26.40  ここに
C7005  06:30:29.72–06:30:32.76  なんか白、白、え、赤かった、白じゃなかった。
H7518  06:30:29.84–06:30:32.24  なんか白い白、え、赤かった?
H7519  06:30:32.32–06:30:33.28  白じゃなかった?
C7006  06:30:35.96–06:30:37.48  でも、今走ってた人。
H7520  06:30:36.00–06:30:37.76  でも、今走ってった人
C7007  06:30:38.64–06:30:39.36  病院の部屋。
C7008  06:30:39.36–06:30:40.24  え、やっぱラスじゃない?
H7521  06:30:39.60–06:30:42.96  やっぱラスじゃないラスじゃないこれ。
C7009  06:30:40.40–06:30:40.96  ラスじゃない?
C7010  06:30:40.96–06:30:41.04  これ。
C7011  06:30:41.04–06:30:41.84  あ、今来た。
C7012  06:30:41.84–06:30:44.40  ラスの部屋から入ると分かりやす
C7013  06:30:45.60–06:30:45.68  い。
C7014  06:30:49.92–06:30:51.60  あ、来たか、来たか、来たか。
H7522  06:30:50.15–06:30:53.11  あ、来たか来たか来たかくりましたようわ、
C7015  06:30:52.64–06:30:54.08  うわ、違う、くくってんな。
H7523  06:30:53.43–06:30:55.19  くくってんな何これ?
C7016  06:30:54.48–06:30:55.12  何これ?
C7017  06:30:55.20–06:30:55.76  男だ。
C7018  06:30:55.76–06:30:59.28  じゃあ、成瀬さんありがとう。
H7524  06:30:59.03–06:30:59.35  ありがとう
C7019  06:30:59.84–06:31:00.08  すごい。
```

#### T06:31

```text
C7020  06:31:00.16–06:31:02.08  車で帰ったのに破損してるわけないのに。
H7525  06:31:00.31–06:31:04.15  車で帰ってきたのに破損してるわけないよねokokもうじゃあもうねすぐだ
C7021  06:31:02.16–06:31:02.72  OK、OK。
C7022  06:31:02.80–06:31:03.52  じゃあ、もうね。
C7023  06:31:04.08–06:31:04.80  やばい。
C7024  06:31:04.80–06:31:05.12  やばい。
C7025  06:31:05.20–06:31:07.04  やばい、やば
H7526  06:31:05.51–06:31:06.31  乗っ取られたでも
H7527  06:31:07.03–06:31:07.27  良かった
C7026  06:31:08.48–06:31:09.12  い、やばい、やばい。
H7528  06:31:08.55–06:31:10.63  やばいやばいやばいやばいやばいやばい
C7027  06:31:09.12–06:31:10.24  やばい、やばい、やばい。
C7028  06:31:11.78–06:31:13.46  ちょっとやばいやばい頼んだあと次
H7529  06:31:12.07–06:31:13.83  やばいやばい頼んだちょっと次。
C7029  06:31:15.62–06:31:16.98  ジーヤすごくない?
H7530  06:31:15.85–06:31:17.37  じいやすごくない?
C7030  06:31:17.30–06:31:19.78  ジーヤすごいペッパーさんこれ
H7531  06:31:17.45–06:31:18.57  じいやすごい。
H7532  06:31:19.05–06:31:20.01  ペッパーさんこれ
C7031  06:31:22.18–06:31:24.42  ペッパーさんありがとうマジで
H7533  06:31:22.41–06:31:24.57  ペッパーさんありがとう、マジで
C7032  06:31:26.18–06:31:27.30  ホントにありがとう
H7534  06:31:26.41–06:31:27.61  本当にありがとう。
C7033  06:31:29.70–06:31:33.86  マジでお世話になりましたジーヤちょっと引き金軽いよお世話しました
H7535  06:31:29.85–06:31:31.37  マジでお世話になりました。
H7536  06:31:31.45–06:31:33.29  じいやちょっと引き金軽いよ。
H7537  06:31:33.37–06:31:33.93  お世話します。
H7538  06:31:34.17–06:31:38.25  ペッパーさんね、これからもね、なんかあったらお世話お願いしますね。
C7034  06:31:34.82–06:31:37.86  これからもね何かあったらお世話お願いしますね
H7539  06:31:38.33–06:31:38.89  頑張ってください。
C7035  06:31:39.38–06:31:42.18  ありがとうめっちゃめっちゃうまくいったよ
H7540  06:31:39.61–06:31:40.33  ありがとう。
H7541  06:31:40.41–06:31:42.25  めっちゃめっちゃうまくいったよ。
H7542  06:31:42.41–06:31:44.17  人生で初めてキャラメイクで。
C7036  06:31:42.90–06:31:46.62  初めてキャラメイクで自分の口に入れて俺は殺されたの?
H7543  06:31:44.74–06:31:45.54  自分の口に
H7544  06:31:46.26–06:31:47.70  殺されたのカナカナどうした?
C7037  06:31:46.70–06:31:47.42  え、カナカナどうした?
C7038  06:31:47.42–06:31:48.54  かっこいいかっこいい。
C7039  06:31:50.31–06:31:52.30  いや、なんかね、めっちゃアタックされたんだよね、
H7545  06:31:50.58–06:31:52.42  なんかね、めっちゃアタックされたんだよね、
C7040  06:31:52.30–06:31:52.94  警察の。
H7546  06:31:52.58–06:31:53.30  警察の俺。
C7041  06:31:53.18–06:31:53.98  誰よ、そいつ。
H7547  06:31:53.38–06:31:54.66  誰よ、そいつ、車に。
C7042  06:31:54.38–06:31:54.94  ありがとうございます。
H7548  06:31:54.74–06:31:54.90  ありがとう
H7549  06:31:54.90–06:32:01.94  ございま
C7043  06:31:55.74–06:31:56.54  誰だろうね。
C7044  06:31:56.54–06:31:57.50  誰だろうね。
C7045  06:31:59.02–06:31:59.34  ちょっと待って。
```

#### T06:32

```text
C7046  06:32:00.13–06:32:00.86  うん、うん。
C7047  06:32:01.26–06:32:03.10  いや、行かないの、あそこに。
H7550  06:32:01.94–06:32:03.70  す。
C7048  06:32:04.30–06:32:04.62  あった。
H7551  06:32:04.34–06:32:07.78  あった車に今、あの、病院の前で
C7049  06:32:04.70–06:32:05.42  車にかかって。
C7050  06:32:05.42–06:32:10.30  あ、今、あの、病院の前で、あの、カナカナの車、
H7552  06:32:08.74–06:32:10.98  あのカナカナの車めっちゃ
C7051  06:32:10.30–06:32:12.06  めっちゃ、すごい探してくれてる。
H7553  06:32:12.50–06:32:12.98  人いる?
C7052  06:32:13.02–06:32:14.46  犯人探しが始まった。
H7554  06:32:13.30–06:32:14.58  犯人探しが始まった。
C7053  06:32:15.34–06:32:16.30  あ、あ、そうなの?
C7054  06:32:17.58–06:32:18.46  あ、OK、OK、OK。
C7055  06:32:18.76–06:32:19.00  もしもし。
C7056  06:32:19.00–06:32:20.12  あ、オッケーオッケーオッケー。
C7057  06:32:20.12–06:32:21.00  ちょっと折り返す。
C7058  06:32:21.08–06:32:22.04  あ、かなかな?
C7059  06:32:22.52–06:32:22.76  うん?
C7060  06:32:23.80–06:32:24.60  探した探した。
C7061  06:32:24.84–06:32:25.16  誰だ?
C7062  06:32:25.16–06:32:25.48  誰だ?
C7063  06:32:25.96–06:32:26.44  あ、ちょっと待って。
H7555  06:32:26.01–06:32:28.73  あ、ちょっと待って、今時間1回から上がってくるらしいから、
C7064  06:32:26.52–06:32:28.44  今、次回1回から上がってくるらしいけど、
C7065  06:32:28.44–06:32:29.32  ちょっとこっちで待ってて。
H7556  06:32:28.73–06:32:29.61  ちょっとこっちで待ってて。
C7066  06:32:29.32–06:32:30.20  あ、お疲れ。
C7067  06:32:30.76–06:32:32.28  じいや、偽物が乗ってる。
H7557  06:32:31.37–06:32:32.73  偽物が乗ってる。
C7068  06:32:32.28–06:32:32.76  あれ?
C7069  06:32:32.76–06:32:33.40  あれ?
C7070  06:32:35.40–06:32:35.72  あれ?
C7071  06:32:36.12–06:32:36.60  あれ?
C7072  06:32:36.60–06:32:36.84  あれ?
C7073  06:32:36.84–06:32:37.48  あれ?
H7558  06:32:37.05–06:32:37.93  ここで死んでんの?
C7074  06:32:38.52–06:32:39.08  すみません。
H7559  06:32:38.73–06:32:39.69  すみません!
C7075  06:32:39.80–06:32:41.08  あなたのじいやにやられました。
H7560  06:32:40.01–06:32:41.45  あなたのじいやにやられました。
C7076  06:32:41.08–06:32:41.64  すみません。
C7077  06:32:41.96–06:32:43.56  かわいそう、この被害者。
C7078  06:32:43.80–06:32:45.56  あの、車、大丈夫?
H7561  06:32:44.33–06:32:45.77  車大丈夫?
C7079  06:32:45.64–06:32:48.20  病院の前で、お嬢、あまり動かないでください。
H7562  06:32:45.85–06:32:46.81  病院の前で
H7563  06:32:47.61–06:32:48.33  あまり動かれてない
C7080  06:32:48.20–06:32:48.36  か
C7081  06:32:49.40–06:32:50.04  わいそうに。
H7564  06:32:49.53–06:32:50.25  かわいそうに
C7082  06:32:50.44–06:32:51.48  あの、アタックしちゃって。
H7565  06:32:50.89–06:32:52.09  アタックしちゃっておもろい
C7083  06:32:53.76–06:32:54.88  かわいそうだから
H7566  06:32:54.01–06:32:54.89  かわいそうだから
H7567  06:32:55.53–06:32:56.25  黄色いアンダーライト
C7084  06:32:56.40–06:32:57.84  もうえええええ何?
C7085  06:32:59.52–06:33:01.04  何何
```

#### T06:33

```text
H7568  06:33:00.73–06:33:01.29  何何
C7086  06:33:02.48–06:33:02.64  何?
H7569  06:33:03.53–06:33:04.49  どうしたん?
H7570  06:33:05.61–06:33:07.37  喋りたかっただけだよ別に。
C7087  06:33:07.28–06:33:11.12  何やねんかわいいやん警察服そうでしょう
H7571  06:33:07.53–06:33:10.09  なんやねん、可愛いやん警察服。
H7572  06:33:10.73–06:33:11.45  そうでしょ?
C7088  06:33:11.52–06:33:18.00  んじゃあ今アレケンさんにあげようとあっこここの場であれかイベントいや腐りかけの
H7573  06:33:11.53–06:33:12.17  うん、じゃあ
H7574  06:33:12.67–06:33:15.07  今、アルケンさんにあげようと、あ、ここ、
H7575  06:33:15.07–06:33:18.27  この場であれか、イベントいや、腐りかけの
C7089  06:33:19.52–06:33:20.80  飲み物あげようと思っただけだから
H7576  06:33:19.55–06:33:21.07  飲み物あげようと思っただけだから。
C7090  06:33:22.56–06:33:22.88  何で?
C7091  06:33:25.86–06:33:28.90  アリケンさんかわいそうやから、これあげるね。
H7577  06:33:26.03–06:33:29.23  あれけんさん、かわいそうやから、これあげるね。
C7092  06:33:31.38–06:33:32.42  これもあげる、これも。
H7578  06:33:31.55–06:33:32.19  これもあげる。
H7579  06:33:32.27–06:33:32.67  これも
C7093  06:33:33.86–06:33:35.38  これも賞味期限くる。
H7580  06:33:34.03–06:33:35.95  これも賞味期限来る。
C7094  06:33:38.26–06:33:39.86  これ賞味期限くるやつ全部。
H7581  06:33:38.35–06:33:40.03  これ、賞味期限来るやつ、全部。
C7095  06:33:43.06–06:33:44.26  昨日買ったやつ。
H7582  06:33:43.20–06:33:46.40  え、昨日買ったやつ、アリケンさんいっぱい食べたいでしょ?
C7096  06:33:44.42–06:33:45.94  アリケンさんいっぱい食べたいでしょ。
C7097  06:33:48.42–06:33:49.22  いっぱい食べてね。
H7583  06:33:48.48–06:33:49.84  いっぱい食べてね。
C7098  06:33:51.38–06:33:51.78  おじや。
H7584  06:33:51.60–06:33:51.92  おじや
C7099  06:33:52.90–06:33:53.46  おじや。
H7585  06:33:53.04–06:33:56.32  おじやひなの暇な時、一緒に筋トレ行こうよ。
C7100  06:33:53.62–06:33:55.78  昨日の暇な時、一緒に筋トレ行こうよ。
C7101  06:33:57.78–06:33:58.74  電話するわ。
H7586  06:33:58.16–06:33:59.20  電話するわ。
H7587  06:33:59.52–06:34:00.24  うん、電話して
```

#### T06:34

```text
C7102  06:34:01.20–06:34:03.36  1人で筋トレしてると虚無なんよ
H7588  06:34:01.28–06:34:03.52  1人で筋トレしてると興味ないよ。
C7103  06:34:04.72–06:34:05.68  はい行った
C7104  06:34:08.16–06:34:08.64  行って
H7589  06:34:08.48–06:34:08.80  行って
C7105  06:34:10.56–06:34:15.84  やばいやばいやばいぶち切れぶち切れぶち切れてるぶち切れてる
H7590  06:34:12.83–06:34:14.75  やばいやばい、ぶち切れ、ぶち切れ。
H7591  06:34:14.83–06:34:16.51  ぶち切れてる、ぶち入れてる。
C7106  06:34:18.96–06:34:19.76  また減ってるかよ
H7592  06:34:19.07–06:34:20.35  またヘテルかよ。
C7107  06:34:22.40–06:34:29.60  待って釈迦さん死んでね釈迦さんは殺されたジーヤにえっジーヤに殺されたのこれ
H7593  06:34:24.19–06:34:25.95  待って、釈迦さん死んでね。
H7594  06:34:26.35–06:34:28.11  釈迦さんは殺された、じいやに。
H7595  06:34:28.27–06:34:29.79  え、爺やに殺されたの、これ?
C7108  06:34:30.00–06:34:32.41  そうだよ全部ジーヤが殺したあれ?
H7596  06:34:30.11–06:34:32.19  そうだよ、全部爺やが殺した。
H7597  06:34:34.75–06:34:37.47  すごい死人が死ぬ、かわいそうかわいそうに。
C7109  06:34:34.86–06:34:37.26  すごい死人がちでかわいそうに。
C7110  06:34:39.02–06:34:41.18  俺のこの5億円誰かにさせたいな。
C7111  06:34:41.50–06:34:41.82  これか?
H7598  06:34:41.82–06:34:42.30  これか?
C7112  06:34:42.70–06:34:43.50  これはさ、いります?
C7113  06:34:43.98–06:34:44.62  けど、来ないね。
H7599  06:34:44.38–06:34:45.26  来ないね。
C7114  06:34:45.26–06:34:46.22  じゃあ1億あげますよ。
H7600  06:34:45.42–06:34:46.78  じゃあ1億あげますよ。
C7115  06:34:47.18–06:34:48.06  149番。
H7601  06:34:47.26–06:34:48.62  149番。
C7116  06:34:48.78–06:34:49.98  いくよ、そろそろ。
H7602  06:34:48.94–06:34:50.54  行くよ、そろそろ。
C7117  06:34:50.62–06:34:51.66  え、何か買う予定ある?
H7603  06:34:50.62–06:34:51.82  え、何か買う予定ある?
C7118  06:34:52.46–06:34:52.94  乗ってるよ。
C7119  06:34:53.18–06:34:54.14  乗ってる乗ってる乗ってる。
H7604  06:34:53.74–06:34:54.38  乗ってる、乗ってる。
C7120  06:34:54.87–06:34:55.98  あ、来た来た来た。
C7121  06:34:55.98–06:34:58.22  よかったらギャング会議みたいなのあるらしいけど、
H7605  06:34:56.86–06:34:58.30  今からギャング会議みたいなのあるらしい。
C7122  06:34:58.22–06:34:58.54  行く?
H7606  06:34:58.46–06:34:58.70  行く?
C7123  06:34:58.62–06:35:00.14  ああ、いいよいいよ。
H7607  06:34:58.78–06:34:59.50  ああ、いいよいいよ。
```

#### T06:35

```text
H7608  06:35:00.06–06:35:00.46  いい音
C7124  06:35:00.54–06:35:00.70  いいよ。
H7609  06:35:01.58–06:35:02.38  またね。
C7125  06:35:02.78–06:35:03.42  またね。
H7610  06:35:03.02–06:35:03.90  またの。
C7126  06:35:04.06–06:35:04.62  またな。
H7611  06:35:04.22–06:35:05.10  またな。
C7127  06:35:05.42–06:35:05.98  警察。
H7612  06:35:05.58–06:35:05.98  警察
H7613  06:35:08.54–06:35:09.34  ごめん来て。
C7128  06:35:08.58–06:35:08.98  来て
C7129  06:35:11.22–06:35:16.34  先生はいはいはいはいはいヘリのとこに来てクリスマスツリーケーキ
H7614  06:35:11.51–06:35:12.31  先生!
H7615  06:35:12.47–06:35:14.63  はいはいはいはいヘリのとこに来て!
H7616  06:35:15.27–06:35:16.87  クリスマスツリーケーキ。
C7130  06:35:17.30–06:35:19.14  うんジムのとこでやってるって言ってた
H7617  06:35:17.35–06:35:19.27  うん、ジムのとこでやってるって言ってた。
C7131  06:35:29.62–06:35:34.82  やばい始まるやばい始まる始まる始まるやばい紫がまだじゃない?
H7618  06:35:29.67–06:35:31.51  やばい、始まる、やばい、始まる、始まる、
H7619  06:35:31.51–06:35:32.23  始まる。
H7620  06:35:32.71–06:35:35.35  やばい、紫、紫がまだじゃない?
C7132  06:35:35.94–06:35:36.82  オレンジ来たよ
H7621  06:35:36.15–06:35:36.95  オレンジ来たよ。
C7133  06:35:38.84–06:35:40.36  え、でも紫がまだ来てないんじゃない?
H7622  06:35:38.92–06:35:42.36  え、でも紫がまだ来てないんじゃないかまだまだだった。
C7134  06:35:40.76–06:35:41.72  まだまだまだだった。
C7135  06:35:43.48–06:35:45.16  でもちょっと俺、紫だけかも。
H7623  06:35:43.64–06:35:45.80  でも、ちょっと俺紫だけかも。
C7136  06:35:46.20–06:35:46.76  ここじゃない?
H7624  06:35:46.36–06:35:47.32  ここじゃない?
C7137  06:35:47.40–06:35:49.32  いや、ここね、入り口なくね?
H7625  06:35:47.48–06:35:49.48  いや、ここね、入り口なくね?
C7138  06:35:50.04–06:35:50.84  探したことない。
H7626  06:35:50.28–06:35:50.60  探した
C7139  06:35:51.64–06:35:52.28  見たことない。
H7627  06:35:51.72–06:35:52.28  見たことない。
H7628  06:35:52.44–06:35:53.56  この味とわかんない
H7629  06:35:54.36–06:35:54.44  な
C7140  06:35:54.60–06:35:56.04  うん、違う。
H7630  06:35:55.56–06:35:56.20  あ違う。
C7141  06:35:57.96–06:36:00.20  そう、ギャングの集合場所。
H7631  06:35:58.04–06:36:00.60  そう、ギャングの集合場所。
```

#### T06:36

```text
C7142  06:36:00.93–06:36:02.92  さっきのところからね、登って入ってる。
H7632  06:36:01.24–06:36:05.40  さっきのところからね、登って登って入れるここで。
C7143  06:36:03.16–06:36:04.84  登って入ってる、ここで。
C7144  06:36:06.04–06:36:07.88  うん、これ、変装の薬ある?
H7633  06:36:06.44–06:36:08.44  これ、変装の薬ある?
C7145  06:36:07.88–06:36:08.04  う
C7146  06:36:09.56–06:36:10.20  わ、ないな。
H7634  06:36:09.75–06:36:10.63  わないな。
C7147  06:36:10.52–06:36:11.80  うわ、マネライトない。
H7635  06:36:10.71–06:36:11.83  わあ、寝ないとな。
C7148  06:36:12.72–06:36:15.92  カラカラにもらったら持ってないよ。
H7636  06:36:12.95–06:36:15.03  カラカナにもらったら。
H7637  06:36:15.35–06:36:16.55  持ってないよ。
C7149  06:36:16.56–06:36:18.48  持ってないかじゃあシレット入るわうん
H7638  06:36:16.63–06:36:17.11  持ってないか。
H7639  06:36:17.19–06:36:18.39  じゃあシレット入るわ。
H7640  06:36:18.47–06:36:18.87  うん
C7150  06:36:22.16–06:36:24.32  何かケガしてる気すんだけど、うち。
H7641  06:36:22.31–06:36:24.79  なんか怪我してる気すんだけど、うち。
C7151  06:36:28.64–06:36:29.60  ケガしてますわ。
H7642  06:36:28.79–06:36:30.23  怪我してますわ。
C7152  06:36:31.92–06:36:33.12  だって普通だもんねこれ
H7643  06:36:31.99–06:36:33.11  だって普通だもんね。
C7153  06:36:37.04–06:36:39.44  いや結構急いでもいいかも時間的に。
H7644  06:36:37.11–06:36:39.75  いや、怪我していなかったかもす、時間的に。
C7154  06:36:40.16–06:36:46.00  ちょっと急いでもいいかもこれでオレンジ色をちょっとじゃあなんで警察がいるんだよ。
H7645  06:36:40.37–06:36:41.97  ちょっと急いでもいいかもこれ。
H7646  06:36:42.13–06:36:42.53  で、
H7647  06:36:43.49–06:36:46.05  あ、もうじゃあ、なんで警察がいるんだよ
C7155  06:36:46.72–06:36:47.84  話し合いますか。
H7648  06:36:47.01–06:36:50.29  話し合いますかそれですごい死んでないここで人が。
C7156  06:36:48.08–06:36:49.44  すごい死んでないここで。
C7157  06:36:50.32–06:36:51.76  あ、すみません、ちょっとうちの。
H7649  06:36:50.45–06:36:54.05  あ、すいません、ちょっとうちのポスターちょっと振り返りしてるみたいで、
C7158  06:36:52.40–06:36:55.92  ちょっと振り返りしてるみたいで、さっきちょっと前に犯罪が終わったばかりで。
H7650  06:36:54.05–06:36:56.21  さっきちょっと前に犯罪が終わったばかりで、
C7159  06:36:56.32–06:37:00.32  状態は聞いたんで、一旦この四ボスで。
H7651  06:36:56.61–06:36:58.61  状態は聞いたんで、一旦この
H7652  06:36:59.17–06:36:59.73  4ボスで
```

#### T06:37

```text
C7160  06:37:00.72–06:37:01.44  話し合いましょう。
H7653  06:37:00.85–06:37:01.81  話し合いましょう。
C7161  06:37:02.89–06:37:04.00  よろしくお願いします。
H7654  06:37:03.09–06:37:04.53  よろしくお願いします。
C7162  06:37:04.72–06:37:05.44  お願いします。
H7655  06:37:04.85–06:37:08.53  お願いします。
C7163  06:37:05.52–06:37:07.68  あ、でもまだ紫来てなくない。
C7164  06:37:08.96–06:37:12.24  紫は今ちょっと時間内に来れなさそうみたいで。
H7656  06:37:08.97–06:37:12.57  あ、紫は今ちょっと時間内に来れなさそうみたいで、
C7165  06:37:12.32–06:37:13.28  静かにしときます。
H7657  06:37:12.57–06:37:13.37  静かにしときますよね。
C7166  06:37:13.36–06:37:14.88  最後の犯罪をやって。
H7658  06:37:13.45–06:37:15.69  そう、最後の犯罪をやってた組なんです。
C7167  06:37:15.54–06:37:18.26  やりたいものは聞いてるのでピンクのボ
H7659  06:37:15.77–06:37:17.37  やりたいものは聞いてるので。
H7660  06:37:17.53–06:37:19.85  ピンクの、あの、ボスもまだ来てなくて、ちょ、
C7168  06:37:18.50–06:37:22.90  スもまだ来てなくてちょっと待ってもらっていいですかあれさっきいたの?
H7661  06:37:19.85–06:37:20.49  ちょっと待ってもらって
H7662  06:37:21.45–06:37:22.49  さっき行った?
H7663  06:37:22.57–06:37:24.65  あ、今あ、もう始まるよ
C7169  06:37:23.30–06:37:24.58  あっもう始まるよ
C7170  06:37:28.26–06:37:28.98  先生先行った?
H7664  06:37:28.33–06:37:29.29  先生、先行った?
C7171  06:37:29.30–06:37:30.82  行ってないよ待ってるよ
H7665  06:37:30.09–06:37:31.45  行ってないよ、待ってるよ。
C7172  06:37:36.18–06:37:38.10  はいちょっと待ってね
H7666  06:37:37.45–06:37:38.25  ちょっと待ってね。
C7173  06:37:39.54–06:37:41.14  後ろに並んでもらって
H7667  06:37:39.68–06:37:41.68  で、後ろに並んでもらって。
C7174  06:37:42.42–06:37:43.86  あっBGM消すのせいだごめん
C7175  06:37:45.22–06:37:47.46  ごめんリーヌさん
C7176  06:37:49.44–06:37:50.88  チェアの綴り、チェアの
C7177  06:37:52.56–06:37:58.88  綴り、チェアの綴り、チェアの綴り、チェアの綴り、
```

#### T06:38

```text
C7178  06:38:00.00–06:38:00.80  今回ダンディ
H7668  06:38:00.16–06:38:02.00  今回ダンディーだね、違う。
C7179  06:38:02.32–06:38:02.88  ーだね、
C7180  06:38:04.80–06:38:05.84  なんかいいね、
C7181  06:38:06.88–06:38:09.44  なんか新しくていい、お嬢さんは2人いるんだよね。
H7669  06:38:06.96–06:38:09.44  なんか新しくていいお嬢さんは2人いるんだよね。
C7182  06:38:09.57–06:38:11.57  あ、なるほど、羊的な。
H7670  06:38:09.93–06:38:10.97  あ、なるほど。
H7671  06:38:11.05–06:38:12.01  羊的な?
C7183  06:38:11.97–06:38:14.69  そう、ウルハニックは来られました。
H7672  06:38:12.09–06:38:15.93  そう、ウルクは来られましたなるほどね
C7184  06:38:14.85–06:38:15.73  なるほどね。
C7185  06:38:17.01–06:38:18.21  あ、あ、は、は。
C7186  06:38:18.93–06:38:20.53  あ、お前、フリカ。
H7673  06:38:19.05–06:38:20.57  あお前フルか
C7187  06:38:20.77–06:38:21.09  お前、は。
C7188  06:38:21.34–06:38:28.06  お前結局結局いやいやいやダメダメダメダメダメ
H7674  06:38:21.45–06:38:21.61  俺
H7675  06:38:22.33–06:38:23.29  お前結局
H7676  06:38:24.17–06:38:24.89  結局つく
H7677  06:38:26.49–06:38:28.81  ええだめだめだめだめだ
C7189  06:38:28.46–06:38:32.89  戻しな戻しな戻しな戻しな違う違う違う違う違う違う違うちゃんと用意してんだ、
H7678  06:38:30.25–06:38:33.85  みたい、違う、違うちゃんと用意してんだそのイースターエッグ
C7190  06:38:32.89–06:38:33.69  そのイースターエッグ。
C7191  06:38:34.25–06:38:35.61  あの、切れたら。
H7679  06:38:35.21–06:38:37.93  切れたら切れたらそのモード。
C7192  06:38:36.33–06:38:37.45  切れたら、そのモード。
C7193  06:38:38.65–06:38:39.77  あ、音符モードなんだ。
C7194  06:38:39.93–06:38:40.81  皆さん、お待たせしました。
C7195  06:38:42.89–06:38:44.97  気づいたら、こっちついてる可能性ある。
H7680  06:38:43.12–06:38:46.48  気づいたらこっちついてる可能性ある振り返ったら、
C7196  06:38:45.37–06:38:46.17  振り返ったら。
C7197  06:38:46.41–06:38:47.53  あ、紫も来る。
H7681  06:38:46.48–06:38:48.00  あ、紫も来る。
C7198  06:38:47.93–06:38:49.61  今来るって言って、どうだろう、来るかな。
H7682  06:38:48.08–06:38:49.84  今来るって言ってどうだ、来るかな?
C7199  06:38:49.93–06:38:51.37  後ろ見たら切れてるかもしれない。
H7683  06:38:50.08–06:38:51.44  後ろ見たら切れてるかもしれない。
C7200  06:38:51.37–06:38:53.29  せっかくならね、もう揃ってたい。
H7684  06:38:51.68–06:38:53.52  せっかくならね、もう揃ってた。
C7201  06:38:53.93–06:38:55.21  それを絶対楽しみにしてる。
C7202  06:38:55.30–06:38:57.22  一番最前線にボスにラプレゼント。
```

#### T06:39

```text
C7203  06:39:00.74–06:39:00.82  オ
C7204  06:39:03.22–06:39:03.46  レ
C7205  06:39:04.90–06:39:05.86  ンジはどうしたの?
H7685  06:39:05.04–06:39:06.48  オレンジはどうしたんだろう。
H7686  06:39:11.41–06:39:15.17  ちょっと待ってくださいね、もう間もなく紫もすぐ来れるとのことなんで。
C7206  06:39:11.46–06:39:11.86  ちょっと待ってくださいね。
C7207  06:39:11.86–06:39:14.66  もう間もなく紫もすぐ来れるとのことなんで。
C7208  06:39:15.70–06:39:17.78  本当にこんな人数でやる予定じゃなかったよ。
C7209  06:39:18.26–06:39:18.50  そう。
H7687  06:39:18.53–06:39:19.17  そう、すいません
C7210  06:39:19.86–06:39:21.38  大事になってしまいましたね。
H7688  06:39:20.13–06:39:22.37  大事になってしまいましたね、これはね。
C7211  06:39:21.38–06:39:21.94  これはね。
C7212  06:39:22.34–06:39:23.22  しょうがありません。
H7689  06:39:22.69–06:39:25.57  しょうがありません、これは、まあ、黒会議やプロ会議?
C7213  06:39:23.30–06:39:23.86  これはまあ。
C7214  06:39:23.94–06:39:25.22  黒会議や黒会議。
H7690  06:39:26.29–06:39:26.53  うん
C7215  06:39:27.30–06:39:28.90  まあ、そんなこともあってもいいでしょう。
H7691  06:39:27.41–06:39:29.33  まあそんなこともあってもいいでしょう。
C7216  06:39:31.34–06:39:31.41  あ、
C7217  06:39:34.86–06:39:35.89  そうそうそう、あらあら。
C7218  06:39:36.62–06:39:39.18  あ、いらっしゃいましたね、紫ギャングのボスさん。
H7692  06:39:36.77–06:39:39.41  あ、いらっしゃいましたね、紫ギャングのボスさん。
C7219  06:39:39.50–06:39:40.70  すいません、お待たせしました。
H7693  06:39:39.73–06:39:40.77  すいません、お待たせしました。
C7220  06:39:41.74–06:39:43.34  こちらへお越しください。
H7694  06:39:42.09–06:39:43.93  こちらへお越しください。
C7221  06:39:47.66–06:39:48.54  そうなんだよ、ボス
C7222  06:39:50.06–06:39:50.22  さん。
C7223  06:39:51.58–06:39:51.98  すごい。
C7224  06:39:54.30–06:39:55.66  写真撮ろう、写真撮ろう。
C7225  06:39:56.62–06:39:58.14  はっ、なんでこの服だった。
H7695  06:39:57.45–06:39:58.41  なんてこの服だった
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 06:40–06:50

[06:40](#t0640) · [06:41](#t0641) · [06:42](#t0642) · [06:43](#t0643) · [06:44](#t0644) · [06:45](#t0645) · [06:46](#t0646) · [06:47](#t0647) · [06:48](#t0648) · [06:49](#t0649)

#### T06:40

```text
C7226  06:40:01.54–06:40:02.42  それではもう
H7696  06:40:01.61–06:40:02.65  じゃそれではもう
H7697  06:40:03.37–06:40:09.21  まあ残り日数も少ないということで、まあやりたい犯罪とかもかぶったら、
C7227  06:40:03.46–06:40:05.30  残り日数も少ないということで
C7228  06:40:06.82–06:40:08.82  やりたい犯罪とかもかぶったら
H7698  06:40:09.21–06:40:12.73  もうなんかこう意図せぬ不幸せを生んでしまうことを
C7229  06:40:10.50–06:40:13.86  意図せぬ不幸せを生んでしまうことを避けるために
H7699  06:40:13.22–06:40:16.66  避けるために、ま、犯罪に素材が足りてないだの、
C7230  06:40:14.42–06:40:18.58  犯罪に素材が足りてないだのうちのギャングはここをやりたいんだ
H7700  06:40:16.66–06:40:21.62  うちのギャングはここをやりたいんだというような話のすり合わせをしようと思いまして。
C7231  06:40:19.06–06:40:21.14  というような話のすり合わせをしようと思いまして
H7701  06:40:23.86–06:40:26.34  はい、ありがとうございます、場を設けていただいて。
C7232  06:40:24.34–06:40:27.30  ありがとうございます場を設けていただいてありがとうございます
H7702  06:40:26.42–06:40:27.30  はいありがとうございます
C7233  06:40:28.34–06:40:30.58  今ちなみにここをクリアしたいみたいな
H7703  06:40:28.58–06:40:30.90  今、ちなみにここをクリアしたいみたいな
C7234  06:40:32.00–06:40:34.24  あるギャングの方ありますか?
H7704  06:40:32.18–06:40:33.30  あるギャングの方
H7705  06:40:34.02–06:40:34.42  ありますか?
C7235  06:40:34.24–06:40:34.64  あります。
H7706  06:40:34.90–06:40:35.06  あります
C7236  06:40:35.44–06:40:36.08  はい、あります。
C7237  06:40:36.96–06:40:40.88  では、じゃあ、青ギャングの方から右回りに行ってもらって、
H7707  06:40:37.06–06:40:41.22  では、じゃあ青ギャングの方から右回りにじゃあ行ってもらって、
C7238  06:40:41.04–06:40:41.92  すり合わせていきましょう。
H7708  06:40:41.22–06:40:41.86  すり合わせていきましょう。
C7239  06:40:42.56–06:40:42.88  はい。
H7709  06:40:42.76–06:40:43.96  はい、確かにうちら
C7240  06:40:43.04–06:40:43.84  確かに、うちら。
C7241  06:40:43.84–06:40:49.44  で、優先順位で言えば、ユニオン、貨物船、
H7710  06:40:45.08–06:40:46.20  優先順位で言えば
H7711  06:40:48.84–06:40:49.56  貨物船
C7242  06:40:50.16–06:40:52.08  ビーズギャング。
C7243  06:40:52.88–06:40:53.52  もういいの、パシ。
C7244  06:40:53.52–06:40:54.40  もういいの、パシ。
C7245  06:40:55.36–06:40:56.08  ありがとうございます。
C7246  06:40:56.64–06:40:59.84  それでは、確かに、うちら、これ話し合うって話してたのに、
H7712  06:40:57.88–06:41:01.08  これ話し合うって話してたのにまだ終わった
```

#### T06:41

```text
C7247  06:41:00.24–06:41:00.96  まだ終わった。
C7248  06:41:03.94–06:41:06.90  終わってから話し合う時間なかったの?
H7713  06:41:04.12–06:41:05.40  終わってから話し合う
H7714  06:41:06.36–06:41:07.16  時間なかったのに。
C7249  06:41:07.30–06:41:07.54  はい。
C7250  06:41:09.38–06:41:11.06  みんな気持ち的にどっちか分かりました。
C7251  06:41:11.62–06:41:12.26  せーの。
C7252  06:41:14.82–06:41:16.74  じゃあ続きましてオレンジギャングお願いします。
H7715  06:41:15.07–06:41:16.91  では続きましてオレンジギャグをお願いします
C7253  06:41:17.30–06:41:18.50  えー、うちは、
H7716  06:41:18.11–06:41:18.99  うちは、
C7254  06:41:19.70–06:41:22.02  えっと、貨物
H7717  06:41:19.95–06:41:20.75  えっと、
H7718  06:41:21.95–06:41:22.43  貨物
C7255  06:41:23.30–06:41:28.66  船、船のやつ、大型の貨物船とユニオンと
H7719  06:41:23.55–06:41:25.23  船船のやつ?
H7720  06:41:25.71–06:41:28.67  大型の貨物船とユニオンと
C7256  06:41:29.70–06:41:31.14  サーバールームです。
H7721  06:41:29.95–06:41:31.23  サーバールームです
C7257  06:41:31.62–06:41:32.18  はいはいはい。
C7258  06:41:34.14–06:41:35.98  ではピンクギャングお願いします。
H7722  06:41:34.27–06:41:35.95  では、ピンクギャングお願いします
C7259  06:41:36.78–06:41:41.10  ユニオンリベンジできんの熱っピンクはえっと
H7723  06:41:37.07–06:41:38.83  ユニオンリベンジできんのあつ
H7724  06:41:39.63–06:41:40.75  あピンクは、えっと
H7725  06:41:41.34–06:41:41.66  えっと
C7260  06:41:42.22–06:41:42.86  ユニオン?
H7726  06:41:42.54–06:41:43.42  ユニオン?
C7261  06:41:43.74–06:41:44.46  うんはい
H7727  06:41:43.98–06:41:44.78  うん、はい
C7262  06:41:45.66–06:41:48.06  を最優先にやりたいって感じですね。
H7728  06:41:45.74–06:41:48.62  を最優先にやりたいって感じですね。
C7263  06:41:49.10–06:41:49.66  はいはいはい。
H7729  06:41:49.26–06:41:50.06  はいはいはい
C7264  06:41:51.74–06:41:52.06  で
H7730  06:41:51.98–06:41:52.30  で
C7265  06:41:53.90–06:41:54.70  赤は
H7731  06:41:54.22–06:41:54.86  赤は
C7266  06:41:55.82–06:41:59.26  サーバールームがやりたいでその次に
H7732  06:41:56.14–06:41:57.10  サーバールーム
H7733  06:41:57.74–06:41:59.82  がやりたいで、その次に、
```

#### T06:42

```text
C7267  06:42:01.10–06:42:02.62  え飛行場か?
H7734  06:42:01.10–06:42:03.26  え、飛行場か?
C7268  06:42:03.89–06:42:05.18  いやパシパシか?
H7735  06:42:04.30–06:42:05.50  パシパシか?
C7269  06:42:05.42–06:42:08.52  あっパシあっありがとうありがとう
H7736  06:42:05.58–06:42:06.94  あ、パシー。
H7737  06:42:07.26–06:42:08.46  あ、ありがたい
C7270  06:42:09.56–06:42:10.68  パシーそして
H7738  06:42:09.74–06:42:10.86  パシー、そして
C7271  06:42:11.96–06:42:13.56  クルーザー順序で言うと
H7739  06:42:12.33–06:42:13.93  クルーザー順序で言うと
H7740  06:42:14.89–06:42:15.69  ですね。
C7272  06:42:15.00–06:42:15.24  ですね。
C7273  06:42:15.64–06:42:16.60  みんな希望あるね。
H7741  06:42:15.85–06:42:17.13  みんな希望あるね。
C7274  06:42:17.48–06:42:20.92  なのでじゃあとなるとユニオンが今被ってるのかな大きく。
H7742  06:42:17.61–06:42:20.65  なので、じゃあ、となるとユニオンが今被ってるのかな、
H7743  06:42:20.65–06:42:21.45  大きく。
C7275  06:42:22.12–06:42:28.19  はいはいでもユニオンで苦い思いしてるからまあどうなんだろうこれはピンクだけがまずユ
H7744  06:42:22.25–06:42:22.57  はい
H7745  06:42:23.61–06:42:26.33  でもユニオンで苦い思いしてるから、まあ、
H7746  06:42:26.33–06:42:28.97  どうなんだろう、これはピンクだけがまずユニオンで
C7276  06:42:28.19–06:42:28.84  ニオンで
C7277  06:42:30.60–06:42:32.76  まあこれ話し合うって後で言ってたからな。
H7747  06:42:30.65–06:42:33.21  まこれ話し合うって後で言ってたからな。
C7278  06:42:33.00–06:42:40.88  えっとオレンジは他の希望がありつつユニオンってことで優先順位的な問題はうちの先生は
H7748  06:42:33.29–06:42:37.45  えっと、オレンジは他の希望がありつつユニオンってことで、
H7749  06:42:37.45–06:42:39.13  優先順位的な問題は
H7750  06:42:39.77–06:42:40.33  どうなんだろう。
C7279  06:42:41.84–06:42:45.12  結構高い2番目とか3番目になるんで全然
H7751  06:42:42.01–06:42:42.57  結構高い。
H7752  06:42:42.81–06:42:45.45  2番目とか3番目になるんで、これで
C7280  06:42:47.28–06:42:54.00  やっていただく分には一応うち1番でありますはいはいはいはいそこが1番と
H7753  06:42:47.37–06:42:48.33  やっていただく分には
H7754  06:42:49.21–06:42:50.89  一応うち1番であります
H7755  06:42:53.21–06:42:54.57  そこが1番と。
H7756  06:42:54.65–06:42:56.49  うんでもまあそこは
C7281  06:42:55.12–06:42:56.24  でもまあそこは
C7282  06:42:57.36–06:43:01.04  全然大丈夫か、時間的に1日あればうんうん
H7757  06:42:57.45–06:43:00.41  全然大丈夫か、時間的に1日あれば。
```

#### T06:43

```text
C7283  06:43:02.64–06:43:07.76  分かりましたであとクルーザーがえっと紫はい、
H7758  06:43:02.81–06:43:05.85  分かりましたで電動のボスあとクルーザーが、
H7759  06:43:05.85–06:43:07.21  あ、えっと、紫。
H7760  06:43:07.53–06:43:10.33  はい、うちクルーザーだけちょっと一部利確なんで。
C7284  06:43:07.76–06:43:13.20  うちクルーザーだけちょっと一部理覚なんでクルーザークオートできたら嬉しいです。
H7761  06:43:10.85–06:43:13.57  ブルーザーコートできたら嬉しいです。
C7285  06:43:14.40–06:43:14.80  なるほど。
H7762  06:43:14.53–06:43:15.57  なるほど。
C7286  06:43:17.92–06:43:18.88  じゃこれは?
H7763  06:43:18.13–06:43:19.49  じゃこれは、
C7287  06:43:20.40–06:43:20.96  まじゃこれ?
H7764  06:43:20.45–06:43:21.57  ま、じゃこれ、
C7288  06:43:23.44–06:43:25.60  自分たちクリアしてんで、そこら辺はま避けて。
H7765  06:43:23.49–06:43:25.73  自分たちクリアしてんで、そこら辺はまあ避けて
C7289  06:43:26.64–06:43:30.24  どっか受注しようと思うのと、まもし時間的に
H7766  06:43:26.69–06:43:28.69  どっか受注しようと思うのと、まあ、もし
H7767  06:43:29.41–06:43:30.21  時間的に
C7290  06:43:30.96–06:43:35.44  この時間取れないとまそのクリアの犯罪申し込めないなどあったら。
H7768  06:43:31.17–06:43:35.97  この時間取れないと、まあ、そのクリアの犯罪申し込めないなどあったら、
C7291  06:43:36.64–06:43:40.64  ま、ギャング同士連絡を取り合ってま電話なり交渉など。
H7769  06:43:36.77–06:43:39.33  まあ、ギャング同士連絡を取り合って、まあ、
H7770  06:43:39.33–06:43:41.01  電話なり交渉など。
C7292  06:43:41.08–06:43:41.48  して
H7771  06:43:41.52–06:43:41.76  して
C7293  06:43:43.88–06:43:46.12  円滑にこう犯罪が取れるようにしていけたらなとな
H7772  06:43:44.00–06:43:46.80  円滑に、こう、犯罪が取れるようにしていけたらなと。
C7294  06:43:47.24–06:43:50.84  るほどはいダークチャットみたいなの作りますか?
H7773  06:43:47.44–06:43:47.84  なるほど
H7774  06:43:49.20–06:43:50.96  チャットみたいなの作りますか?
C7295  06:43:51.32–06:43:54.52  まあ確かにまあボスのチャット作ってもいいかもしれない
H7775  06:43:51.44–06:43:54.80  ま、確かに、ま、ボスのチャット作ってもいいかもしれない。
C7296  06:43:56.20–06:44:02.92  はい多分そうしましょうはいでえっと素材とかもやってたらなくなっていくと思うんで
H7776  06:43:56.24–06:43:57.68  はい、多分そうしましょう。
H7777  06:43:58.16–06:44:03.12  はいで、えっと、ま、素材とかも、ま、やってたらなくなっていくと思うんで
```

#### T06:44

```text
C7297  06:44:06.04–06:44:07.40  困ってるギャングとか
H7778  06:44:06.24–06:44:08.24  困ってるギャングとかってあったりしますか?
C7298  06:44:10.44–06:44:14.20  うちはまあダイヤがちょっとあれば嬉しいなって感じですね
H7779  06:44:10.52–06:44:14.76  お、うち、うちは、ま、ダイヤがちょっとあれば嬉しいなって感じですね。
C7299  06:44:15.78–06:44:19.86  うちは特にないけど、アーマーがあれば嬉しいです。
H7780  06:44:16.04–06:44:20.36  うちは特にないけど、アーマーがあれば嬉しいです。
C7300  06:44:21.22–06:44:21.46  はい。
H7781  06:44:21.32–06:44:21.88  はい。
C7301  06:44:21.86–06:44:26.02  あ、同じくうちもアーマーかなと思います。
H7782  06:44:21.96–06:44:24.28  あ、同じくうちもアーマー
H7783  06:44:24.92–06:44:26.20  かなって思います。
C7302  06:44:26.82–06:44:27.06  はい。
H7784  06:44:27.00–06:44:27.64  はい。
C7303  06:44:27.86–06:44:28.74  うち何が必要。
H7785  06:44:27.96–06:44:29.32  うち何が必要?
C7304  06:44:29.86–06:44:30.74  ダイヤが必要。
H7786  06:44:30.12–06:44:30.44  ダイヤが
C7305  06:44:30.82–06:44:32.50  ダイヤとダイヤ。
H7787  06:44:31.16–06:44:34.36  ダイヤとダイヤダイヤカーボンファイバー鋼鉄
C7306  06:44:32.50–06:44:34.18  ダイヤカーボンファイバー鋼鉄。
C7307  06:44:35.13–06:44:35.78  ピンクはどうですか。
H7788  06:44:35.32–06:44:35.96  ピンクはどうですか?
C7308  06:44:35.78–06:44:36.26  大丈夫。
H7789  06:44:36.04–06:44:36.36  大丈夫?
C7309  06:44:36.26–06:44:38.26  ダイヤカーボンファイバー鋼鉄経験者。
H7790  06:44:36.52–06:44:38.76  ダイヤカーボンファイバー鋼鉄経験者。
H7791  06:44:40.69–06:44:41.97  あダイヤ
C7310  06:44:40.74–06:44:41.78  えっと、ダイヤ。
C7311  06:44:42.98–06:44:46.82  ダイヤカーボンファイバー鋼鉄経験。
H7792  06:44:43.33–06:44:43.89  ダイヤ
H7793  06:44:44.53–06:44:47.09  カーボンファイバー鋼鉄経験者
C7312  06:44:48.68–06:44:49.24  経験者?
H7794  06:44:48.85–06:44:49.49  経験者?
C7313  06:44:49.40–06:44:50.04  経験者?
H7795  06:44:49.57–06:44:50.21  経験者?
C7314  06:44:51.56–06:44:56.28  もう一回聞きますねすいませんダイヤカーボンファイバー鋼鉄
H7796  06:44:51.65–06:44:52.93  もう1回聞きますね、すいません。
H7797  06:44:53.01–06:44:54.77  ダイヤカーボンファイバー
H7798  06:44:55.89–06:44:56.29  鋼鉄
C7315  06:44:57.56–06:44:58.28  経験者
H7799  06:44:57.73–06:44:58.45  経験者
C7316  06:44:59.32–06:44:59.72  なるほど
H7800  06:44:59.41–06:45:00.61  なるほどはい
```

#### T06:45

```text
C7317  06:45:02.28–06:45:06.44  経験者なるほど経験者経験者まあそれはちょっと
H7801  06:45:02.37–06:45:04.13  経験者なるほど経験者
H7802  06:45:04.77–06:45:09.25  経験者まそれはちょっと今のところ多分協力できなさそうなんで、
C7318  06:45:07.08–06:45:11.40  今のところ多分協力できなさそうなんでできるところになったらそれはもうおいおい
H7803  06:45:09.25–06:45:10.29  できるところになったら。
H7804  06:45:10.58–06:45:12.98  ま、それはもうおいおい連絡いただいて。
C7319  06:45:11.88–06:45:13.08  連絡いただいてはい
H7805  06:45:13.06–06:45:16.74  はいはい変な僕らだから追い詰められてる状況ありがとうございますじゃあ
C7320  06:45:19.64–06:45:23.58  変な空気にするのおもろいちょっと作って。
H7806  06:45:19.94–06:45:20.90  把握したので。
H7807  06:45:20.98–06:45:23.62  変な空気にすんのチャット作って
C7321  06:45:24.38–06:45:25.42  ちょっと今作りました。
H7808  06:45:24.82–06:45:26.02  今作りました。
H7809  06:45:26.18–06:45:26.98  あ、ありがとう。
C7322  06:45:26.38–06:45:26.94  ありがとう。
C7323  06:45:27.09–06:45:27.66  じゃあそれに。
H7810  06:45:27.22–06:45:27.70  じゃあそれに
C7324  06:45:28.14–06:45:31.66  コード1228今日の日付でパスワード設定してないです。
H7811  06:45:28.34–06:45:32.02  コード1228今日の日付でパスワード設定しないです。
C7325  06:45:31.98–06:45:32.30  はい。
H7812  06:45:32.10–06:45:32.42  はい
C7326  06:45:32.78–06:45:36.06  122828OK。
H7813  06:45:33.06–06:45:33.70  1 2
H7814  06:45:34.34–06:45:37.70  2828 okこれボスだけでいいんですよ、
C7327  06:45:36.14–06:45:37.42  え、これってボスだけいいんですよ。
C7328  06:45:37.50–06:45:37.74  多分。
H7815  06:45:37.70–06:45:38.26  多分。
C7329  06:45:38.30–06:45:39.10  うん、多分多分。
H7816  06:45:38.34–06:45:39.22  うん、多分多分。
C7330  06:45:39.34–06:45:40.46  1228日付。
C7331  06:45:40.62–06:45:41.42  気づくかな?
H7817  06:45:40.85–06:45:42.85  気づくかな、これ大丈夫かな?
C7332  06:45:41.42–06:45:42.22  これ大丈夫かな?
C7333  06:45:43.10–06:45:46.46  あの、ディスコの方が確かにみんな見る。
H7818  06:45:43.25–06:45:45.97  あの、ディスコの方が確かにみんな
C7334  06:45:46.46–06:45:47.98  そうじゃあディスコにしましょう。
H7819  06:45:47.17–06:45:47.97  じゃあディスコにしましょう
C7335  06:45:47.98–06:45:48.46  じゃあ。
C7336  06:45:49.66–06:45:50.54  携帯でもそれも。
H7820  06:45:53.33–06:45:55.97  絶対ダメだからすいません、あの、携帯の使い方わかんなかった
C7337  06:45:55.00–06:45:56.04  使い方わかんなかった。
C7338  06:45:56.20–06:45:58.20  それだけ言っちゃダメです。
H7821  06:45:57.73–06:45:58.61  ことやばい
C7339  06:45:58.20–06:45:59.00  やばい。
```

#### T06:46

```text
C7340  06:46:01.64–06:46:02.84  そんな言われてやるしかないじゃないですか。
H7822  06:46:01.73–06:46:02.69  そんなん言われてよろしくない
C7341  06:46:03.80–06:46:05.00  ね、ちょっとね、おしゃれだもんね。
H7823  06:46:04.13–06:46:05.09  ちょっとね、おしゃれだもんね
C7342  06:46:06.64–06:46:08.41  わかるディスコもね、全然便利だけどね。
H7824  06:46:06.77–06:46:08.69  わかる、ディスコもね、全然便利だけどね。
C7343  06:46:09.53–06:46:10.33  みんな見れますしね。
C7344  06:46:10.73–06:46:12.25  あ、ラブメッセージありがとうございます。
H7825  06:46:10.90–06:46:12.82  あ、ラブメッセージありがとうございます。
C7345  06:46:16.25–06:46:17.04  まあ、やりとりね。
H7826  06:46:16.34–06:46:17.22  ま、やり取りね。
C7346  06:46:17.45–06:46:19.05  今後はこれでやりとりするということで。
H7827  06:46:17.62–06:46:19.54  今後はこれでやり取りするということで。
C7347  06:46:19.45–06:46:20.57  えっと、オッケーです。
H7828  06:46:19.62–06:46:20.58  えっと、オッケーです。
C7348  06:46:20.57–06:46:22.65  え、今後はディスコードでのやりとりで。
H7829  06:46:20.66–06:46:22.82  え、今後はディスコードでのやり取りです。
C7349  06:46:23.21–06:46:24.97  はい、ディスコードのやりとり。
H7830  06:46:23.54–06:46:23.78  はい。
H7831  06:46:24.02–06:46:25.06  ディスコードのやり取り
C7350  06:46:25.69–06:46:28.41  えっと、最後申請じゃ、お願いしてもいいですか。
H7832  06:46:27.06–06:46:28.58  申請じゃあお願いしてもいいですか?
C7351  06:46:28.86–06:46:30.06  はい、させていただきます。
H7833  06:46:28.90–06:46:30.42  はい、出させていただきます。
H7834  06:46:31.30–06:46:32.82  着替え始めた急に。
C7352  06:46:33.74–06:46:37.26  じゃあ、これ時間も残り10分なのでね、これで解散といたしますか。
H7835  06:46:34.18–06:46:37.38  これ時間も残り10分なのでね、これで解散といたしますか。
C7353  06:46:38.53–06:46:41.82  はい、それでは、この街を生きるギャングとして、
H7836  06:46:39.43–06:46:39.83  それでは
H7837  06:46:40.47–06:46:42.15  この街を生きるギャングとして
C7354  06:46:42.94–06:46:43.58  最後まで
H7838  06:46:43.11–06:46:43.91  最後まで
C7355  06:46:46.38–06:46:47.26  遊んでいきましょうか。
H7839  06:46:46.47–06:46:47.91  遊んでいきましょうか。
C7356  06:46:52.06–06:46:52.94  よろしくお願いします。
C7357  06:46:53.26–06:46:53.98  ありがとうございました。
C7358  06:46:53.98–06:46:54.70  すいませんでした。
C7359  06:46:54.70–06:46:55.26  すいませんでした。
C7360  06:46:55.74–06:46:56.62  すいませんでした。
C7361  06:46:57.42–06:46:58.22  すいませんで
```

#### T06:47

```text
C7362  06:47:00.06–06:47:00.22  した。
C7363  06:47:03.38–06:47:03.70  ちゃん。
C7364  06:47:08.18–06:47:09.54  え、うはちゃんもかわいい。
H7840  06:47:08.51–06:47:10.11  うーはちゃんもかわいい。
C7365  06:47:10.18–06:47:10.82  かわいい。
H7841  06:47:10.59–06:47:10.91  かわいい
C7366  06:47:10.82–06:47:11.38  かわいかった。
C7367  06:47:11.94–06:47:12.26  うん。
C7368  06:47:14.58–06:47:17.62  え、てか、全部犯罪終わったんでしょ?
H7842  06:47:14.67–06:47:15.31  えてか
H7843  06:47:16.11–06:47:17.95  全部犯罪終わったんでしょ?
C7369  06:47:18.18–06:47:19.30  ねえ、そう。
H7844  06:47:18.43–06:47:20.83  ねそうおめでとう。
C7370  06:47:19.54–06:47:20.10  おめでとう。
C7371  06:47:21.06–06:47:23.22  すごいやん、めっちゃすごい。
H7845  06:47:21.47–06:47:22.99  すごいやん、めっちゃすごい
C7372  06:47:24.42–06:47:28.82  そう、なんかね、上手な大人の人たちがね、
H7846  06:47:25.31–06:47:28.91  なんかねうん上手な大人の人たちがね
C7373  06:47:29.46–06:47:31.54  すごい作戦とか考えてくれてたの。
H7847  06:47:29.55–06:47:31.95  すごい作戦とか考えてくれてたの。
C7374  06:47:31.94–06:47:35.38  いやいや、でも、ディリムちゃんも活躍したんじゃないの、
H7848  06:47:32.03–06:47:35.63  いやいやでもりむちゃんも活躍したんじゃないの、
C7375  06:47:35.38–06:47:36.34  やっぱ、ヘリ?
H7849  06:47:35.63–06:47:36.43  やっぱヘリ?
C7376  06:47:37.28–06:47:39.20  ヘリだったりヘリじゃなかったり。
H7850  06:47:38.20–06:47:39.48  たりヘリじゃなかったり
C7377  06:47:39.68–06:47:40.64  あ、でも結構。
C7378  06:47:40.64–06:47:44.80  大型はね、割とね、もう地上でも頑張ってた。
H7851  06:47:40.92–06:47:41.72  大型はね
H7852  06:47:42.52–06:47:43.16  割とね
H7853  06:47:43.80–06:47:45.16  地上でも頑張ってた
C7379  06:47:45.44–06:47:45.92  えら。
C7380  06:47:46.88–06:47:47.68  え、うるなちゃんは。
H7854  06:47:47.16–06:47:47.96  うるなちゃんは?
C7381  06:47:48.64–06:47:50.72  うちは今結構地上かな。
H7855  06:47:49.00–06:47:51.08  うちは今結構地上かな
C7382  06:47:51.60–06:47:53.36  あ、でもそうだよね。
H7856  06:47:52.76–06:47:53.88  そうだよねなんか
C7383  06:47:53.52–06:47:53.76  なんかさ、
C7384  06:47:54.80–06:47:57.84  あの初めてギャングでヘリやるんだけど。
H7857  06:47:54.84–06:47:57.80  あの初めてギャングでヘリをやるんだけど
C7385  06:47:58.32–06:48:01.04  なんか警察ほど、なんだろう。
H7858  06:47:58.44–06:47:59.32  なんか警察
H7859  06:47:59.96–06:48:01.80  ほどなんだろうヘリ
```

#### T06:48

```text
C7386  06:48:01.44–06:48:04.32  ヘリの台数が少ないじゃん。
H7860  06:48:03.00–06:48:05.64  の台数が少ないじゃんあ、そうだね
C7387  06:48:04.80–06:48:05.76  あ、そうだね。
C7388  06:48:06.64–06:48:09.36  だから全然地上もね、味わえてね。
H7861  06:48:06.76–06:48:09.32  だから全然地上もね味わえてね
C7389  06:48:09.90–06:48:17.18  結構おもろいよねえっ面白い面白いいや分かるでも程よくヘリもさせてくれて
H7862  06:48:09.92–06:48:11.84  それ、結構おもろいよね。
H7863  06:48:11.92–06:48:13.20  え、面白い、面白い。
H7864  06:48:13.28–06:48:13.92  いや、わかる
H7865  06:48:14.72–06:48:19.60  よほどよくヘリもさせてくれて、それもまた楽しいんだよね。
C7390  06:48:17.82–06:48:22.30  それもまた楽しいんだよここからは何何かゆるっと犯罪回すの?
H7866  06:48:19.84–06:48:22.72  ここからは何なんかゆるっと犯罪回すの?
C7391  06:48:23.18–06:48:27.42  そうあのうちのギャングのまだひよっこたちが
H7867  06:48:23.36–06:48:27.52  そう、あのうちのギャングのまだひよっこたちが
C7392  06:48:28.47–06:48:28.62  その
H7868  06:48:28.64–06:48:28.96  その
C7393  06:48:29.66–06:48:30.78  何だろうメインになって
H7869  06:48:29.76–06:48:35.44  なんだろうメインになって、小型の犯罪とかやってたりするよ。
C7394  06:48:32.06–06:48:35.02  新型の犯罪とかやってたりするよ
C7395  06:48:35.34–06:48:40.06  ああはいはい大人たちで一周終わったからみたいな感じでそうそうそうそうなるほどね
H7870  06:48:35.52–06:48:38.48  ああ、はいはい、大人たちで一周終わったからみたいな感じ?
H7871  06:48:39.07–06:48:41.39  あ、なるほどねめっちゃいいじゃん
C7396  06:48:40.30–06:48:46.14  めっちゃいいじゃん作戦考えたりとかしてうん中型成功させようとしてる。
H7872  06:48:42.03–06:48:43.79  作戦考えたりとかして
H7873  06:48:44.67–06:48:46.27  中型成功させようとはしてる
C7397  06:48:46.54–06:48:47.50  あ、いいね。
H7874  06:48:47.07–06:48:47.47  いいね
C7398  06:48:48.30–06:48:50.30  めっちゃ、めっちゃいいね。
H7875  06:48:48.67–06:48:52.91  めっちゃめっちゃいいねえいいでしょいい2周目過ごしてる
C7399  06:48:50.78–06:48:51.42  え、いいでしょう。
C7400  06:48:51.42–06:48:52.78  いい二週目過ごしてる。
C7401  06:48:52.78–06:48:53.42  うん。
C7402  06:48:53.90–06:48:55.26  いいわ、ヘリ一人なんだよね。
H7876  06:48:54.43–06:48:55.39  ヘリ1人なんだよね
C7403  06:48:55.82–06:48:56.62  あ、そうなん。
H7877  06:48:56.03–06:48:58.67  あ、そうなんヒリつくね1台は。
C7404  06:48:57.02–06:48:58.62  ひびつくね、一台は。
C7405  06:48:58.62–06:48:59.34  ひびつくよ。
C7406  06:48:59.34–06:49:00.86  報告もやばいしね。
H7878  06:48:59.63–06:49:00.99  報告もやばいしね
```

#### T06:49

```text
C7407  06:49:01.74–06:49:03.82  報告もなかなか慣れてなくて。
H7879  06:49:01.95–06:49:04.67  報告もなかなか慣れてなくてうん
C7408  06:49:04.06–06:49:04.54  うん。
C7409  06:49:05.26–06:49:07.74  でも、うらちゃんのおかげ、おかげで。
H7880  06:49:05.47–06:49:07.87  でもウランちゃんのお金おかげで
C7410  06:49:07.98–06:49:08.30  うん。
C7411  06:49:08.78–06:49:09.98  あの北とかね。
H7881  06:49:09.15–06:49:11.63  あの北とかね、東西南北がね。
C7412  06:49:09.98–06:49:11.34  東西南北がね。
C7413  06:49:11.42–06:49:12.46  そうそうそうそう。
H7882  06:49:11.71–06:49:12.59  そうそうそう暑
C7414  06:49:13.26–06:49:14.78  そう、え、マジでありがとう。
H7883  06:49:13.55–06:49:15.15  そう、え、マジでありがとう。
C7415  06:49:15.16–06:49:17.96  いやいやマジで嬉しいわまだ覚えててくれて
H7884  06:49:15.23–06:49:18.43  いやいや、マジで嬉しいわ、まだ覚えててくれて。
H7885  06:49:19.07–06:49:20.27  いや、覚えてるよ。
C7416  06:49:19.08–06:49:23.00  いや覚えてるよでも全制覇おめでとう頑張ってね2周目もうん
H7886  06:49:20.51–06:49:23.47  でも、全身はおめでとう、頑張ってね、2周目も。
C7417  06:49:23.64–06:49:29.88  うなちゃん頑張ってねありがとうほなねまたねバイバイ
H7887  06:49:23.79–06:49:25.31  うん、うなちゃん頑張ってね。
H7888  06:49:25.39–06:49:26.27  ありがとう。
H7889  06:49:26.43–06:49:28.03  ほなね、またね。
H7890  06:49:28.51–06:49:29.15  バイバイ。
H7891  06:49:29.23–06:49:29.71  バイバイ
C7418  06:49:31.40–06:49:34.12  バイバイバイと言いつつ同じ入れ口にね
H7892  06:49:31.63–06:49:33.23  バイと言いつつ、同じ
H7893  06:49:33.87–06:49:34.75  にね。
C7419  06:49:36.12–06:49:37.00  バイバイお嬢
H7894  06:49:36.35–06:49:36.99  バイバイ。
C7420  06:49:39.48–06:49:39.56  お
H7895  06:49:39.74–06:49:40.54  お嬢。
C7421  06:49:40.68–06:49:43.08  姉様がいないわ先生あお
H7896  06:49:40.86–06:49:42.54  お姉様がいないわ。
C7422  06:49:44.12–06:49:45.64  姉様いた
H7897  06:49:44.38–06:49:45.90  先生あ、お姉様いた。
H7898  06:49:45.98–06:49:46.86  ああ、そうだった、ごめんね。
C7423  06:49:46.84–06:49:50.84  リリムちゃんと喋ってた普通に普通に赤ギャングの人かと思った。
H7899  06:49:47.02–06:49:48.54  リリムちゃんと喋ってた。
H7900  06:49:48.62–06:49:51.34  普通に、普通に赤ギャングの人かと思った。
C7424  06:49:52.28–06:49:53.88  イリムちゃんと着替え大会してた。
H7901  06:49:52.46–06:49:54.46  リリムちゃんと着替え大会してた。
C7425  06:49:58.92–06:49:59.40  いけー!
H7902  06:49:59.26–06:50:00.22  行け!
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 06:50–07:00

[06:50](#t0650) · [06:51](#t0651) · [06:52](#t0652) · [06:53](#t0653) · [06:54](#t0654) · [06:55](#t0655) · [06:56](#t0656) · [06:57](#t0657) · [06:58](#t0658) · [06:59](#t0659)

#### T06:50

```text
C7426  06:50:01.56–06:50:03.48  ナイスアタックナイスアタックナイスアタック。
H7903  06:50:01.74–06:50:03.58  ナイスアタック、ナイスアタック、ナイスアタック
H7904  06:50:05.34–06:50:07.58  お嬢吹いてる、煙吹いてる。
C7427  06:50:05.72–06:50:07.24  煙吹いてる煙吹いてる。
C7428  06:50:08.04–06:50:10.28  こいつ煙吹いてる相手煙煙吹いてるぞ。
H7905  06:50:08.21–06:50:09.01  こいつ煙吹いてる。
H7906  06:50:09.09–06:50:10.69  相手煙吹いてるぞ。
C7429  06:50:10.76–06:50:10.92  や
H7907  06:50:10.77–06:50:11.49  意味わかんない。
H7908  06:50:11.57–06:50:13.09  なんでうち起きてんだろうこれ
C7430  06:50:12.28–06:50:12.36  ば
C7431  06:50:13.80–06:50:14.12  い。
H7909  06:50:14.05–06:50:16.13  やめろこれやばい。
C7432  06:50:14.20–06:50:14.44  や
C7433  06:50:16.36–06:50:16.84  ばい。
H7910  06:50:16.45–06:50:16.93  やばい
C7434  06:50:17.56–06:50:18.92  ダウンしてる。
H7911  06:50:18.37–06:50:19.49  ダウンしてる。
C7435  06:50:20.58–06:50:21.86  痛い痛い
H7912  06:50:20.77–06:50:21.25  痛い
C7436  06:50:23.54–06:50:28.74  何でこんな出血が止まらないやばい急がないと死ぬ
H7913  06:50:23.65–06:50:26.77  なんでこんな出血が止まらない。
H7914  06:50:26.85–06:50:28.45  やばい、急がないと。
H7915  06:50:28.53–06:50:29.01  死ぬ
C7437  06:50:30.18–06:50:30.98  死ぬる
H7916  06:50:30.61–06:50:31.01  死ぬ
C7438  06:50:32.42–06:50:35.70  覚悟が見たい
H7917  06:50:32.77–06:50:34.05  覚悟が
H7918  06:50:35.17–06:50:37.25  見たい。
C7439  06:50:38.10–06:50:39.78  見てないんだよな見た?
H7919  06:50:38.21–06:50:39.01  見てないんだよな。
H7920  06:50:39.67–06:50:40.39  見た?
C7440  06:50:40.42–06:50:46.66  見たおもろいかったえっ何か歌舞伎映画ちょっと深いっていったらあれなんだけど歌舞
H7921  06:50:40.63–06:50:41.35  見た。
H7922  06:50:41.83–06:50:42.95  おもろいかった。
H7923  06:50:43.11–06:50:46.47  え、なんか歌舞伎映画ちょっと深いって言ったらあれなんだけど、
H7924  06:50:46.47–06:50:48.79  歌舞伎って、こう、結構その
C7441  06:50:46.66–06:50:48.66  伎ってこう結構その
C7442  06:50:49.94–06:50:50.98  襲名制度かな?
H7925  06:50:50.31–06:50:54.15  周明制度がさ、自分の息子とかに襲名させたりする
C7443  06:50:51.32–06:50:53.96  自分の息子とかに襲名させたりする。
C7444  06:50:54.60–06:50:55.40  うんはいはいはい。
H7926  06:50:54.95–06:51:00.55  はいはいはいあそこら辺の話を理解するまでちょっとかかったんだよない何の映画?
C7445  06:50:55.40–06:50:58.52  あそこら辺の話を理解するまでちょっとかかっちゃったんだよ。
C7446  06:50:58.92–06:51:00.04  何何の映画?
```

#### T06:51

```text
C7447  06:51:00.60–06:51:01.08  国宝?
H7927  06:51:00.79–06:51:01.51  国宝?
C7448  06:51:01.40–06:51:02.36  ああ。
H7928  06:51:01.59–06:51:02.07  ああ
C7449  06:51:03.08–06:51:03.88  見てないんだよな。
H7929  06:51:03.19–06:51:04.87  見てないんだよお前はなんか
C7450  06:51:03.88–06:51:05.96  国宝はなんか爆弾の。
H7930  06:51:05.51–06:51:06.15  爆弾の
C7451  06:51:09.72–06:51:10.92  医療崩壊させてやる。
H7931  06:51:10.01–06:51:11.45  医療崩壊させてやる。
C7452  06:51:11.16–06:51:12.44  ちょっとちょっともや。
H7932  06:51:11.53–06:51:13.69  ちょっと、ちょっと、もうや回復してくれ
C7453  06:51:14.44–06:51:15.24  ここでも一人。
H7933  06:51:14.57–06:51:15.29  ここでも1人
C7454  06:51:15.80–06:51:17.64  ここでも一人死ぬ。
H7934  06:51:15.93–06:51:16.81  ここでも1人して
C7455  06:51:17.64–06:51:18.92  死ぬ。
H7935  06:51:18.65–06:51:20.25  運んでもらえありました、分かりました。
C7456  06:51:18.92–06:51:20.12  あ、わかりましたわかりました。
C7457  06:51:20.12–06:51:20.60  はいはい。
H7936  06:51:20.33–06:51:20.65  はいはい。
C7458  06:51:20.60–06:51:21.08  ありがとうございます。
H7937  06:51:20.73–06:51:21.53  ありがとうございます。
C7459  06:51:22.36–06:51:22.68  ありがとう!
H7938  06:51:22.49–06:51:24.33  ありがとう、早ありがとう!
C7460  06:51:23.08–06:51:23.40  よ
H7939  06:51:24.41–06:51:24.81  起こせ!
C7461  06:51:24.44–06:51:24.68  こせ!
C7462  06:51:24.68–06:51:25.08  よこせ!
H7940  06:51:25.21–06:51:26.41  起こせと思ってたおお、
C7463  06:51:26.52–06:51:26.76  よし
H7941  06:51:27.45–06:51:28.33  よこせ!
C7464  06:51:29.24–06:51:29.88  よしよしよし。
H7942  06:51:29.29–06:51:31.29  よしよしよしよし、お大事に!
C7465  06:51:30.12–06:51:30.68  お大事に!
C7466  06:51:31.40–06:51:31.96  ありがとうございました。
H7943  06:51:31.45–06:51:35.29  ありがとうございました。
C7467  06:51:33.80–06:51:34.84  いやいや、生き返ってます。
C7468  06:51:37.72–06:51:39.48  もうここに乗ってよ、最初から。
H7944  06:51:38.31–06:51:39.75  ここに乗ってよ、最初から
H7945  06:51:41.67–06:51:43.11  えっていうかユニオン
C7469  06:51:41.72–06:51:43.24  え、ていうか、ユニオン
C7470  06:51:44.68–06:51:45.24  熱っ。
H7946  06:51:44.87–06:51:45.03  熱
C7471  06:51:47.16–06:51:48.28  ユニオンなんだな。
H7947  06:51:47.27–06:51:48.47  ユニオンなんだな
C7472  06:51:49.88–06:51:51.08  ユニオン熱い。
H7948  06:51:50.15–06:51:52.95  ユニオン暑いユニオンリベンジしたかった
C7473  06:51:51.24–06:51:52.52  ユニオンリベンジしたかった。
C7474  06:51:53.80–06:51:55.40  なんか、どこやりたい?
H7949  06:51:53.91–06:51:58.23  なんかどこやりたいとかってより時間のすり合わせ
C7475  06:51:56.06–06:51:58.06  とかってより時間のすり合わせ。
C7476  06:51:59.90–06:52:01.18  だよね、多分きっと。
H7950  06:51:59.99–06:52:01.59  だよね、多分きっと。
```

#### T06:52

```text
C7477  06:52:01.50–06:52:03.98  まあ、そうだね、多分メインはそうだったと思う。
H7951  06:52:01.67–06:52:04.31  まそうだね、多分メインはそうだったと思う。
C7478  06:52:04.46–06:52:05.66  こうやって別にさ。
H7952  06:52:04.63–06:52:06.95  これって別にさスルーでいいのかな
C7479  06:52:08.06–06:52:13.42  え、なんかめっちゃ極端に言ったら、全ギャングユニオンが続いてもいいってことでしょう。
H7953  06:52:08.07–06:52:09.35  えなんかめっちゃ
H7954  06:52:10.17–06:52:13.61  極端に言ったら、全ギャングユニオンが続いてもいいってことでしょ
C7480  06:52:13.98–06:52:14.54  別に。
H7955  06:52:14.25–06:52:17.37  別にちょっとあれだけど、警察側からすると
C7481  06:52:15.02–06:52:17.02  ちょっとあれだけど、警察側からすると。
C7482  06:52:19.34–06:52:22.22  まあ、そういうかぶりも避けようってことか。
H7956  06:52:20.09–06:52:22.81  そういうかぶりも避けようってことか。
C7483  06:52:26.60–06:52:29.48  予約ができないのよ、たぶんユニオン。
H7957  06:52:26.81–06:52:27.61  予約ができないのよ。
H7958  06:52:27.61–06:52:32.73  多分ユニオンがむずい時結構ビビりながら現場自体にクールがあるのか。
C7484  06:52:29.48–06:52:30.68  結構ビビりすぎて。
C7485  06:52:30.68–06:52:32.68  現場自体にクールがあるのか。
C7486  06:52:32.68–06:52:33.80  もっとビビりすぎて。
H7959  06:52:33.29–06:52:36.41  要はユニオンが出てタイムにある時ってユニオンの
C7487  06:52:33.80–06:52:36.76  ユニオンが出てるタイムにあるときってユニオンの。
C7488  06:52:37.00–06:52:38.60  でもなんかビビりすぎても。
H7960  06:52:37.45–06:52:38.01  予約はできない。
H7961  06:52:38.45–06:52:38.77  すぎても
C7489  06:52:38.60–06:52:40.76  ああ、なるほど。
C7490  06:52:40.76–06:52:42.92  え、2時間後のユニオンとかも無理なんだ。
H7962  06:52:41.25–06:52:43.01  2時間後のユニオンとかも無理なんだ。
C7491  06:52:43.00–06:52:44.52  照明に見えないんだよ。
H7963  06:52:43.25–06:52:48.69  照明ユニオン見えないけど、俺だってさ、ビビりすぎてさ
C7492  06:52:44.84–06:52:46.12  ビビりすぎて。
C7493  06:52:46.12–06:52:48.52  いや、俺だってさ、ビビりすぎてさ。
H7964  06:52:49.33–06:52:49.97  終わった?
C7494  06:52:49.96–06:52:52.44  やっぱクラウンのさ、一応立てるじゃん、あの側面にさ、
H7965  06:52:50.13–06:52:52.05  やっぱクラウンのさ、あの、一応立てるじゃん、
H7966  06:52:52.05–06:52:54.37  あの側面でさ、あの、塀に。
C7495  06:52:52.44–06:52:53.88  あの塀に。
C7496  06:52:55.00–06:52:55.32  うん。
H7967  06:52:55.01–06:52:57.57  うん、あ、た、立たなかったの、1回も怖いから。
C7497  06:52:55.72–06:52:56.92  立たなかったもん、一回も怖いから。
C7498  06:52:58.06–06:52:59.82  俺が死んだらガチでやばいと思って。
H7968  06:52:58.21–06:53:00.13  俺が死んだらガチでやばいと思って。
```

#### T06:53

```text
C7499  06:53:00.06–06:53:01.18  あ、まあまあ、一人しかいないし。
H7969  06:53:00.21–06:53:01.33  あ、まあまあ1人しかいない。
H7970  06:53:01.41–06:53:03.33  うん、そうそうそうそうそう。
C7500  06:53:01.66–06:53:02.94  そうそうそうそうそう。
C7501  06:53:03.66–06:53:06.38  だからね、もう絶対に立たないようにして、
H7971  06:53:03.81–06:53:07.01  だからね、もう絶対に立たないようにして打ってた、
C7502  06:53:06.46–06:53:07.66  打ってた、打てるやつ全部。
H7972  06:53:07.01–06:53:07.81  打てるやつだ、全部。
C7503  06:53:08.22–06:53:09.34  先生、これ。
H7973  06:53:08.59–06:53:09.55  先生、これ
C7504  06:53:09.34–06:53:09.74  はいはいはい。
C7505  06:53:10.06–06:53:11.02  ユニオン見る。
H7974  06:53:10.27–06:53:11.23  ユニオン見る?
C7506  06:53:11.58–06:53:11.97  今日。
H7975  06:53:11.71–06:53:12.03  今日
C7507  06:53:11.97–06:53:12.22  はい
C7508  06:53:13.26–06:53:13.50  はいはい。
C7509  06:53:13.90–06:53:15.98  今スタッシュにはね、千七百個あったよ。
H7976  06:53:14.03–06:53:16.35  今スタッシュにはね、1700個あったよ、
C7510  06:53:16.14–06:53:16.46  ダイヤ。
H7977  06:53:16.35–06:53:16.75  ダイヤ
C7511  06:53:17.18–06:53:18.22  僕は。
H7978  06:53:17.79–06:53:21.07  をえそんなんの今でみんなちらっとこうか僕ね、
C7512  06:53:18.22–06:53:18.78  え、そんなんで、今。
H7979  06:53:21.07–06:53:22.03  明日早くて。
C7513  06:53:21.90–06:53:24.38  まあ、そうね、いける人はやるのかな。
H7980  06:53:22.11–06:53:24.75  まあそうね、行ける人はやんのかな。
C7514  06:53:24.78–06:53:27.02  まあ、どっちかっていうと、金井さんっていうよりは。
H7981  06:53:24.83–06:53:29.79  ま、どっちかっていうと、かえさんっていうよりは別に経験者以
C7515  06:53:27.42–06:53:34.29  別に経験者以外だしな配置とかってどういう風に考えた方がいいですか?
H7982  06:53:29.79–06:53:30.75  外だしな。
H7983  06:53:30.83–06:53:32.19  え、配置とかって
H7984  06:53:32.99–06:53:34.51  どういう風に考えた方がいいですか?
C7516  06:53:34.29–06:53:39.10  その前決めた時は奥と渋春が結構考えちゃって、
H7985  06:53:34.59–06:53:34.67  その
H7986  06:53:35.31–06:53:38.11  前前決めた時は、僕と渋春が結構考え
H7987  06:53:38.73–06:53:41.29  ちゃって、なんかあんまな雰囲気。
C7517  06:53:39.10–06:53:42.70  なんかあんまな感じで終わっちゃったんですけど。
H7988  06:53:41.37–06:53:43.21  あんまな感じで終わっちゃったんですけど。
C7518  06:53:43.34–06:53:46.70  えっとねーベースだけじゃあ作るわ寝る前に。
H7989  06:53:43.53–06:53:44.33  えっとね、
H7990  06:53:45.13–06:53:46.81  ベースだけじゃ作るわ、寝る前に。
C7519  06:53:46.78–06:53:47.58  あ、わかりましたわかりました。
H7991  06:53:46.89–06:53:47.77  あ、わかりましたわかりました。
H7992  06:53:47.85–06:53:52.33  で、みんなは、えっと、四つ又の構造を、
C7520  06:53:48.14–06:53:51.82  みんなはえっと四股の構造を
C7521  06:53:53.18–06:53:53.74  四股
H7993  06:53:53.45–06:53:53.93  四つ又
C7522  06:53:55.50–06:54:01.18  チューブあと高速横のなんか入りと出をちょっと見てほしいかな。
H7994  06:53:55.85–06:53:56.73  チューブ。
H7995  06:53:56.81–06:54:01.45  あと高速横のなんか入りと出をちょっと見てほしいかな。
```

#### T06:54

```text
H7996  06:54:01.53–06:54:02.01  その間に。
C7523  06:54:01.68–06:54:03.20  うん分かりました
H7997  06:54:02.09–06:54:03.37  うん、わかりました
C7524  06:54:04.96–06:54:06.80  四股中部高速?
H7998  06:54:05.13–06:54:07.21  四つ又中部高速?
C7525  06:54:07.84–06:54:09.60  の四股を
H7999  06:54:08.01–06:54:09.69  の四つ又を。
H8000  06:54:10.31–06:54:10.47  うん
C7526  06:54:10.96–06:54:11.60  守る
H8001  06:54:11.19–06:54:11.59  守る
C7527  06:54:13.20–06:54:15.76  守らないは多分なくてうん
H8002  06:54:13.51–06:54:15.27  守らないは多分なくて。
H8003  06:54:15.43–06:54:20.55  うん、まとはいえ、その話すタイミングとか絶対出てくるから、
C7528  06:54:17.20–06:54:20.32  とはいえ離すタイミングとか絶対出てくるから、
C7529  06:54:20.32–06:54:26.08  その後ろに下がる動きと後ろに下がった時点でラークが後ろを助けてあげる動きをする必
H8004  06:54:20.55–06:54:25.51  その後ろに下がる動きと、後ろに下がった時点でラークが後ろを助けてあげる動
H8005  06:54:25.51–06:54:27.11  きをする必要があるから、
C7530  06:54:26.08–06:54:26.64  要があるから
C7531  06:54:28.08–06:54:28.72  そこを見て
H8006  06:54:28.23–06:54:29.19  そこを見て
C7532  06:54:30.64–06:54:34.80  で、えっとヘリを4台か5台申請したいかぐらいかな?
H8007  06:54:30.79–06:54:35.43  で、えっと、ヘリを4台か5台申請したいかぐらいかな。
C7533  06:54:35.84–06:54:36.32  うんうんうん。
C7534  06:54:38.64–06:54:39.84  四大五大申請。
H8008  06:54:38.93–06:54:40.13  4代5台申請。
C7535  06:54:40.08–06:54:41.52  え、俺も中行くんだよね、多分。
H8009  06:54:40.21–06:54:42.05  え、俺も中行くんだよね、多分。
C7536  06:54:42.00–06:54:47.68  えっと、稲見はちょっと特殊だけど、稲見はヘリが出せるように外にいるかも。
H8010  06:54:42.13–06:54:48.05  えっと、稲見はちょっと特殊だけど、稲見はヘリが出せるように外にいるかも。
C7537  06:54:48.00–06:54:48.72  出さないだけで。
H8011  06:54:48.13–06:54:49.41  出さないだけで。
C7538  06:54:49.36–06:54:51.84  あ、もう控えといていいんだ、俺も最初は。
H8012  06:54:49.57–06:54:50.85  あ、もう控えと
H8013  06:54:50.93–06:54:51.89  いていいんだ、俺も最初は。
C7539  06:54:51.84–06:54:56.48  どっちかっていうと、ラーク寄りの、にラークにくっついてる人。
H8014  06:54:51.97–06:54:56.69  どっちかっていうと、ラークよりのにラークにくっついてる人
H8015  06:54:57.33–06:55:01.57  オッケーで、必要だったら稲見も中に今ヘリ云々よりも脱出ができなかったら、
C7540  06:54:58.08–06:54:59.60  で、必要だったら稲見も中に行く。
C7541  06:54:59.60–06:55:01.92  今ヘリうんぬんよりも脱出ができなかったら稲見がいて、
```

#### T06:55

```text
H8016  06:55:01.57–06:55:04.37  稲見がいて外にいてヘリ待ってても仕方ないじゃん。
C7542  06:55:02.08–06:55:04.08  外にいてヘリ待ってても仕方ないじゃん。
C7543  06:55:04.40–06:55:05.12  はいはいはいはい。
H8017  06:55:04.53–06:55:07.33  はいはいはいぐらいの状況だったらラークから稲見がへ、
C7544  06:55:05.12–06:55:07.20  ぐらいの状況だったらラークから稲見がへ、
C7545  06:55:07.20–06:55:07.52  その。
H8018  06:55:07.33–06:55:07.41  その
C7546  06:55:07.84–06:55:15.12  後ろ取りに合流してうわそれやっべえなで一応4台申請する組が全員ヘリを持っとこうかな
H8019  06:55:08.15–06:55:11.51  後ろに合流してうえそれやっべーな。
H8020  06:55:11.59–06:55:15.51  で、一応4台申請する組が全員ヘリを持っとこうかな
C7547  06:55:16.16–06:55:21.36  じゃあヘリ乗りがめっちゃ必要になるってことだよねうん違うヘリを4台申請して使わない
H8021  06:55:16.55–06:55:19.03  ヘリ乗りがめっちゃ必要なってことだよね。
H8022  06:55:19.11–06:55:21.91  うん、違うヘリを4台申請して使わない。
C7548  06:55:22.00–06:55:24.96  あっなるほどああメイズ?
H8023  06:55:22.23–06:55:23.19  あ、なるほど
H8024  06:55:24.63–06:55:29.83  メイズあやユニオンユニオンあユニオンか要はヘリがいっぱい出るけど、
C7549  06:55:25.76–06:55:31.27  いや違うユニオンあユニオンか要はヘリがいっぱい出るけどユニオンってさ屋上を取るもな
H8025  06:55:29.83–06:55:33.83  ユニオンってさ、屋上を取るもなければさあまるも絶対見るわけじゃん、
C7550  06:55:31.27–06:55:34.64  ければさサーマルも絶対見るわけじゃんずっとうん
H8026  06:55:33.83–06:55:34.15  ずっと
C7551  06:55:34.96–06:55:39.44  ヘリが5あっきのゲリがヘリが5台でようが10台でようがこっちがヘリ出したなら関
H8027  06:55:35.11–06:55:35.99  そのヘリが
H8028  06:55:36.71–06:55:39.67  ヘリがヘリが5台でようが10台でようがこっちがヘリだしなら関係ないんだよ。
C7552  06:55:39.44–06:55:41.04  係ないんだよはいはいはい。
H8029  06:55:40.35–06:55:40.83  うん、はいはい
C7553  06:55:41.60–06:55:46.08  で、向こうがヘリを多くやったら、その時はあの地上が減るから、
H8030  06:55:41.71–06:55:44.59  で、向こうがヘリを多くやったら、その時は、
H8031  06:55:44.59–06:55:49.23  あの、地上が減るから、そこのあれを送らせたい地上の対策を。
C7554  06:55:46.56–06:55:49.04  そこのあれを遅らせたい地上の対策を
C7555  06:55:49.28–06:55:53.28  申請してしてるからといってこっちも乗らなきゃいけないわけじゃないってことね。
H8032  06:55:49.31–06:55:51.31  ま、申請してしてるからといって、
H8033  06:55:51.31–06:55:53.47  こっちも乗らん乗んなきゃいけないわけじゃないってことね。
C7556  06:55:53.44–06:55:55.20  そうし、必要があれば乗る。
H8034  06:55:53.79–06:55:55.71  惜しい必要があれば乗る。
C7557  06:55:55.76–06:55:58.16  それはあくまで金持ちが出れてからの話かも。
H8035  06:55:55.95–06:55:58.43  それはあくまで金持ちが出れてからの話かも。
C7558  06:55:58.56–06:55:59.28  はいはいはいはい。
H8036  06:55:58.67–06:55:59.15  はいはいはい
```

#### T06:56

```text
C7559  06:56:01.92–06:56:04.40  これさ、配置はライオットなくなったけど、
H8037  06:56:01.95–06:56:04.67  これさ、配置はライオットなくなったけど、
C7560  06:56:04.40–06:56:06.08  配置は変わんないってことで大丈夫?
H8038  06:56:04.67–06:56:07.23  配置は変わんないってことで大丈夫オッケー
C7561  06:56:06.08–06:56:06.40  変わんない。
C7562  06:56:07.92–06:56:09.76  変わんないけど、ちょっとベース変えるかな。
H8039  06:56:08.03–06:56:09.95  変わんないけど、ちょちょっとベース変えるかな。
C7563  06:56:10.40–06:56:12.56  確かにちょっと変わるよね、四つまた守るから。
H8040  06:56:10.63–06:56:11.75  確かに、ちょっと変わるね。
H8041  06:56:11.83–06:56:12.71  スマホまるから。
H8042  06:56:13.19–06:56:15.99  人多くしたい、ちょっとこっち人少なくしたいみたいなのは、
C7564  06:56:13.68–06:56:15.84  ちょっとこっち人少なくしたいみたいなのは、
C7565  06:56:15.84–06:56:19.76  なんかその、なんだろう、みんなの現場行ったみたいな感じで決めていく。
H8043  06:56:15.99–06:56:17.11  なんかそのフレなんだろう
H8044  06:56:17.75–06:56:21.51  みんなの現場行ったみたいで決めていい了解オッケー
C7566  06:56:20.24–06:56:21.68  了解、OK。
H8045  06:56:22.31–06:56:22.71  というか。
C7567  06:56:22.88–06:56:24.88  はい、ありがとうございます。
H8046  06:56:23.03–06:56:25.11  はい、ありがとうございます。
C7568  06:56:25.12–06:56:26.24  マジでありがとう。
H8047  06:56:25.43–06:56:26.63  マジでありがとう。
H8048  06:56:26.71–06:56:27.03  ありがとう。
C7569  06:56:26.96–06:56:27.92  本当にありがとう。
H8049  06:56:27.19–06:56:28.47  本当にありがとうございます。
C7570  06:56:28.32–06:56:31.36  サーバー終わって4時には渡せると思うから。
H8050  06:56:28.55–06:56:31.75  サーバー終わって、4時には渡せると思うから。
C7571  06:56:31.84–06:56:32.64  はい。
H8051  06:56:31.91–06:56:32.47  はい。
H8052  06:56:32.55–06:56:33.19  はい。
C7572  06:56:33.12–06:56:33.60  OK。
H8053  06:56:33.35–06:56:33.75  オッケ
H8054  06:56:33.75–06:56:34.47  ー。
C7573  06:56:36.48–06:56:38.08  かなえさん、いつもありがとう。
H8055  06:56:36.55–06:56:38.23  金さん、いつもありがとう。
C7574  06:56:38.08–06:56:39.04  いやー、うれしい。
H8056  06:56:38.31–06:56:40.23  いや、嬉しい。
C7575  06:56:39.60–06:56:40.16  ありがとうございます。
C7576  06:56:40.96–06:56:44.48  マジで、右も左も分からない。
H8057  06:56:41.27–06:56:43.03  マジで右も左も
H8058  06:56:43.99–06:56:44.31  分から
C7577  06:56:44.58–06:56:47.30  わかる前に金谷さんがいてくれてよかった。
H8059  06:56:45.27–06:56:45.67  ない前に
H8060  06:56:46.31–06:56:47.99  金井さんがいてくれてよかった。
C7578  06:56:48.10–06:56:48.58  確かに。
H8061  06:56:48.31–06:56:49.11  確かに。
H8062  06:56:49.27–06:56:49.67  うん
C7579  06:56:50.26–06:56:52.42  右と左を教えてくれてありがとう。
H8063  06:56:50.47–06:56:52.71  右と左を教えてくれてありがとう。
C7580  06:56:53.06–06:56:58.09  知りたかったりしたら別に時間言ってくれたら合わせるだけ合わせるから遅い時間とか早い
H8064  06:56:53.35–06:56:57.75  知りたかったりしたら別に時間言ってくれたら合わせるだけ合わせるから遅い時間とか
H8065  06:56:57.91–06:57:01.03  早い時間とかでも、ま、ちょっと明日は僕稽古あって、
C7581  06:56:58.09–06:56:58.82  時間とかでも。
C7582  06:56:58.82–06:57:02.98  まあちょっと明日僕稽古あって帰り多分9時とかになっちゃうんだけど朝から。
```

#### T06:57

```text
H8066  06:57:01.03–06:57:03.75  帰り多分9時とかになっちゃうんだけど、朝からうんうんうん
C7583  06:57:02.98–06:57:03.86  うんうんうん。
C7584  06:57:04.58–06:57:06.10  から明日は昼入れないんだけど。
H8067  06:57:04.63–06:57:06.63  から明日は昼入れないんだけど、
C7585  06:57:07.14–06:57:10.34  まあ明日前半は中型とかね。
H8068  06:57:07.27–06:57:10.47  まあ明日前半は週型とかね。
C7586  06:57:10.90–06:57:11.30  うん。
H8069  06:57:11.11–06:57:15.27  うんやって後半でユニオンやれればって感じか。
C7587  06:57:11.62–06:57:14.58  やって後半でユニオンやれればって感じか。
H8070  06:57:15.91–06:57:17.03  うん、せや。
C7588  06:57:16.10–06:57:16.42  せや!
C7589  06:57:17.14–06:57:17.46  オッケー。
H8071  06:57:17.27–06:57:17.99  ok。
C7590  06:57:18.02–06:57:20.18  ちょっとどうしてもみんなも自分で見てもらう人だけど、
H8072  06:57:18.15–06:57:20.39  ちょっとどうしてもみんなも自分で見てもらう必要あるけど、
C7591  06:57:20.18–06:57:21.78  一旦ユニオンだけを見せよう。
H8073  06:57:20.39–06:57:22.07  一旦ユニオンだけを見据えよう。
H8074  06:57:22.15–06:57:22.79  もうそうだ
C7592  06:57:22.34–06:57:22.58  はい。
H8075  06:57:23.67–06:57:25.03  しないかもしれないけど。
C7593  06:57:25.46–06:57:28.74  今日のパシは座学もしてたのもあって、なんか2回ぐらいしてたじゃん。
H8076  06:57:25.51–06:57:27.91  でも今日のパシは座学もしてたのもあって、
H8077  06:57:27.91–06:57:29.19  なんか2回ぐらいしてたじゃん。
H8078  06:57:29.27–06:57:31.35  ザックそうだってめっちゃスムーズで良かった
C7594  06:57:29.46–06:57:29.70  そうですね。
C7595  06:57:29.94–06:57:31.15  めっちゃスムーズでよかった。
H8079  06:57:32.47–06:57:34.87  無線らしい無線がマジで良かった。
C7596  06:57:33.22–06:57:34.42  無線がマジでよかった。
C7597  06:57:34.82–06:57:35.14  よかった。
H8080  06:57:35.03–06:57:35.35  良かった
C7598  06:57:36.98–06:57:39.14  無線はね、特にマジダメの無線よかったね。
H8081  06:57:37.11–06:57:39.19  無線はね、特にマジ以外の無線良かったね。
C7599  06:57:39.78–06:57:40.58  かなりフィードバック。
H8082  06:57:40.13–06:57:41.17  かなり確かに。
C7600  06:57:40.58–06:57:40.82  確かに。
C7601  06:57:41.54–06:57:45.06  もう俺が言うまでもなく、もうヘリの位置をめちゃくちゃ言ってくれてたから。
H8083  06:57:41.65–06:57:45.65  もう俺が言うまでもなく、もうヘリの位置をめちゃくちゃ言ってくれてたから。
C7602  06:57:45.78–06:57:46.82  マジでありがたい。
H8084  06:57:47.09–06:57:52.29  首も強かったし、中も強かったよ、全部もう最高!
C7603  06:57:48.60–06:57:51.72  仲も強かったよ、全部もう最高!
C7604  06:57:52.84–06:57:53.40  ナイ
H8085  06:57:53.17–06:57:53.49  完璧
H8086  06:57:54.29–06:57:55.09  ナイス!
C7605  06:57:54.59–06:57:54.68  ス!
C7606  06:57:56.84–06:57:57.72  ありがとうございます。
H8087  06:57:57.01–06:57:57.73  ありがとうございます。
H8088  06:57:57.81–06:57:59.25  渋春、ありがとう。
```

#### T06:58

```text
C7607  06:58:01.00–06:58:02.84  めっちゃちょうどいい感じに終わった。
H8089  06:58:01.33–06:58:03.33  めっちゃちょうどいい感じに終わった。
C7608  06:58:08.44–06:58:09.80  お疲れさまでした。
H8090  06:58:08.61–06:58:10.13  お疲れ様でした。
C7609  06:58:16.76–06:58:18.68  確かに全然混戦しなかったもんね。
H8091  06:58:16.91–06:58:19.23  確かに全然混戦しなかったもんね。
C7610  06:58:19.16–06:58:19.72  それはそう。
H8092  06:58:19.31–06:58:20.27  そりゃそう。
C7611  06:58:26.90–06:58:27.94  やばいあ落ちた
H8093  06:58:26.99–06:58:27.55  やばいね。
H8094  06:58:27.63–06:58:28.67  あ、落ちた。
C7612  06:58:29.22–06:58:30.74  急にパソコン固まったと思ったら
H8095  06:58:29.47–06:58:31.39  急パソコン固まったと思ったら。
C7613  06:58:32.82–06:58:33.38  疲れた
H8096  06:58:33.15–06:58:33.95  疲れた。
C7614  06:58:35.70–06:58:38.58  緊張すると疲れるわ緊張したくないい
H8097  06:58:35.87–06:58:37.63  緊張すると疲れるわ。
H8098  06:58:37.71–06:58:39.07  緊張したくない。
C7615  06:58:42.02–06:58:43.46  つも居残り居
H8099  06:58:42.28–06:58:43.40  いつも居残り
C7616  06:58:44.90–06:58:46.34  残りしてる時
H8100  06:58:45.16–06:58:46.92  居残りしてる時の方
C7617  06:58:47.46–06:58:48.50  の方が多いか?
H8101  06:58:47.96–06:58:49.16  が多いか?
C7618  06:58:50.98–06:58:51.14  でも
H8102  06:58:51.08–06:58:51.24  でも
H8103  06:58:52.68–06:58:57.80  まうちらこの全員で座学しようみたいなのはなかったから、
C7619  06:58:52.82–06:58:58.32  うちらのこの全員で座学しようみたいなのはなかったから今日から
H8104  06:58:57.96–06:59:02.60  今日から結構その座の時間来る人多くなるんじゃないかな。
C7620  06:58:58.96–06:59:02.00  結構その座学の時間来る人多くなるんじゃないかな。
```

#### T06:59

```text
C7621  06:59:09.84–06:59:10.24  多分。
H8105  06:59:09.96–06:59:10.44  多分
C7622  06:59:12.40–06:59:16.32  これってなんかさ vcrごとに結構違うから、
H8106  06:59:12.74–06:59:16.58  これってなんかさ、vcrごとに結構違うから、
C7623  06:59:16.32–06:59:18.16  その回ごとにどれぐらい。
H8107  06:59:16.58–06:59:22.02  その回ごとにどれぐらいこの配信外の時間も使ってやるかみたいな、
C7624  06:59:18.16–06:59:23.04  この配信外の時間も使ってやるかみたいな人によっても違うし。
H8108  06:59:22.02–06:59:23.62  人によっても違うし。
H8109  06:59:29.70–06:59:33.62  そう、強制する、人に強制したりするものじゃないから
C7625  06:59:29.84–06:59:33.44  強制する人に強制したりするものじゃないから
C7626  06:59:36.40–06:59:43.12  あれだったけど、なんか今日なんかすごいなんていうの俗に言う腹割りみたいな起きたから
H8110  06:59:36.50–06:59:40.18  あれだったけど、なんか今日なんかすごいなんて言うの、
H8111  06:59:40.18–06:59:42.10  俗に言う腹割りみたいな。
H8112  06:59:42.86–06:59:43.50  起きたから
C7627  06:59:48.16–06:59:51.04  そうやろうみたいななるんじゃないかな
H8113  06:59:48.30–06:59:51.58  そうやろうみたいな、なるんじゃないかな。
H8114  06:59:54.94–06:59:56.22  そう、忙しい人もいるからね。
C7628  06:59:54.96–06:59:59.36  忙しい人もいるからねだってさ6時からやってたらこの時点で9時間配信してんだよ
H8115  06:59:56.30–07:00:00.06  だってさ、6時からやってたら、この時点で9時間配信してんだよ。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)

### 07:00–07:03:07.94

[07:00](#t0700) · [07:01](#t0701) · [07:02](#t0702) · [07:03](#t0703)

#### T07:00

```text
C7629  07:00:04.04–07:00:05.32  時期も時期だし。
H8116  07:00:04.38–07:00:05.90  時期も時期だし。
C7630  07:00:23.72–07:00:24.60  終わりますか。
H8117  07:00:23.91–07:00:25.19  終わりますか。
C7631  07:00:29.24–07:00:30.76  では明日、文字だ。
H8118  07:00:29.35–07:00:31.19  では、明日、文字だ。
C7632  07:00:31.08–07:00:33.80  右先アジトの鍵もらうの忘れないようにしないと。
H8119  07:00:31.27–07:00:34.55  右先アジトの鍵もらうの忘れないようにしないと。
C7633  07:00:34.54–07:00:39.02  うち外に出た瞬間頭にあえ待ってうちそういえば逃げ先アジト
H8120  07:00:34.71–07:00:37.67  うち外に出た瞬間、頭に、あ、え、待って。
H8121  07:00:37.75–07:00:39.35  うち、そういえば逃げ先アジト
C7634  07:00:40.14–07:00:41.98  の番号とか余裕で忘れたわ。
H8122  07:00:40.15–07:00:42.39  の番号とか、余裕で忘れたわ。
C7635  07:00:43.82–07:00:45.10  てか鍵持ってねえわ。
H8123  07:00:43.96–07:00:45.48  てか鍵持ってねえわ
C7636  07:00:46.38–07:00:47.02  ってなってたもん。
H8124  07:00:46.44–07:00:47.64  ってなってたもん。
C7637  07:00:48.46–07:00:50.14  ああ、どうしよう。
H8125  07:00:48.60–07:00:50.60  あ、あ、どうしよう。
C7638  07:00:51.18–07:00:52.62  帰り道わからないってなって。
H8126  07:00:51.40–07:00:53.08  帰り道分からないってなって
C7639  07:00:52.62–07:00:52.86  て
C7640  07:00:54.62–07:00:57.26  か、まだ生きてる人どんぐらいいるんだろう?
H8127  07:00:54.68–07:00:57.96  てか、まだ生きてる人どんぐらいいるんだろうみたいな。
C7641  07:00:57.26–07:00:57.74  みたいな。
C7642  07:00:57.74–07:01:01.02  全然警察パシマいなかったけど、どうしようみたいな。
H8128  07:00:58.04–07:01:01.64  全然警察パ島いなかったけど、どうしようみたいな。
```

#### T07:01

```text
C7643  07:01:02.86–07:01:05.42  いそう、なんかこれ出れんだみたいになってた。
H8129  07:01:03.08–07:01:05.88  そう、なんかこれ出れんだみたいになってた。
C7644  07:01:06.22–07:01:08.54  出た後のこと考えてなかったみたいな。
H8130  07:01:06.36–07:01:08.68  出た後のこと考えてなかったみたいな。
C7645  07:01:08.62–07:01:12.70  もう出る前のもう前準備とかさ、出る前のことを
H8131  07:01:08.84–07:01:11.40  もう出る前のもう前準備とかさ。
H8132  07:01:12.06–07:01:13.10  出る前のことを
C7646  07:01:13.82–07:01:16.86  考えすぎてて、出た後のことマジで考えてなくて。
H8133  07:01:14.06–07:01:17.50  考えすぎてて、出た後のことマジで考えてなくて、
C7647  07:01:18.22–07:01:19.02  あってなったもん。
H8134  07:01:18.38–07:01:19.18  あってなったもん。
C7648  07:01:19.02–07:01:20.62  出れた時にあ待って出る。
H8135  07:01:19.18–07:01:23.26  出れた時に、あ、待って、出る、出た後のこと考えてなかったわってなってた。
C7649  07:01:20.62–07:01:22.62  出た後のこと考えてなかったわってなってた。
C7650  07:01:36.60–07:01:38.92  優しくもなんかそのままピューって逃げちゃっても。
H8136  07:01:36.70–07:01:39.50  よそしくもなんかそのままピューって逃げちゃっても、
C7651  07:01:39.40–07:01:44.44  ああ、そこに自分がいたらもしかしたら助けてあげれた命があったのかもしれない。
H8137  07:01:39.50–07:01:43.34  あそこに自分がいたら、もしかしたら助けてあげれた命があっ
H8138  07:01:43.71–07:01:46.03  あったのかもしれないみたいななってもやだな
C7652  07:01:44.44–07:01:46.28  みたいななっても嫌だな。
C7653  07:01:46.76–07:01:47.48  どうしようかな。
H8139  07:01:46.99–07:01:47.87  どうしようかな
C7654  07:01:48.44–07:01:50.92  街中のアリジとわからんしなってなってたわ。
H8140  07:01:48.67–07:01:51.31  街中のあり地と分からんしなって感じたわ
C7655  07:01:53.48–07:01:54.28  まあ明日聞こう。
H8141  07:01:53.79–07:01:54.51  明日聞こう。
C7656  07:01:54.44–07:01:56.04  明日聞くの忘れないようにしないと。
H8142  07:01:54.59–07:01:56.75  明日聞くの忘れないようにしないと。
```

#### T07:02

```text
H8143  07:02:05.71–07:02:07.79  ということでね、終わります。
C7657  07:02:05.72–07:02:06.28  ということでね。
C7658  07:02:06.68–07:02:07.00  終わります。
C7659  07:02:09.56–07:02:11.88  え、うにゃんさん、きょんさんありがとう。
H8144  07:02:09.71–07:02:12.03  え、うにゃんさん、きょんさんありがとう。
C7660  07:02:11.88–07:02:15.64  みどんさん、オキシドール大魔神さん、風亭さんありがとう。
H8145  07:02:12.11–07:02:13.15  みどんさん。
H8146  07:02:13.88–07:02:15.88  オキスロライマジさん、フーテさんありがとう。
C7661  07:02:15.64–07:02:18.20  ドドーさん、リリリさん、にゃんちゃさんありがとう。
H8147  07:02:15.96–07:02:18.44  ドドさん、リリさん、ニャンチさん、ありがとう。
C7662  07:02:18.20–07:02:21.40  ストッちゃん、親頭さん、造船所さん、ちいさんありがとう。
H8148  07:02:18.52–07:02:20.92  ストちゃん、エガシアさん、造船所さん、ちさん、
H8149  07:02:20.92–07:02:21.72  ありがとう。
C7663  07:02:21.96–07:02:24.04  バビスケさん、ショックさん、チームオカッチャさん、
H8150  07:02:22.04–07:02:24.20  バビスケさん、ショックさん、チームおかっちゃさん、
C7664  07:02:24.04–07:02:25.08  コイチさんありがとう。
H8151  07:02:24.20–07:02:25.08  こいつさん、ありがとう。
C7665  07:02:25.08–07:02:26.76  ブスコさん、カスパ、ありがとうございます。
H8152  07:02:25.24–07:02:25.80  ぶつこさん、カ
H8153  07:02:25.88–07:02:26.92  スト、ありがとうございます。
C7666  07:02:26.76–07:02:27.56  ありがとう。
H8154  07:02:27.00–07:02:27.80  ありがとう。
C7667  07:02:29.32–07:02:30.84  あれ、あ、今日競馬?
H8155  07:02:29.40–07:02:32.68  あれ、あ、今日競馬あったのか、大きい、あり、
C7668  07:02:31.08–07:02:32.20  あったのか、おっきい。
C7669  07:02:32.20–07:02:33.32  あり、有馬記念?
H8156  07:02:32.68–07:02:33.88  有馬記念?
C7670  07:02:34.04–07:02:34.52  ってやつか。
H8157  07:02:34.04–07:02:34.68  ってやつか。
C7671  07:02:34.60–07:02:35.80  おすわけありがとうございます。
H8158  07:02:34.76–07:02:35.96  お裾分けありがとうございます。
C7672  07:02:35.80–07:02:36.36  ありがとう。
H8159  07:02:36.04–07:02:36.84  ありがとう。
C7673  07:02:36.92–07:02:39.96  チームオカッチャさん、マローンさん、スピピさんありがとう。
H8160  07:02:37.16–07:02:39.48  チームおかっちゃさん、マロンさん、スピさん、
H8161  07:02:39.48–07:02:40.12  ありがとう。
C7674  07:02:39.96–07:02:41.56  坂太郎さん、ケケさん。
H8162  07:02:40.20–07:02:41.32  坂太郎さん、ケ
H8163  07:02:41.32–07:02:41.88  ケさん。
C7675  07:02:42.26–07:02:44.10  ネクストさん、ジズニーネさんありがとう。
H8164  07:02:42.52–07:02:44.28  ネクストさん、実にいいねさん、ありがとう。
C7676  07:02:44.10–07:02:45.06  アキナさんありがとう。
H8165  07:02:44.36–07:02:45.56  明菜さん、ありがとう。
C7677  07:02:45.54–07:02:47.06  タナキさんもありがとう。
H8166  07:02:45.64–07:02:47.32  たぬきさんもありがとう。
C7678  07:02:49.54–07:02:52.90  アキナさん、ジズンちゃん、マスク様、サキさん、
H8167  07:02:49.56–07:02:53.00  え、明菜さん、ザンちゃん、マスク、さまさきさん、
C7679  07:02:52.90–07:02:54.26  スパチャありがとうございました。
H8168  07:02:53.08–07:02:55.24  そばちゃん、ありがとうございましたということで
C7680  07:02:54.90–07:02:55.22  ということで、
C7681  07:02:56.42–07:02:57.22  終わります。
H8169  07:02:56.52–07:02:57.32  終わります。
C7682  07:02:57.22–07:02:58.74  今日はちゃんと寝て、
H8170  07:02:57.40–07:02:59.16  今日はちゃんと寝て、
```

#### T07:03

```text
C7683  07:03:00.66–07:03:04.18  明日は早めに来れるようにします。
H8171  07:03:00.76–07:03:01.40  明日は
H8172  07:03:02.04–07:03:04.52  早めに取れるようにします。
C7684  07:03:04.58–07:03:05.46  お疲れ様でした。
H8173  07:03:04.84–07:03:05.72  お疲れ様でした。
C7685  07:03:05.78–07:03:06.50  また明日。
H8174  07:03:06.04–07:03:06.68  また明日。
C7686  07:03:06.58–07:03:07.14  ほんなんね。
H8175  07:03:06.76–07:03:07.88  ほなね、バイバイ。
C7687  07:03:07.14–07:03:07.94  バイバーイ。
```

[↑ Original subtitle timeline](#e-index)　·　[↑ All differences in both directions](#c-index)　·　[↑ Contents](#review-top)
