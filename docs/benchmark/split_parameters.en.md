# Japanese ASR segmentation: comma threshold and minimum remaining length

## Executive summary

This report evaluates character-based clause splitting in CrispASR for Japanese-to-Traditional-Chinese live translation. It uses the Japanese livestream ASR transcript in [`split_parameters/split_parameters.txt`](split_parameters/split_parameters.txt).

The recommended configuration for this workload is **18 / 5 / 42**.

| Parameter | Recommended | Practical range | Counting method |
| --- | ---: | --- | --- |
| Minimum length before a comma split | **18** | 17–18 | Exclude punctuation and whitespace |
| Minimum remaining length after a comma split | **5** | 4–5 | Exclude punctuation and whitespace |
| Maximum segment length | **42** | Keep the existing value | Include punctuation and whitespace |

A minimum remaining length of 5 protects tails of **1–4 content characters** and allows tails of 5 or more. This recommendation uses a simple minimum-length condition, with no exception based on whether the combined segment fits within 42 characters.

With the original 20-character threshold, the text simulation produces 631 comma splits and 48 length-limit splits. The 18 / 5 configuration produces 498 comma splits and 46 length-limit splits. This is a 21.1% reduction in comma splits while also avoiding two length-limit splits. The 17 / 5 configuration is an alternative when earlier submission and avoiding length-limit splits matter more.

The recommendation is based on text segmentation simulation and qualitative semantic review. It is **not a measured PLaMo 3 translation-error rate, end-to-end latency benchmark, or reproduction of CrispASR's audio-aligned segmentation**.

## 1. Background and evaluation criterion

The original CrispASR clause boundary condition is:

```cpp
const bool clause_end =
    split_on_punct && max_len <= 0 && chars >= 20 &&
    is_clause_break_at(mapped.text, u.begin) > 0;
```

The original character count includes punctuation and whitespace. A comma-heavy utterance can therefore reach the threshold with less actual linguistic content than an utterance containing few commas.

A minimum remaining length prevents some short tails from being submitted as separate translation requests. The goal is to preserve meaning, particularly important information such as:

- The actor or source of a statement.
- The intended action, negation, quantity, or scope.
- The relationship between a modifier and the preceding clause.
- The intended interpretation of an ambiguous word or phrase.

A short or grammatically dependent segment is not automatically harmful. Japanese spoken language frequently contains delayed subjects, inverted word order, discourse markers, and appended locations or time expressions. If the translations on either side of the comma convey the same meaning when read together, the split is acceptable. Previous source segments supplied as translation context can also help the model resolve the relationship.

The qualitative review uses three severity categories.

| Category | Description | Protection priority |
| --- | --- | --- |
| A | Meaning is essentially unchanged and the two translations are readily understandable together. | Low |
| B | The split introduces awkwardness or minor ambiguity that is readily resolved using context. | Usually low |
| C | The split may materially change the interpretation of an actor, action, scope, modifier, negation, or sentence intent. | High |

The categories are used to interpret representative examples. A full corpus-wide annotation with severity counts was not performed.

### An acceptable split

The following example was supplied with actual PLaMo 3 split-translation outputs.

```text
いや、回収班もね、そのドローンが持ってきてくれるんだよ、
その金持ち小屋に。
```

The supplied combined translation and separate translations are:

| Mode | Traditional Chinese output |
| --- | --- |
| Combined | 回收組也是,那架無人機會幫忙送到那個有錢人的小屋去。 |
| First segment, PLaMo 3 | 不，回收小組也是，那台無人機會把它送來喔， |
| Second segment, PLaMo 3 | 在那棟富人小屋裡。 |

Both readings communicate that the drone delivers something to the rich person's cabin. There is a minor directional difference in the isolated locative expression, but the overall meaning remains understandable to a viewer. The eight-content-character tail `その金持ち小屋に` does not warrant protection under the chosen evaluation criterion.

Apart from this user-supplied example, the Chinese translations in this report are illustrative human-language assessments or possible mistranslations. They are not additional outputs obtained by running PLaMo 3.

## 2. Dataset and simulation methodology

### Dataset

| Item | Count |
| --- | ---: |
| Nonempty ASR segments | 8,328 |
| Reconstructed text blocks | 7,685 |
| Blocks included in the simulation | 7,684 |
| Excluded blocks | 1 (119 characters) |

The TXT contains segmented ASR text without timestamps. Because the pre-segmentation buffers are unavailable, reconstruction is approximate.

