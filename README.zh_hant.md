# LiveTranslate — CrispASR 分支

[English](README.md) | **繁體中文** | [简体中文](README.zh.md) | [日本語](README.ja.md)

適用於 Windows 的即時語音辨識與字幕翻譯工具，透過 [CrispASR](https://github.com/CrispStrobe/CrispASR) 及 OpenAI 相容翻譯 API 實現。

擷取直播、影片、遊戲或語音聊天的音訊，交由獨立運行的 ASR 服務進行辨識，再將譯文顯示於置頂字幕視窗。不需要修改播放器，也不需要虛擬音訊線。語音辨識與翻譯均可在本地部署。

![Windows](https://img.shields.io/badge/Platform-Windows-0078d4)
![Python](https://img.shields.io/badge/Python-3.11--3.14-blue)
![ASR](https://img.shields.io/badge/ASR-CrispASR-orange)
![License](https://img.shields.io/badge/License-MIT-green)

本分支基於 [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) [shiwandehongbai/LiveTranslate](https://github.com/shiwandehongbai/LiveTranslate)，新增輕量化 CrispASR 用戶端。

現已可藉由CrispASR直接接入最新最熱的[cohere-transcribe-2.0](https://huggingface.co/CohereLabs/cohere-transcribe-2.0)與[cohere-transcribe-2.0-nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano)
## 為什麼使用 CrispASR？
[CrispASR](https://github.com/CrispStrobe/CrispASR)
One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.
- **CrispASR 用戶端無須 PyTorch。** 全新安裝時僅需 `requirements.txt` 中的依賴，極大壓縮下載體積，模型外requirements下載大小小於1G（包括CrispASR）。
- **獨立的 ASR 推理服務。** 模型載入、CPU / GPU 推理及語音活動偵測（VAD）由 CrispASR 負責，LiveTranslate 則專注於音訊擷取、翻譯與字幕呈現。主程式無須等待本地 ASR 權重載入。
- **大量 ASR 後端隨時接入各種模型** 可使用相容的 CrispASR 語音辨識後端，包括但不限於cohere、phonon、whisper、parakeet等40多種。只要是支援 Realtime WebSocket、Server VAD 與 commit-only 辨識的後端均可兼容
- **伺服器端斷句。** FireRedVAD 負責偵測語音起止；持續說話時，LiveTranslate 可依可調整的最長語音時長主動發送 commit。
- 缺點：自定義化程度高，傻瓜化較低


## 功能特性
![LiveTranslate](docs/screenshot/zh.png)
- Windows WASAPI loopback 擷取預設或指定輸出裝置的音訊，支援麥克風混音及僅麥克風模式。
- 可自訂的透明懸浮字幕與獨立字幕視窗，支援原文、譯文、置頂及滑鼠穿透等選項。
- 翻譯模型獨立設定：ASR 原文歷史上下文、JSON 輸出、提示詞範本、供應商專用思考模式控制與進階 API 參數。
- 持續儲存帶時間戳的轉錄稿（原文、譯文、雙語），支援歷史匯出及內建翻譯基準測試。
- 支援英文、簡中、繁中及日文四語言程式介面。

## 系統架構

```text
Windows 音訊 / 可選麥克風
        │  16 kHz PCM, WebSocket
        ▼
CrispASR Realtime API
        ├─ FireRedVAD（語音起止偵測）
        └─ ASR 模型（commit-only 辨識）
        │  最終辨識結果
        ▼
LiveTranslate ──── OpenAI 相容翻譯 API
        │                    │
        └────────── 原文與譯文
                          │
                懸浮字幕 / 獨立字幕 / 轉錄稿
```

音訊持續擷取並以 Base64 編碼的 16-bit little-endian 有號 PCM 透過 WebSocket 傳輸。僅最終辨識事件會進入翻譯管線。CrispASR 可在同一台電腦或可連線的受信任主機上運行。

## 系統要求

| 項目 | 要求 |
| --- | --- |
| 作業系統 | Windows 10/11 |
| Python | 3.11–3.14；安裝程式可透過 winget 提供 Python 3.12 安裝選項 |
| ASR 服務 | 支援 Realtime WebSocket、Server VAD 及相容 commit-only ASR 後端的 CrispASR 版本 |
| 模型 | 相容的 ASR GGUF 及 FireRedVAD 模型 |
| 翻譯 | 本地或遠端 OpenAI 相容 API |
| GPU | 用戶端無須 GPU；推理硬體及執行環境取決於 ASR 與翻譯服務 |

## 快速開始

### 1. 安裝 LiveTranslate

取得本分支的原始碼並開啟專案目錄，執行 `install.bat`。

安裝程式會偵測 Python、建立或重用 `.venv`、安裝輕量用戶端依賴並寫入安裝完成標記。CrispASR 模式會跳過 GPU 偵測與 PyTorch 安裝，但不會代為安裝 CrispASR 或模型。

<details>
<summary>使用 PowerShell 安裝</summary>

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Mode crispasr
```

請使用 `install.bat` 或上述安裝程式，而非僅執行 `pip install`，因為 `start.bat` 會檢查安裝完成標記。

</details>

### 2. 下載 CrispASR 及模型

從 [CrispASR Releases](https://github.com/CrispStrobe/CrispASR/releases/latest) 下載適用的執行檔及相應 GGUF 模型（包括 FireRedVAD）。許多已轉換的模型可在 [CrispStrobe 的 Hugging Face 頁面](https://huggingface.co/cstr) 取得。

| ASR 模型 | 參數量 | note | 
| --- | ---: | --- |
| [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF) | 0.6B | 低延遲日語最強(30-200ms,一般都100ms-) |
| [Cohere Transcribe 2.0 Nano](https://huggingface.co/cstr/cohere-transcribe-2.0-nano-GGUF) | 0.5B | 低延遲日語之外多語言最強 |
| [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF) | 2B | 目前中高延遲多語言最高準確率(100ms-400ms,主要在100ms與200ms，長句延遲不穩定) |

Q8 量化優先。

### 3. 啟動 ASR 服務

以下為使用 Haas-ja 辨識日語的 PowerShell 範例，請將執行檔及模型路徑替換為自己的實際路徑：

```powershell
& "C:\CrispASR\crispasr.exe" --server --backend haas -m "C:\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "C:\CrispASR\models\firered-vad.gguf" -vt 0.6 -vsd 300 --port 8080 --ws-port 8081
```

使用 `--backend cohere_v2` 的多語言範例見 [`_start.multi.bat`](_start.multi.bat)。請確認所使用的 CrispASR 版本支援對應後端與啟動參數。

| 參數 | 用途 |
| --- | --- |
| `--vad --vad-model ...` | 啟用伺服器端 FireRedVAD |
| `-vt 0.6` | 語音偵測閾值；誤判多則調高，漏判多則調低 |
| `-vsd 300` | 最短靜音時長（ms）；過早斷句則調高，需要更快斷句則調低 |
| `--port 8080` | 此範例的 HTTP 服務連接埠 |
| `--ws-port 8081` | WebSocket 基礎連接埠；Realtime 端點使用 **8082** |

### 4. 啟動 LiveTranslate 並連線

執行 `start.bat` 連線至 CrispASR。首次啟動時，LiveTranslate 會提示設定翻譯 API。

在 **Settings → VAD / ASR（設定 → VAD / 語音辨識）** 中確認：

| 欄位 | 設定值 |
| --- | --- |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |
| Max speech | `8.0 s`（預設） |

> 此啟動方式的 Realtime API 連接埠為 `--ws-port + 1`。請使用 `/v1/realtime`，不要填入 HTTP 端點或 8081。

選擇系統預設或指定音訊輸出裝置（亦可停用系統音訊、單獨使用麥克風）、來源語言提示及翻譯目標，視需要開始或恢復擷取。ASR 狀態會顯示連線中、已連線（FireRedVAD）或已斷線。

### 5. 設定翻譯 API

在 **Settings → Translation（設定 → 翻譯）** 中新增或編輯模型設定，再將其選為作用中的模型。

| 欄位 | 範例 |
| --- | --- |
| API Base | `http://127.0.0.1:1234/v1` |
| API Key | 服務使用的金鑰（本地服務可填入其接受的佔位值） |
| Model | 翻譯服務提供的模型 ID |
| Proxy | `none`、`system` 或自訂代理網址 |

翻譯服務須獨立啟動。

本地部署的翻譯模型推薦:
- [plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf) 
日與其他互譯顯然無腦plamo-3。英譯中亦建議plamo-3，其他翻譯情況未經測試。已知歐洲語言適配較差
- [plamo-3-translate-0.8b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-0.8b-GGUF/resolve/main/plamo-3-translate-0.8b-Q4_K_M.gguf?download=true) — 與 2B 使用相同的本機設定預設值的小型模型。
- [plamo-3-translate-8b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-8b-GGUF/resolve/main/plamo-3-translate-8b-Q4_K_M.gguf?download=true) — 與 2B 使用相同的本機設定預設值的大型模型。
- [Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf)
在plamo-3遇到翻譯效果較差的語種時用於補強
- [Hy-MT3-1.8B-Q4_K_M](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/resolve/main/Hy-MT3-1.8B-Q4_K_M.gguf?download=true)
- [Hy-MT3-7B-Q8_0](https://huggingface.co/tencent/Hy-MT3-7B-GGUF/resolve/main/Hy-MT3-7B-Q8_0.gguf?download=true)
- [Hy-MT3-7B-Q4_K_M](https://huggingface.co/tencent/Hy-MT3-7B-GGUF/resolve/main/Hy-MT3-7B-Q4_K_M.gguf?download=true)

四款 Hy-MT3 共用相同的提示詞設定與預設採樣參數。同參數量的 Q8_0 與 Q4_K_M 共用採樣設定，1.8B 與 7B 獨立儲存。

須使用能提供相容 Chat Completions API 並遵循模型提示詞格式的推理服務或轉接程式。

**隱私與安全：** 本地推理端點應限制於受信任的網路；使用遠端 ASR 時會傳送音訊，使用遠端翻譯時則會傳送文字及設定的上下文。請替換範例 API 金鑰，勿將真實金鑰公開於設定檔或原始碼。

### 一鍵啟動（推薦）

[`_start.ja.bat`](_start.ja.bat) 與 [`_start.multi.bat`](_start.multi.bat) 為日語及多語言配置的 Windows Terminal 啟動範例，會在獨立分頁啟動 LiveTranslate、CrispASR 及外部翻譯轉接服務。使用前須修改執行檔路徑、模型檔案與翻譯啟動命令；Windows Terminal 及腳本引用的外部翻譯轉接程式並未隨專案附帶。不使用這些腳本時，可手動啟動各項服務。
## 語音分段與辨識機制

CrispASR 在伺服器端偵測語音起止，並依靜音區間斷句。

**Max speech（最長語音時長）**：在 `Settings → VAD / ASR → Timing` 中調整，預設 `8.0 s`，範圍 `2.0–30.0 s`，可在運行期間按下 Confirm 套用。未按 Confirm 就關閉 Settings 時，所有未確認的設定變更均會捨棄。收到 `speech_started` 事件後，用戶端依已傳送的音訊長度計算當前語音片段時長。若先偵測到自然語音結束，則由伺服器提交片段；若持續說話直至達到上限，LiveTranslate 會主動發送 `input_audio_buffer.commit`。此參數控制斷句，而非保證端到端延遲。

**Commit-only ASR**：用戶端要求 `session.created` 事件包含 `server_vad: true`，並拒絕 `partial_transcription: true`。只處理 `conversation.item.input_audio_transcription.completed`，忽略增量文字事件。只在 ASR 分段完成後發起翻譯請求，並在完整譯文返回後一次顯示。

**來源語言**：懸浮窗選擇的來源語言僅作為翻譯提示，不會傳入 CrispASR，也不會用來篩選 ASR 結果。辨識語言須透過伺服器或模型本身的設定控制。用戶端不會讀取伺服器辨識出的語言標籤；若選擇的來源與目標語言相同，可能直接跳過翻譯。

## 字幕顯示時間

獨立字幕視窗根據譯文長度動態決定最短顯示時間，以避免短時間內連續收到辨識及翻譯結果時，字幕切換過快而影響閱讀。

預設設定如下：

| 譯文長度 | 最短顯示時間 |
|---|---:|
| 短句（少於 5 字元） | 500 ms |
| 中句（5–29 字元） | 2000 ms |
| 長句（30 字元及以上） | 4500 ms |

- **長度判定**：以已啟用的譯文行中最長的譯文為準，包含空格及標點符號，而非原文長度。
- **延遲切換**：當前字幕未達最短顯示時間時，延遲顯示下一句字幕。
- **防止積壓**：等待期間若收到更新的字幕，則以最新字幕取代尚未顯示的字幕，避免因連續排隊造成延遲累積。
- **自動隱藏**：預設在最後一次字幕更新後 5 秒自動隱藏，淡出動畫時長為 300 ms。設為 0 可停用自動隱藏。
- **自訂設定**：可於**控制面板的字幕設定**中調整兩級譯文長度閾值、三段最短顯示時間、自動隱藏時間及動畫效果。

最短顯示時間僅限制字幕切換，不會阻塞 ASR 或翻譯流程。被跳過的字幕不會因此從轉錄歷史中刪除。若自動隱藏時間短於最短顯示時間，字幕仍可能提前隱藏。
## 音訊擷取與字幕輸出

- **系統音訊**：在 `Settings → VAD / ASR → Audio` 中選擇系統預設或指定輸出裝置，透過 WASAPI loopback 擷取該裝置的混合音訊。
- **麥克風**：可獨立選擇系統預設或指定輸入裝置，與系統音訊混合；若僅需麥克風，將 Audio 設為 Disabled（停用）並啟用麥克風。
- **音源切換**：支援運行期間切換音訊裝置，切換時清除舊音源的待處理音訊佇列。
- **轉錄稿**：啟用時（預設開啟），帶時間戳的文字會持續寫入 `data/transcripts/` 下的三個檔案。可在 轉錄稿頁面設定持續儲存，透過字幕設定調整樣式，並使用懸浮窗或系統匣選單匯出歷史。

> 從舊版升級時，請重新確認音訊裝置設定。已不支援的舊音源識別值若仍被使用，可能回退至其他 WASAPI loopback 裝置；請勿在確認音源前開始擷取。

## 常見問題

| 問題 | 排查方式 |
| --- | --- |
| 找不到虛擬環境或安裝未完成 | 執行 `install.bat`。 |
| CrispASR 持續顯示斷線 | 啟動伺服器，確認主機、Realtime 連接埠及 `/v1/realtime` 路徑。 |
| Server VAD 未啟用或偵測失敗 | 啟用 `--vad`，確認 FireRedVAD 模型路徑及伺服器日誌。 |
| Partial transcription 被拒絕 | 選擇相容的 commit-only 後端或伺服器設定。 |
| 斷句過多或過慢 | 調整 `-vt`、`-vsd` 與 `Max speech`，分別觀察 ASR 與翻譯延遲。 |
| 有原文但翻譯失敗 | 確認翻譯 API、金鑰、模型 ID、提示詞及 token 預算。 |
| 辨識語言錯誤 | 檢查伺服器或模型的語言設定，懸浮窗的來源語言不會限制 CrispASR 辨識。 |
| 推理過慢導致音訊遺失或重連 | 檢查伺服器日誌與模型速度；待傳音訊佇列超過 12 秒時，用戶端會重連。連線異常期間的緩衝音訊可能被丟棄。 |

## 文件與開發

- [項目結構與升級指南](docs/project_structure.md)。
- 原有更新日誌：[English](livetranslate/resources/changelog/en.md) · [中文](livetranslate/resources/changelog/zh.md)
- 主要模組：`livetranslate/asr/crispasr.py`（WebSocket 用戶端）、`livetranslate/audio/capture.py`（WASAPI）、`livetranslate/pipeline/controller.py`（管線）、`livetranslate/translation/translator.py`（翻譯）、`livetranslate/ui/overlay.py` / `livetranslate/ui/subtitle_window.py`（字幕介面）、`livetranslate/storage/transcripts.py`（持續儲存）。

安裝用戶端依賴及 pytest 後，可執行針對 CrispASR 的回歸測試：

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/integration/test_crispasr.py
```

## 致謝

- [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) — 原始專案（MIT）。
- [CrispASR](https://github.com/CrispStrobe/CrispASR) — ASR 與 VAD 推理框架（MIT）。

## 授權

LiveTranslate 採用 [MIT License](LICENSE)。

可選下載的第三方元件各自適用其授權：CrispASR 與 Silero VAD v6.3（MIT）；Hy-MT3、Cohere Transcribe 2、Cohere Transcribe 2 Nano 與 Haas-ja-v1.0（Apache-2.0）；PLaMo 3 Translate（PLaMo Community License，商業使用另有條件）。

上游專案歸屬、模型來源及授權詳情請參閱 [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt)。LiveTranslate 的 MIT 授權不取代第三方元件的授權或使用條款。
