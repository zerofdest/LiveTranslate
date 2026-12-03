**English** | [日本語](README_CrispASR.ja.md) | [繁體中文](README_CrispASR.zh_hant.md) | [简体中文](README_CrispASR.zh_hans.md)

[CrispASR](https://github.com/CrispStrobe/CrispASR)
One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.
## Overview

Through CrispASR's Realtime WebSocket API, audio captured by LiveTranslate is passed to an ASR model for speech recognition, with FireRedVAD handling all speech onset and offset detection and silence-based segmentation.

- In theory, all models across the 148 backends supported by CrispASR can be integrated.
- Get out of my life, torch. The total download size of dependencies, excluding models, is under 1 GB (including CrispASR).
- Silence-based segmentation is handled by CrispASR's FireRedVAD instead of LiveTranslate's built-in VAD, silence-based segmentation, yasbd-lib, or confidence-based logic (Confidence).
- Only non-streaming recognition (commit-only) is supported. LiveTranslate processes final recognition results only, without incremental ASR or partial subtitle previews.
- Instant startup: no more being forced to wait several seconds for model weights to load.

## Installation and Configuration

### Installation
#### LiveTranslate Dependencies
Run `install.bat` and select `2`:

```text
[1] Normal (all ASR engines)
[2] CrispASR (client dependencies only)
```

#### CrispASR
- Download [CrispASR](https://github.com/CrispStrobe/CrispASR/releases/latest).
- Download the CrispASR-compatible GGUF of the model you want to use (the vast majority are from [CrispStrobe](https://huggingface.co/cstr)).
    - For example, [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF/tree/main), currently the best Japanese ASR model.
    - [fluid-speech-pro](https://huggingface.co/cstr/fluid-speech-pro-GGUF/tree/main) for English and European languages.

Example launch command:\
cmd:
```cmd
"I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
Or:\
powershell:
```powershell
& "I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
`-vsd` (VAD minimum silence duration) adjusts the minimum duration of silence required for FireRedVAD to detect the end of speech, in milliseconds (ms).

Recommended setting: `-vsd 300` (300 ms).

### Launch LiveTranslate and Configure the Translation API
Recommended translation models for local deployment:\
[plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf)\
[Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf)

I ran a quick comparison of their English-to-Chinese translation performance using [flores_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus).\
The datasets used were [eng_Latn](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/eng_Latn.jsonl) and [cmn_Hant](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/cmn_Hant.jsonl).\
Simplified Chinese was not tested.

| Metric | Hy-MT | PLaMo-3 | Absolute Score Difference | Relative Improvement |
| --- | --- | --- | --- | --- |
| chrF | 30.7367 | **33.0685** | +2.3318 | +7.59% |
| chrF++ | 23.7840 | **28.1629** | +4.3789 | +18.41% |
| BLEU_zh | 34.5848 | **37.4151** | +2.8303 | +8.18% |

| Metric | Hy-MT | PLaMo-3 | Latency Reduction |
| --- | --- | --- | --- |
| Mean Latency | 160.441 ms | **134.733 ms** | 16.02% |
| Median Latency | 153.354 ms | **127.550 ms** | 16.83% |
| P95 Latency | 244.928 ms | **204.816 ms** | 16.38% |

PLaMo outperformed HY in translation quality, inference speed, and sentence-by-sentence comparisons. However, this was a fairly casual test rather than a rigorous benchmark, so take the results as a rough reference.\
For Japanese-to-Chinese translation, the choice is even clearer.\
However, PLaMo supports fewer languages and has relatively poor support for European languages.
### Configure the CrispASR Connection
The default settings are as follows:
| Field | Value |
| --- | --- |
| Engine | `CrispASR` |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |

> Note: This integration uses CrispASR's Realtime WebSocket API, whose port is the port specified by `--ws-port` plus 1. Therefore, with `--ws-port 8081` in the launch command above, enter `8082` in LiveTranslate, not `8081`.

### Max speech (LiveTranslate)

Adjust this setting under `Settings → VAD / ASR → Timing → Max speech`:
- Default: `8.0 s`
- Adjustable range: `2.0–30.0 s`
- Can be adjusted in real time without restarting LiveTranslate or CrispASR.

After FireRedVAD reports the start of speech, LiveTranslate calculates the continuous speech duration based on the length of audio already sent. If FireRedVAD detects the end of speech first, CrispASR handles segmentation naturally. If speech continues and reaches `Max speech`, LiveTranslate proactively sends a commit to request recognition of the current audio segment.

### Source Language
Note: In this mode, the source language selected in the overlay is not passed to the ASR model. The ASR language is either detected automatically by the model or determined by CrispASR's launch arguments. The source language is passed only to the translation model.

### One-Click Launch Example
Add the following to the beginning of `start.bat`:
```bat
@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "PATH=%LOCALAPPDATA%\Microsoft\WinGet\Links;%PATH%"

if /i "%~1"=="--livetranslate-tab" goto livetranslate

rem Launch both Python services, then LiveTranslate, in three tabs of one window.
wt.exe -w new ^
    new-tab -d "I:\_models\scripts" --title "plamo-3-translate-2b" --suppressApplicationTitle cmd.exe /k py -3.12 "I:\_models\scripts\plamo_bridge.py" ; ^
    new-tab -d "I:\Subtitle Edit\CrispASR" --title "Haas ASR" --suppressApplicationTitle "I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vt 0.6 -vsd 300 --port 8080 --ws-port 8081 ; ^
    new-tab -d "%~dp0." --title "LiveTranslate" --suppressApplicationTitle cmd.exe /k call "%~f0" --livetranslate-tab
exit /b %errorlevel%
```
Change the launch paths and arguments to suit your setup.

Finally, save the modified script under a new name in the same directory. Whenever you need ASR for a specific language, simply run the corresponding `.bat` file.

You can also prefix filenames with characters such as `_` to make them appear near the top in File Explorer, effectively simulating pinning.

Examples: [_start.eu](_start.eu.bat) | [_start.ja](_start.ja.bat)