### Reconstruction and split rules

1. Read the nonempty lines, strip surrounding whitespace, and retain their order.
2. Join a line to its successor when the former ends with `、` and contains at least 20 characters, including punctuation and whitespace. Preserve all other original boundaries. This reverses likely comma splits while retaining other observed boundaries.
3. Exclude the anomalous 119-character reconstructed block, as in the preceding analysis.
4. Within each reconstructed block, scan forward from the current segment start. Split at the first Japanese comma satisfying both the minimum preceding length and the minimum remaining length.
5. If there is no eligible comma within 42 raw Unicode characters, simulate a split at character 42 when the block continues. Reset the preceding length after each split.
6. Count internal comma splits and length-limit splits. An original block ending at a comma does not itself count as an additional split.

For the alternative counting method, a content character is any Unicode code point that is neither whitespace nor in a Unicode punctuation category (general category beginning with `P`). The maximum length remains 42 raw Unicode code points.

The remaining length is measured from after the candidate comma to the end of the reconstructed block in this simulation. In production, the intended scope is the current sentence or confirmed ASR block, whichever ends first. Later independent sentences should not satisfy the current sentence's minimum remaining length. The simulation does not reproduce token boundaries, acoustic pauses, timestamp alignment, or special boundary handling in CrispASR.

### Baseline distribution without minimum-tail protection

Using a minimum preceding content length of 18, the following counts describe the remaining text at eligible comma boundaries.

| Remaining content characters | All candidate tails | Tails ending in `。`, `?`, or `!` |
| ---: | ---: | ---: |
| 1 | 3 | 2 |
| 2 | 58 | 36 |
| 3 | 34 | 23 |
| 4 | 37 | 20 |
| 5 | 32 | 20 |
| 6 | 30 | 21 |
| 7 | 18 | 14 |
| 8 | 27 | 18 |
| **Total (1–8)** | **239** | **154** |

The sentence-ending subset is especially useful for semantic review. Without an explicit sentence ending, a short tail might be an incomplete ASR buffer or the beginning of another utterance.

## 3. Semantic analysis by tail length

References to segment numbers below use one-based nonempty line numbers from the original TXT. Japanese quotations preserve the ASR wording, including possible recognition errors.

### 3.1 One or two content characters

Many very short tails are discourse markers or stand-alone responses whose meaning survives a split.

| Tail | Approximate meaning | Assessment |
| --- | --- | --- |
| 多分。 | Probably. | A |
| これ。 | This. | B |
| あれ。 | That. | B |
| 俺は。 / 僕は。 | As for me. | B |
| 確か。 | If I remember correctly. | A |
| 今回。 | This time. | A |
| 了解。 | Understood. | A |
| いい? | Is that okay? | A |

For example, at segments 795–796:

```text
多分、それを見てる青を見てるヘリいるよね、
多分。
```

Repeating “probably” in a second translated segment changes the presentation more than the meaning. Similarly, `口に。` after `そんなに喋ったら砂利入っちゃうよ、` can be understood as “into your mouth” even if separately translated.

There are meaningful exceptions:

- Segment 7709, `89正面のガレージの裏はトラック詰めるんですね、前は。` The tail `前は` can be interpreted temporally (“previously”) or spatially (“in front”). The surrounding discussion is about vehicle positioning, so the distinction matters.
- Segment 7171, `降りれないようにヘリ打ってもきつそうですかね、1人` The isolated `1人` may be assigned to the wrong participant or action. The absence of a sentence-ending mark limits confidence in the intended meaning.

Very short tails are often harmless, but ambiguity and model-generated completions are real risks. Their limited standalone content also makes separate translation requests less useful.

### 3.2 Three content characters

At this length, some fragments look complete but have an interpretation strongly dependent on their preceding clause.

**Example 1 — あまり (segments 636–637).**

```text
誰かacpちょっと30発ぐらい持ってないですか、
あまり。
```

The next response is `あ、acpあげますよ。` The context suggests `余り`, meaning spare ammunition. A combined translation could be “有沒有人多出大概 30 發 ACP 子彈？” An isolated translation of `あまり` could instead produce “不太……” because it is also commonly used with negation. This is a category C lexical ambiguity.

**Example 2 — 乗るの (segments 5098–5099).**

```text
なるほど、ちょっと遅くなっちゃったっすね、
乗るの。
```

