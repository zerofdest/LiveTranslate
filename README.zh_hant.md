# LiveTranslate
> [CrispASR](https://github.com/CrispStrobe/CrispASR) 分支
**One C++ binary, 154 backends — 73 of them TTS engines — plus multilingual text translation, zero Python dependencies.**

[English](README.md) · **繁體中文** · [简体中文](README.zh.md) · [日本語](README.ja.md)

基於擷取 Windows 的系統播放音訊或麥克風音訊的即時翻譯字幕

## 主要特點

- **全模型+UI 3 秒啟動。** 
- **Vue 3 + Tauri 2 輕量 WebUI, 23MB zip**
- **最前沿模型，本機語音辨識與翻譯一條龍。** 
  - 藉由 CrispASR 內置所有vad與asr相關模型，理論上另有執40多種backend可接入。
  - VAD採用 Silero VAD 6.3 + Euphon VAD-R 平均streaming，Cohere 2 一模型多語識別，日語特化另Haas-ja v1.5
  - 藉由 llama.cpp 自帶啓動翻譯模型，PLaMo 3 Translate 2B 解決主要語言互譯， Hy-MT3 1.8B 擴展冷門多語種 
  - 翻譯模型一鍵啓動兼容主流openai接口，適配絕大多數外部翻譯項目工具。特別適配[YoutubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher)，直翻直播現有文本
- **不依賴沈默間隔的 Periodic 模式斷句** 不必像streaming asr那樣降低準確率的同時、多人說話不斷仍能保障斷句與跟上節奏。
- **支持麥克風輸入與obs直播推流** 

## 支援語言

語音辨識與翻譯在 LiveTranslate 中各有獨立的語言選單。

| 模型 | LiveTranslate 可選語言 |
| --- | --- |
| **Cohere Transcribe 2／2 Nano** · 14 種辨識語言 | 日語 `ja`、英語 `en`、中文 `zh`、韓語 `ko`、法語 `fr`、德語 `de`、西班牙語 `es`、葡萄牙語 `pt`、義大利語 `it`、荷蘭語 `nl`、波蘭語 `pl`、希臘語 `el`、阿拉伯語 `ar`、越南語 `vi`。另可選自動偵測 `auto`。 |
| **Haas-ja v1.5** · 1 種辨識語言 | 日語 `ja`。 |
| **PLaMo 3 Translate** · 15 個翻譯目標 | 日語 `ja`、英語 `en`、簡體中文 `zh-hans`、繁體中文 `zh-hant`、韓語 `ko`、阿拉伯語 `ar`、德語 `de`、西班牙語 `es`、法語 `fr`、印尼語 `id`、義大利語 `it`、荷蘭語 `nl`、俄語 `ru`、泰語 `th`、越南語 `vi`。 |
| **Hy-MT3** · 33 個翻譯目標 | 簡體中文 `zh-hans`、繁體中文 `zh-hant`、英語 `en`、日語 `ja`、韓語 `ko`、法語 `fr`、德語 `de`、義大利語 `it`、西班牙語 `es`、葡萄牙語 `pt`、俄語 `ru`、波蘭語 `pl`、捷克語 `cs`、荷蘭語 `nl`、烏克蘭語 `uk`、阿拉伯語 `ar`、波斯語 `fa`、土耳其語 `tr`、希伯來語 `he`、印地語 `hi`、孟加拉語 `bn`、烏爾都語 `ur`、古吉拉特語 `gu`、泰米爾語 `ta`、泰盧固語 `te`、馬拉地語 `mr`、越南語 `vi`、泰語 `th`、馬來語 `ms`、印尼語 `id`、菲律賓語 `tl`、高棉語 `km`、緬甸語 `my`。 |

- **語音辨識。** Cohere 對普通話、希臘語、阿拉伯語和荷蘭語的辨識表現相對較弱。Haas-ja v1.5 的日語辨識表現尤其好。
- **PLaMo 3 Translate。** 本項目內建語言選項只保留了效果較好者。中文、日語和英語之間的互譯表現良好，涉及俄語的翻譯仍相對較弱。
- **Hy-MT3。** 涉及泰米爾語 `ta`、馬拉地語 `mr`、烏爾都語 `ur`、緬甸語 `my`、高棉語 `km`、泰盧固語 `te` 的翻譯相對較弱。

## 快速開始

1. 從 [Releases](https://github.com/zerofdest/LiveTranslate/releases) 下載並解壓縮 `Livetranslate-Windows-x64.zip`，執行 `LiveTranslate.exe`。若從原始碼執行，請見[原始碼啟動方式](docs/INSTALLATION.md#run-from-source)。
2. 快速設定僅適用於單張主流消費級獨立顯示卡，例如 NVIDIA RTX 20 系列以上或 AMD Radeon 獨顯，會自動下載執行套件與模型。若有雙顯卡、多組驅動程式、內顯，或想自行調校效能等複雜情況，建議選擇「自訂」。 GPU 偵測完成後，選擇日語特化或多語言通用，再按**下載**。
   可選擇同時下載的檔案數（預設 4）。快速設定依序檢查預設目錄、`CRISPASR_PATH`、`LLAMA_CPP_PATH` 或 `LLAMA_PATH`，再檢查 `PATH`，分別沿用符合要求的引擎。若需安裝 CUDA 版 llama.cpp，對應的 `cudart` 套件一律排在 llama.cpp ZIP 之後。
3. 若選擇自訂，請在**設定 → VAD / ASR** 指定 CrispASR 目錄、ASR 與兩個 VAD 模型檔共用的模型路徑，以及 ASR 模型。可使用各模型旁的下載按鈕下載模型。接著選擇播放裝置、麥克風，或同時使用兩者。
4. 若要手動設定本機翻譯，請在**設定 → 翻譯**選擇 **llama.cpp Local**，指定 llama.cpp 與 GGUF 模型的目錄。若已有翻譯服務，選擇 **OpenAI-compatible API**，填入 API 基礎網址、模型 ID，以及服務要求的 API 金鑰。選擇原文與目標語言後按下**確認**，再播放音訊或對麥克風說話以確認字幕。

## Custom
### Windows x64 執行套件怎麼選

**先看顯卡型號，再看驅動版本。CrispASR 和 llama.cpp 可以各選不同的後端。** CrispASR 的 `crispasr-windows-x86_64-cuda13.zip` 使用 CUDA 13.0，llama.cpp b13368 的 CUDA 13 套件使用 13.5。NVIDIA 使用者可執行 `nvidia-smi`，查看顯卡型號及 `CUDA Version`（新版顯示 `CUDA UMD Version`）。這個欄位顯示驅動所支援的 CUDA 版本。

下表列的是檔名後綴。CrispASR 的 Windows x64 ZIP 以 `crispasr-windows-x86_64-` 開頭。llama.cpp 以 `llama-b13368-bin-win-` 開頭。CrispASR 請選含v0.8.62及以後的版本（這個版本才支持haas-ja-v1.5與Silero VAD 6.3 + Euphon VAD-R 平均）。

#### NVIDIA 顯卡

**一般如果驅動版本低於13.0就推薦更新，一個是版本新，其二cu13的發行包體積小得多，其三CrispASR的一個cuda13.zip就包括CLI與LIB不用像其他包一樣還得分開下**
| 顯卡與驅動 | CrispASR 首選 | llama.cpp 首選 |
| --- | --- | --- |
| **RTX 50 系列**，例如 5060、5070 Ti、5090，驅動支援 **CUDA 13.5 以上** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip` |
| **RTX 50 系列**，驅動目前只能用 **CUDA 13.0–13.4** | `crispasr-windows-x86_64-cuda13.zip` | 無法更新驅動時先用 `vulkan-x64.zip`。想用 CUDA，可實測 13.5 套件的次版本相容性。 |
| **RTX 50 系列**，驅動仍在 **CUDA 12.8–12.9** | `libcrispasr-windows-x86_64-cuda.tar.gz`，內含 CUDA 12.8，支援 Blackwell | `vulkan-x64.zip`。更新至支援 CUDA 13.5 的驅動後，再選 CUDA 13.5 套件。 |
| **GTX 16／RTX 20、30、40 系列**，驅動支援 **CUDA 13.5 以上** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip`。已穩定使用 12.4 的電腦可繼續沿用。 |
| **同上**，驅動支援 **CUDA 13.0–13.4** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-12.4-x64.zip` 是穩妥的起點。想用 13.5，可在相同驅動下實測。 |
| **同上**，驅動仍在 **CUDA 12.x** | **12.8 起**選 `libcrispasr-windows-x86_64-cuda.tar.gz`。**12.6 至低於 12.8** 選 `libcrispasr-windows-x86_64-cuda126.tar.gz`。**12.4–12.5** 且無法更新時，先選 `libcrispasr-windows-x86_64-vulkan.tar.gz`。 | 驅動支援 **12.4 以上**選 `cuda-12.4-x64.zip`。更舊且無法更新時，先用 `vulkan-x64.zip`。 |
| **GTX 10 系列（Pascal）或 TITAN V（Volta）** | 驅動支援 **12.8 以上**選 `libcrispasr-windows-x86_64-cuda.tar.gz`，支援 **12.6 至低於 12.8** 選 `libcrispasr-windows-x86_64-cuda126.tar.gz`。更舊的驅動可先試 Vulkan。 | `cuda-12.4-x64.zip`，確認能在顯卡上完成推論。失敗就改用 `vulkan-x64.zip`。 |
| **GTX 750 Ti、GTX 960 等 Maxwell 顯卡** | 顯示驅動能提供 Vulkan 運算時選 `libcrispasr-windows-x86_64-vulkan.tar.gz`，否則用 CPU。CrispASR 的 Windows CUDA 12 預編譯套件從 Pascal 起算。 | 先用 `vulkan-x64.zip`，Vulkan 不可用時用 `cpu-x64.zip`。 |

**CUDA 13.0–13.4 的驅動有機會執行 13.5 套件。** NVIDIA 將 CUDA 13.5 對應到 **R620**，並允許 **R580 起**的 13.x 驅動在一定條件下執行較新的同代程式。若程式需要新版驅動功能，或需要由舊驅動即時編譯較新的 PTX，仍可能失敗。RTX 50 的情況也要看 GPU 架構。CUDA 12.4 無法原生編譯 Blackwell 核心，是否能靠相容 PTX 執行取決於該套件的建置方式，所以在 RTX 50 上優先選 CUDA 13.5 或 Vulkan。GTX 10 等舊卡即使顯示 CUDA 13，也應沿用支援該架構的 CUDA 12 套件。

> **CrispASR CUDA。** 第一次安裝選 `libcrispasr-windows-x86_64-cuda.tar.gz`、`libcrispasr-windows-x86_64-cuda126.tar.gz` 或 `crispasr-windows-x86_64-cuda13.zip` 的完整版本，內附對應的 CUDA 執行階段 DLL。`non-cuda` 是省略這些 DLL 的精簡包，適合已備妥同版配套 DLL 的使用者。LiveTranslate 優先從 CrispASR 目錄載入 DLL；缺少 CUDA 執行階段 DLL 時，再搜尋 `CUDA_PATH`（含 `bin/x64`、`bin`）及 `PATH`。DLL 載入時不另行校驗 CUDA 版本。
#### AMD、Intel 與純 CPU 電腦
**一般在amd gpu外不推薦別的設備**。本項目未做低性能適配或實現，主要原因在於哪怕是目前的頂尖輕量化模型比如[TinyASR](https://huggingface.co/TelegramMessenger/TinyASR)，在官方評測中尚且自己表明錯誤數近乎cohere2的兩倍，遠遠沒有達到比較能看的地步

UPDATE: 好吧，[peel-listen-1](https://huggingface.co/BananaPeelLabs/peel-listen-1)似乎比較可用了，但是翻譯模型目前還是比較存在問題，要是能搭配[VoxNexus-MT-0.6B](https://huggingface.co/voxnexusai/VoxNexus-MT-0.6B-GGUF)就好了，不過這玩意桌面端適配貌似還是依託，而且我用cpu跑的話一句一秒延遲都不少見（這還是不支持上下文純單句翻譯的情況下），所以實際還是不太行

| 常見硬體 | CrispASR 首選 | llama.cpp 首選 |
| --- | --- | --- |
| **AMD RX 6600／6700 XT／6800 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz`，使用 AMD 顯示驅動 | `vulkan-x64.zip` |
| **AMD RX 7800 XT／7900 XTX／9070 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz` | 先用 `vulkan-x64.zip`。若該顯卡和驅動可用 `rocm-10.0-x64.zip`，可用實際要跑的翻譯模型比較延遲。 |
| **Intel Arc A750／A770／B580** | `libcrispasr-windows-x86_64-vulkan.tar.gz`，使用 Intel 顯示驅動 | 先用 `vulkan-x64.zip`。Windows 11 上可比較 `sycl-x64.zip`，尤其是 Vulkan 有相容性或速度問題時。 |
| **只有新款內顯**，例如 Radeon 780M／890M、Core Ultra 內建 Arc | 可先用 `libcrispasr-windows-x86_64-vulkan.tar.gz`。共享記憶體吃緊時，讓 ASR 使用 CPU。 | 先用 `vulkan-x64.zip` 搭配較小的翻譯模型。若內顯推論延遲較高，改用 `cpu-x64.zip`。 |
| **舊 Intel UHD、無可用 GPU，或只想用 CPU** | 有 AVX2、FMA 的 CPU 用 `libcrispasr-windows-x86_64.tar.gz`。舊 CPU 選 `libcrispasr-windows-x86_64-cpu-legacy.tar.gz`。 | `cpu-x64.zip` |

對 AMD 和 Intel，**Vulkan 是容易部署的起點**。ROCm 與 SYCL 的表現會隨驅動、模型和量化而變。若要比較，使用同一個 GGUF，測 LiveTranslate 實際翻譯短句的延遲。Intel 的 `openvino-2026.5-x64.zip` 預設使用 CPU，有確認目標模型與 GPU／NPU 相容後再選。

### 自編譯CrispASR
為什麼有必要：

CrispASR在發佈新模型支持或者較重大bug修復之後不會立刻發新release。實際上，在本項目做完haas-ja-v1.5與雙vad配置之後，CrispASR還沒推出相關功能的release v0.8.62，因此現在項目內置的CrispASR下載只能下的舊版release，**是沒辦法使用本項目目前的基礎功能比如vad的**。

官方編譯教學見：
https://github.com/CrispStrobe/CrispASR/blob/main/docs/install.md#windows-convenience-scripts

我做了兩個更完善的編譯bat：
[check-environment.bat](docs\check-environment.bat)、[build-crispasr.bat](docs\build-crispasr.bat)

- git clone 的 [CrispASR](https://github.com/CrispStrobe/CrispASR) 或者你的fork 到任意一個地方，將兩個bat放在CrispASR文件夾同目錄
- 運行check-environment.bat解決環境問題
- 運行build-crispasr.bat
  - rtx50: `build-crispasr.bat rtx50 -j 16`
  - 通用cuda: `build-crispasr.bat cuda -j 16`
  - vulkan: `build-crispasr.bat vulkan -j 16`
  - `-j `爲平行編譯數，cpu頂不住就調低

## OBS 與 YouTubeLiveChatFlusher

- **OBS。** 在**設定 → 字幕**啟用 OBS 字幕並套用設定。在 OBS 新增**瀏覽器來源**，貼上 LiveTranslate 顯示的本機網址（預設 `http://127.0.0.1:8765/`），來源尺寸可先設成 **1920 × 300**。把字幕來源放在影片來源上方。隱藏桌面字幕視窗時，OBS 字幕仍可獨立運作。
- **YouTubeLiveChatFlusher。** 啟動內建本機翻譯模型後，到**設定 → 翻譯**複製完整的 Chat Completions 網址。在 Flusher 選擇 **POST**、**OpenAI-compatible API** 與 **OpenAI** 回應格式，貼上網址並用 `flusher` 作為 API 金鑰。若工具要求模型 ID，就填入已選用的模型。在 LiveTranslate 設定翻譯語言。其他 OpenAI 相容工具可使用以 `/v1` 結尾的基礎網址，以及 `GET /v1/models` 列出的模型 ID。Hy-MT3 的閘道連接埠可能在重啟後變動，屆時請重新複製網址。[詳細設定](docs/INSTALLATION.md)
  - **接入YouTubeLiveChatFlusher或者外部翻譯項目、工具的話，建議將`--parallel`設爲4並將相應`—ctx-size`與`-n-predict`大概翻四倍**

## 模型測評與 benchmark

專案報告涵蓋 **PLaMo 3 Translate 2B 與 Hy-MT3 1.8B 對比**、**歷史上下文的格式**，以及使用 **0、3、6 或 8 段歷史原文**的差異。在專案的日語直播轉繁體中文測試中，PLaMo 3 2B 的譯文較穩定。若用 PLaMo 翻譯同類內容，可從前 3 段原文開始。[Benchmark 索引](docs/benchmark/README.md) 

## 參數設定
除非你知道自己在做什麼，不要更改Periodic 模式下的最短靜音
| 參數 | 用途 |
| --- | --- |
| VAD 正／負閾值 | 達到正閾值時進入語音狀態，低於負閾值時開始檢查是否結束。預設分別為 0.50／0.35。 |
| 最短語音／最短靜音 | 過濾短暫聲響，並在靜音持續足夠時間後確認語音結束。預設最短語音 320 ms，Periodic 模式最短靜音 1000 ms，依靜音結束分段的模式為 250 ms。 |
| Periodic ASR／間隔／Max speech | 新一輪語音開始後 2 秒首次檢查，之後按設定間隔檢查（預設 2000 ms）。Max speech 限制目前視窗長度，Periodic 模式預設 10 秒，依靜音結束分段的模式為 5 秒。 |
| 依語言指定 ASR 模型 | 日語預設選用 Haas-ja v1.5。其他語言與自動辨識使用指定的多語模型。Cohere Nano 的模型檔較小。 |
| Context size／Max generation／Parallel | 分別控制 llama.cpp 的上下文預算、每次請求的最大生成 token 數及伺服器並行槽位。本機預設 768 tokens、384 tokens、1 個槽位。 |
| Port／Cache RAM／Timeout | 設定本機連接埠、供 llama.cpp 提示詞快取使用的主記憶體上限，以及翻譯請求等待時間。PLaMo 閘道預設為 9999。Hy-MT3 的設定值用於推論伺服器，閘道另用一個連接埠。 |
| 歷史原文／詞彙表／提示詞／採樣 | 控制前文、用語、翻譯指令及輸出變化程度。內建本機翻譯預設使用前 3 段原文（[評測見](docs\benchmark\plamo_history_values.en.md)）。可用選項取決於後端和模型。 |
| 字幕圖層與樣式 | 選擇原文和譯文圖層、附加目標語言、字型、版面、顯示時間與 OBS 輸出。 |

完整欄位、預設值與可調範圍請見[參數設定參考](docs/SETTINGS.md)。

## 技術文件

- [架構與程式流程](docs/ARCHITECTURE.md)說明音訊擷取、原生推論、Periodic 分段、翻譯路由、設定套用及字幕同步。
- [安裝與整合](docs/INSTALLATION.md)說明執行套件選擇、從原始碼啟動、翻譯閘道，以及 Flusher 和 OBS 的設定方式。
- [參數設定參考](docs/SETTINGS.md)逐項說明 VAD、ASR、本機模型、API、詞彙表及顯示選項。

## 致謝


- [CrispASR](https://github.com/CrispStrobe/CrispASR) 提供原生辨識和 VAD。專案使用 [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF)、[Haas-ja](https://huggingface.co/cstr/Haas-ja-v1.5-GGUF)、[Silero VAD](https://github.com/snakers4/silero-vad) 及 [Euphon VAD-R](https://huggingface.co/tetiai/euphon-vad-r-GGUF)。
- [llama.cpp](https://github.com/ggml-org/llama.cpp) 執行 [Preferred Networks 的 PLaMo 3 Translate](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) 與 [Tencent Hunyuan 的 Hy-MT3](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF)。
- 桌面介面使用 [Tauri](https://tauri.app/) 和 [Vue](https://vuejs.org/)。音訊使用 [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) 及參考 [SpeexDSP](https://github.com/xiph/speexdsp) 實作的重取樣器。字幕與文字翻譯分別可整合 [OBS Studio](https://obsproject.com/) 和 [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher)。

## 授權

LiveTranslate 採用 [BSD 3-Clause License](LICENSE)。第三方執行環境、函式庫與模型權重適用[各自的授權](THIRD-PARTY-NOTICES.txt)。
