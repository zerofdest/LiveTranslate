[English](README_CrispASR.en.md) | [日本語](README_CrispASR.ja.md) | **繁體中文** | [简体中文](README_CrispASR.zh_hans.md)

[CrispASR](https://github.com/CrispStrobe/CrispASR)
One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.
## 功能簡述

透過 CrispASR 的 Realtime WebSocket API，將 LiveTranslate 擷取的音訊交由 ASR 模型進行語音辨識，並完全使用 FireRedVAD 判斷語音起訖及靜音斷句。

- 理論上支援串接 CrispASR 所支援的 148 個後端下的所有模型
- torch 滾出我的世界。模型以外的相依套件下載大小小於 1 GB（包含 CrispASR）
- 靜音斷句由 CrispASR 的 FireRedVAD 負責，不使用 LiveTranslate 內建的 VAD、靜音斷句、yasbd-lib 及信心度（Confidence）判斷。
- 僅支援非串流辨識（commit-only），LiveTranslate 只處理最終辨識結果，不進行增量 ASR 或暫時字幕預覽。
- 不用再因為載入權重而被迫等上好幾秒，秒啟動

## 安裝與設定

### 安裝
#### LiveTranslate 相依套件
執行 `install.bat`，選擇 `2`：

```text
[1] Normal (all ASR engines)
[2] CrispASR (client dependencies only)
```

#### CrispASR
- 下載 [CrispASR](https://github.com/CrispStrobe/CrispASR/releases/latest)
- 以及你想使用的模型的 CrispASR 版 GGUF（絕大多數來自 [CrispStrobe](https://huggingface.co/cstr)）
    - 例如目前最強的日語 ASR [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF/tree/main)
    - 英語及歐洲語言 ASR [fluid-speech-pro](https://huggingface.co/cstr/fluid-speech-pro-GGUF/tree/main)

啟動指令範例：\
cmd:
```cmd
"I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
或者\
powershell:
```powershell
& "I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
`-vsd`（VAD minimum silence duration）用於調整 FireRedVAD 判定語音結束所需的最短靜音時間，單位為毫秒（ms）。

建議設定：`-vsd 300`（300 ms）。

### 啟動 LiveTranslate 並設定翻譯 API
本機部署的翻譯模型推薦\
[plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf)\
[Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf)

我個人有使用 [flores_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus) 稍微測試過兩者的英譯中表現\
使用的是 [eng_Latn](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/eng_Latn.jsonl) 與 [cmn_Hant](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/cmn_Hant.jsonl)\
沒測試簡體中文

| 評測指標 | Hy-MT | PLaMo-3 | 絕對分數差 | 相對提升 |
| --- | --- | --- | --- | --- |
| chrF | 30.7367 | **33.0685** | +2.3318 | +7.59% |
| chrF++ | 23.7840 | **28.1629** | +4.3789 | +18.41% |
| BLEU_zh | 34.5848 | **37.4151** | +2.8303 | +8.18% |

| 評測指標 | Hy-MT | PLaMo-3 | 延遲降低 |
| --- | --- | --- | --- |
| 平均延遲 | 160.441 ms | **134.733 ms** | 16.02% |
| 中位數延遲 | 153.354 ms | **127.550 ms** | 16.83% |
| P95 延遲 | 244.928 ms | **204.816 ms** | 16.38% |

結果是 PLaMo 在翻譯品質、推論速度以及逐句比較上均優於 HY。不過測試沒有做得太嚴謹、太認真，參考一下就好\
日譯中就更沒有懸念了\
但是 PLaMo 支援的語言較少，對歐洲語言的支援也較差
### 設定 CrispASR 連線
預設設定如下：
| 欄位 | 設定值 |
| --- | --- |
| Engine | `CrispASR` |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |

> 注意：此串接使用的是 CrispASR 的 Realtime WebSocket API，其連接埠為 `--ws-port` 指定的連接埠加 1。因此，上述啟動指令使用 `--ws-port 8081`，LiveTranslate 中應填寫 `8082`，而不是 `8081`。

### Max speech（LiveTranslate）

在 `Settings → VAD / ASR → Timing → Max speech` 中調整：
- 預設值：`8.0 s`
- 可調整範圍：`2.0–30.0 s`
- 支援執行期間即時調整，無須重新啟動 LiveTranslate 或 CrispASR。

當 FireRedVAD 回報語音開始後，LiveTranslate 依已傳送的音訊長度計算連續語音時長。若 FireRedVAD 先判定語音結束，則由 CrispASR 自然斷句；若持續說話並達到 `Max speech`，LiveTranslate 會主動傳送 commit，要求 CrispASR 辨識目前的音訊片段。

### 來源語言
注意：此模式下，overlay 中的來源語言不會傳入 ASR 模型，而是交由 ASR 模型自動辨識，或由 CrispASR 的啟動參數決定。來源語言只會傳入翻譯模型。

### 一鍵啟動範例
在 `start.bat` 開頭加上：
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
將其中的啟動路徑與參數改成自己想要的設定

最後重新命名並另存至同一目錄，需要特定語言的 ASR 時，直接執行對應的 `.bat` 檔即可

也可以在檔名開頭加上 `_` 等符號，讓檔案在檔案總管中排序時排到前面，達到類似置頂的效果

範例 [_start.eu](_start.eu.bat) | [_start.ja](_start.ja.bat)