The combined meaning is that getting into or onto the vehicle took slightly too long. Separately, `乗るの` could be interpreted as “要上車嗎？” instead of specifying which action was delayed. The punctuation and history can mitigate this risk (B–C).

**Example 3 — 警察で (segments 7065–7066).**

```text
確かに、あそこ絶対、うちあそこで降りてたことあるわ、
警察で。
```

In the role-playing game context, the likely meaning is that the speaker previously descended there while playing as a police officer. Translating `警察で` in isolation could misinterpret it as “在警察局” or another location. This is a potentially material change in meaning (C), dependent on the available context.

Numerous other three-character tails are still acceptable, including `大丈夫?`, `普通に。`, `今回は。`, `上から。`, `あるよ。`, and `ここに。`

Three-character tails nevertheless contain clear cases worth protecting. The minimum remaining length should therefore be at least 4.

### 3.3 Four content characters

The decision between a minimum remaining length of 4 and 5 depends on this group.

**Example 1 — モンドが (segments 2815–2816).**

```text
でもかなえさんは、なんか電気自動車を好きなイメージがあるって、
モンドが。
```

The delayed subject identifies Mondo as the source of the statement about Kanae liking electric cars.

- Intended reading: 不過，Mondo 說他感覺叶好像很喜歡電動車。
- Possible split reading: 不過，我感覺叶好像很喜歡電動車。 / Mondo。

The quotation marker `って` offers evidence that someone else is speaking, but the separate translation may still assign the impression to the narrator. The source of the information changes (C).

**Example 2 — 近いのが (segments 4760–4761).**

```text
ま、でもあれだったよね、高速にさ、乗れる入り口があそこしかなかったじゃん、
近いのが。
```

The combined meaning is that there was only one **nearby** highway entrance. A separate translation may initially suggest that there was only one highway entrance at all, followed by a fragment meaning “the nearby one.” The distinction affects a discussion of escape routes (B–C). The full block fits within exactly 42 raw characters.

**Example 3 — わからん (segments 5519–5520).**

```text
8億はどうなんだ、ある方なのか、ない方なのか、
わからん。
```

The speaker is unsure whether 800 million is a large or small amount. The two translations “8 億怎麼樣？算多還是算少？” and “不知道。” preserve the overall meaning (A–B). Protection offers little semantic benefit here.

Other four-character tails, such as `その時に。`, `ほんまに。`, `こっちも。`, `みんなで。`, and `配置的に。`, are usually understandable as separate translations.

Four-character tails still contain consequential attribution and scope ambiguities. In the simulation, raising the minimum remaining length from 4 to 5 with a preceding threshold of 18 protects additional cases without adding any length-limit splits.

### 3.4 Five content characters

The sentence-ending subset contains 20 five-character tails. Most convey usable information when translated separately.

| Tail | Approximate meaning | Semantic concern in context |
| --- | --- | --- |
| 一ノ瀬の人。 | The person from Ichinose's side. | Some ambiguity |
| やめました。 | I gave up / decided against it. | Low |
| やばくない? | Isn't that bad? | Low |
| もう終わり。 | Then it's over. | Low |
| こっちでは。 | On our side. | Low |
| かないさん。 | Kanai-san. | Low; possible ASR name error |
| いいのこれ。 | Is this okay? | Low |
| 緑の橋ない? | Isn't there a green bridge? | Low |
| これでどう? | How about this? | Low |
| 下側に登る。 | Climb up on the lower side. | Low |
| プリズンで。 | At the prison. | Low |
| 悔い残るわ。 | I'd still have regrets. | Low |
| いいですか? | Is that okay? | Low |
| 自分で車に。 | On the vehicle yourself. | Minor ambiguity |
| ガレージか? | Is it the garage? | Low |
| バって多分。 | Probably, suddenly / in one motion. | Unclear ASR wording |
| これだよね。 | It's this, right? | Low |
| 今のところ。 | For now. | Low |
| ありがとう。 | Thank you. | Low |
| ありがとう。 | Thank you. | Low |

Two examples demonstrate why syntactic dependence alone should not justify protection.

**やめました (segments 962–963)**

```text
一旦後で拾うからと思って入れようかなと思ったけど、
やめました。
```

Combined: 本來想說反正之後會撿，就先放進去好了，但後來還是算了。

Separated: 本來想說反正之後會撿，就先放進去好了，不過…… / 後來還是放棄了。

The second segment contains the final predicate and the outcome, but the viewer still receives both pieces of information (A–B).

**もう終わり (segments 2136–2137)**

```text
お笑い芸人なのかとかしこまられるようになったら、
もう終わり。
```

The condition and consequence are easily understood when the translations are displayed separately (A).

The review of these 20 sentence-ending examples provides little support for systematically prohibiting all five-character tails. Five is a reasonable minimum permitted length.

### 3.5 Six to eight content characters

Longer tails can still contain meaningful ambiguities. For example, at segments 2461–2462:

```text
うちらの身に危険そうな人は全部殺してくんだよね、
うちのじいや。
```

The delayed subject is “our butler.” The preceding segment may be mistranslated as saying “we” perform the action if the actor is unavailable at translation time (C).

Other six-character tails, including `ここでいいわ。`, `歩兵オッケー。`, `油断させんの?`, `何も気にせず。`, and `見られてそう?`, can be understood in isolation. Seven- and eight-character tails frequently contain substantially complete clauses, responses or contextual supplements. Examples include `選んでもいいよ。`, `結構数必要かも。`, `ちょっと待って。`, `押収されないから。`, `結構美味しいよね。` and the user-supplied `その金持ち小屋に。`

A longer threshold would catch some delayed subjects, but would also suppress many useful split points. Length alone becomes a weak way to distinguish harmful splits from acceptable ones.

## 4. Minimum remaining length: simulation results

The minimum preceding content length is fixed at 18. The length limit is 42 raw characters in all tests.

| Minimum remaining length | Protected tail lengths | Comma splits | Fewer comma splits vs. unprotected | Length-limit splits |
| ---: | --- | ---: | ---: | ---: |
| 1 | None | 630 | 0 | 44 |
| 2 | 1 | 627 | 3 | 44 |
| 3 | 1–2 | 569 | 61 | 45 |
| 4 | 1–3 | 535 | 95 | 46 |
| **5** | **1–4** | **498** | **132** | **46** |
| 6 | 1–5 | 466 | 164 | 51 |
| 7 | 1–6 | 436 | 194 | 53 |
| 8 | 1–7 | 418 | 212 | 56 |
| 9 | 1–8 | 391 | 239 | 58 |
| 10 | 1–9 | 369 | 261 | 62 |

### Interpretation

- **4 → 5:** Avoids 37 additional comma splits, including the four-character delayed subject and scope examples, with no increase in length-limit splits.
- **5 → 6:** Avoids another 32 comma splits, including many five-character tails whose meaning is already readily recoverable. Adds five length-limit splits.
- **6 → 7:** Avoids another 30 comma splits and catches some six-character delayed subjects, but increases length-limit splits again.

New length-limit splits at 6 illustrate why a pure minimum-tail rule can become counterproductive:

| Original comma boundary | Simulated 42-character boundary |
| --- | --- |
| 言いやすいんだよ、 / 一ノ瀬の人。 | 言いやすいんだよ、一 / ノ瀬の人。 |
| ご相談事があるんですけど、 / いいですか? | ご相談事があるんですけど、いい / ですか? |
| 柴田たちがいるビル、 / あとホテル | 柴田たちがいるビル、あ / とホテル |

The remaining two new boundaries isolate terminal punctuation. Actual audio-aligned segmentation may avoid some of these specific boundaries. These outcomes demonstrate the trade-off under a fixed character cap rather than the exact behaviour of CrispASR.

**Recommended minimum remaining length: 5 content characters.** The marginal benefit of protecting four-character tails is supported by examples and comes at low measured segmentation cost. Protecting all five- and six-character tails is less attractive for this workload.

## 5. Selecting a preceding comma threshold with the tail rule enabled

With the minimum remaining length fixed at 5, increasing the preceding threshold reduces fragmentation but can miss the last useful comma before the 42-character cap.

| Minimum preceding content length | Comma splits | Comma splits within blocks of at most 42 raw characters | Length-limit splits |
| ---: | ---: | ---: | ---: |
| 14 | 752 | 411 | 34 |
| 15 | 672 | 356 | 39 |
| 16 | 606 | 308 | 43 |
| 17 | 540 | 255 | 44 |
| **18** | **498** | **221** | **46** |
| 19 | 466 | 201 | 53 |
| 20 | 425 | 176 | 58 |
| 21 | 383 | 149 | 66 |
| 22 | 342 | 126 | 77 |

A comma split within a block of at most 42 characters is not necessarily a bad split. It indicates that the block would fit within the character limit and that the comma rule has submitted the preceding portion earlier.

| Threshold change | Fewer comma splits | Additional length-limit splits |
| --- | ---: | ---: |
| 14 → 15 | 80 | 5 |
| 15 → 16 | 66 | 4 |
| 16 → 17 | 66 | 1 |
| 17 → 18 | 42 | 2 |
| 18 → 19 | 32 | 7 |
| 19 → 20 | 41 | 5 |
| 20 → 21 | 42 | 8 |
| 21 → 22 | 41 | 11 |

### Why 15–16 is relatively aggressive

The 14 / 5 strategy can cut an utterance about highway entrances after `高速にさ、`, before the speaker has communicated the substantive information. The 18 / 5 strategy preserves the full 42-character block from segment 4760, including its qualifying phrase `近いのが`.

In another example (segment 4670):

```text
まあ、高速に出ないで、あったとしたら、高速側に登るんじゃなくて、下側に登る。
```

The 16 / 5 strategy splits after `あったとしたら、`. The 18 / 5 strategy waits until `高速側に登るんじゃなくて、`, retaining the negated action in the first segment. Both require context, but the latter places more of the actionable information in the earlier translation.

Compared with 18 / 5, 16 / 5 creates 108 additional comma splits, including 87 additional splits in blocks that would otherwise fit within 42 characters. It reduces length-limit splits by only three. This may suit an aggressive low-latency setting, but the semantic review favors 17–18.

### Why 19–20 is relatively conservative

The 18 → 19 transition adds seven net length-limit splits while eliminating 32 comma splits. Several newly introduced hard boundaries split expressions or words. For example:

- Segment 5886: `使えるような感 / じで書いてもらう` breaks `感じ`.
- Segment 8179: `早ければ早いほ / どすぐ誘える` breaks the comparative construction, and `大型の計 / 算だ` breaks `計算`.

With minimum-tail protection already enabled, a higher preceding threshold has less justification as a way to avoid fragmented short tails.

**Recommended preceding threshold: 18 content characters.** The 17-character setting is a close alternative when earlier translation submission or fewer hard boundaries has higher priority.

## 6. Joint parameter comparison

Each cell gives the number of **comma splits / length-limit splits**. Both length thresholds exclude punctuation and whitespace.

| Preceding threshold | Minimum tail 4 | Minimum tail 5 | Minimum tail 6 | Minimum tail 7 |
| ---: | ---: | ---: | ---: | ---: |
| 14 | 806 / 34 | 752 / 34 | 700 / 37 | 658 / 38 |
| 15 | 723 / 39 | 672 / 39 | 630 / 42 | 588 / 43 |
| 16 | 654 / 43 | 606 / 43 | 570 / 46 | 532 / 47 |
| 17 | 580 / 44 | **540 / 44** | 506 / 49 | 472 / 51 |
| 18 | 535 / 46 | **498 / 46** | 466 / 51 | 436 / 53 |
| 19 | 505 / 52 | 466 / 53 | 436 / 58 | 405 / 60 |
| 20 | 458 / 57 | 425 / 58 | 396 / 63 | 366 / 66 |
| 21 | 413 / 64 | 383 / 66 | 357 / 72 | 330 / 76 |
| 22 | 371 / 75 | 342 / 77 | 316 / 83 | 291 / 87 |

### Comparison against the original CrispASR condition

| Configuration | Comma splits | Length-limit splits | Protects 4-character tails | Allows 5-character tails |
| --- | ---: | ---: | --- | --- |
| 20 raw characters, no protection | 631 | 48 | No | Yes |
| 18 content characters, min. tail 4 | 535 | 46 | No | Yes |
| 17 content characters, min. tail 5 | 540 | 44 | Yes | Yes |
| **18 content characters, min. tail 5** | **498** | **46** | **Yes** | **Yes** |
| 18 content characters, min. tail 6 | 466 | 51 | Yes | No |

The recommended configuration reduces the simulated comma split count by 133 (21.1%) compared with the original threshold. It also preserves the most important short-tail examples identified in the qualitative review, while allowing independently understandable five-character tails. The percentage applies to comma splits only. It does not establish a 21.1% reduction in all translation requests or in latency.

## 7. Recommended implementation

```cpp
constexpr int CJK_CLAUSE_MIN_CONTENT_CHARS = 18;
constexpr int CJK_MIN_TAIL_CONTENT_CHARS   = 5;
constexpr int CJK_MAX_CHARS                = 42;

const bool clause_end =
    split_on_punct &&
    max_len <= 0 &&
    content_chars >= CJK_CLAUSE_MIN_CONTENT_CHARS &&
    remaining_content_chars >= CJK_MIN_TAIL_CONTENT_CHARS &&
    is_clause_break_at(mapped.text, u.begin) > 0;
```

This snippet illustrates the intended condition. It requires integrating the counters into the actual segmentation loop and retaining the existing maximum-length logic.

| Counter | Definition |
| --- | --- |
| `content_chars` | Unicode content characters from the last split up to the candidate clause boundary. Exclude whitespace and punctuation. |
| `remaining_content_chars` | Unicode content characters after the candidate comma up to the current sentence-ending punctuation or confirmed ASR block end. Exclude whitespace and punctuation. |
| `chars` | Existing raw-character count for enforcing the 42-character maximum, including whitespace and punctuation. |

In streaming use, distinguish a confirmed boundary from a temporarily incomplete buffer. Treating all partial buffers as complete sentences could suppress valid early splits or introduce unnecessary waiting. Ensure the lookahead cannot count independent later sentences as part of the current tail.

No combined-length exception is included in the minimum-tail rule. In this particular workload, the 5-character condition already handles that trade-off reasonably well. Any future exception or audio-gap-aware splitting strategy should be evaluated separately.

## 8. Reproducibility and limitations

The following Python reference reproduces the key text-simulation counts. Run it from the report directory with the dataset at the relative path shown above. The scan deliberately uses raw-character hard cuts and reconstructed block boundaries.

```python
from pathlib import Path
import unicodedata

source = Path("split_parameters/split_parameters.txt")
lines = [
    line.strip()
    for line in source.read_text(encoding="utf-8-sig").splitlines()
    if line.strip()
]

def content_len(text):
    return sum(
        not ch.isspace() and not unicodedata.category(ch).startswith("P")
        for ch in text
    )

blocks = []
for i, line in enumerate(lines):
    if i > 0 and lines[i - 1].endswith("、") and len(lines[i - 1]) >= 20:
        blocks[-1] += line
    else:
        blocks.append(line)

blocks = [block for block in blocks if len(block) < 119]

def simulate(preceding, minimum_tail=1, *, raw_threshold=False):
    comma_splits = hard_splits = 0
    count = len if raw_threshold else content_len
    for block in blocks:
        start = 0
        while start < len(block):
            stop = min(len(block), start + 42)
            for end in range(start + 1, stop + 1):
                if (
                    end < len(block)
                    and block[end - 1] == "、"
                    and count(block[start:end]) >= preceding
                    and content_len(block[end:]) >= minimum_tail
                ):
                    comma_splits += 1
                    start = end
                    break
            else:
                start = stop
                if start < len(block):
                    hard_splits += 1
    return comma_splits, hard_splits

# The no-protection baseline permits any nonempty suffix, including
# one containing punctuation only.
print("Original:", simulate(20, 0, raw_threshold=True))
print("Recommended:", simulate(18, 5))

for preceding in range(14, 23):
    print(preceding, [simulate(preceding, tail) for tail in range(4, 8)])
```

Expected headline results are `Original: (631, 48)` and `Recommended: (498, 46)`.

Limitations:

- The dataset is one Japanese livestream ASR transcript. The thresholds may differ for other speakers, ASR models, genres and languages.
- The original ASR audio, timestamps, token boundaries and unsegmented buffers are unavailable. Reconstruction may incorrectly join utterances from different speakers or preserve boundaries that the original comma rule did not create.
- Sentence-ending punctuation and ASR buffer boundaries are imperfect proxies for actual sentence and turn endings.
- The simulation uses hard character cuts and may overestimate the damage from length-limit splitting if the actual implementation selects a better token or audio boundary.
- The semantic examples were assessed qualitatively. No complete human annotation, paired model run, statistical estimate of serious meaning changes, or latency measurement was conducted.
- Source history can reduce ambiguity in the current translation. It generally does not allow a later tail to retroactively revise an already submitted incorrect translation of its preceding segment.

A follow-up experiment should compare paired combined and split PLaMo 3 translations for the same material using the production history format, focusing on material meaning changes and measuring submission delays. Until that evaluation is available, **18 / 5 / 42** is the recommended engineering starting point for this workload, with **17 / 5 / 42** as the lower-latency candidate.
