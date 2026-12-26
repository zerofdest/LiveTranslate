# silero+euphon 串流適配

以使用者提供的 LiveTranslate(20261226-072934).7z 與 desktop.7z 為基礎修改，已整合 20 ms 定時 ASR 更新。

## 使用前必須完成

1. 在 Windows 執行 `build_ui.bat`，重建 `tools/livetranslate-ui.exe`。需要 Node.js 22.12+、Rust stable（符合 Cargo.toml 的版本）和 Visual Studio C++ Build Tools。
   壓縮檔內的 UI EXE 是原附件中的版本，尚未重建；直接使用舊 EXE 仍會顯示單一選項的下拉框。新 Vue 原始碼已把 VAD Model 改為唯讀輸入欄。
2. 使用包含 CrispASR 提交 `13647155160146c922dca0176cde0a43e1b0ac52` 或後續提交的執行環境。此次對照的最新 main 是 [`c8621443d678b8335fb980ce93697b904a3c345b`](https://github.com/CrispStrobe/CrispASR/commit/c8621443d678b8335fb980ce93697b904a3c345b)。將同一次建置的 `crispasr.exe`、`crispasr.dll` 與相關 GGML DLL 放到設定的 CrispASR 目錄。
   `crispasr.exe --help` 必須包含 `silero+euphon`。v0.8.60／v0.8.61 正式發行包早於此功能，不能使用；版本號相同的近期原始碼建置可透過功能檢查。
3. VAD 模型目錄內需有以下兩檔，設定頁的 VAD 下載按鈕會下載兩者：

   - `ggml-silero-v6.3.0.bin`
   - `euphon-vad-r-q8_0.gguf`

4. 啟動 `_start.bat`。舊設定會自動固定為 `silero+euphon`，原有模型目錄和門檻參數繼續使用。

## 行為

- VAD Model 固定顯示唯讀的 `silero+euphon`；設定載入、提交與 runtime 建立均固定使用此組合。
- 原生 C API 直接載入 `Silero絕對路徑+Euphon絕對路徑`，由 CrispASR 融合機率並持續保留兩個模型的狀態。
- 輸入為 16 kHz mono float32，原生 VAD 使用 320 samples／20 ms。音訊擷取預設也改為 20 ms；自訂擷取區塊仍由 VAD worker 重新分塊，尾端不足一個完整影格的 PCM 不會補零推論。
- 首次呼叫 detect，之後一律呼叫 continue。ASR 靜音切段、Max speech 切段與標點切段不會重置原生 VAD 狀態。
- 移除單 Silero 專用的 64-sample context 啟用呼叫，避免雙模型 context 初始化失敗。
- Periodic ASR interval 的最小值與步進皆為 20 ms，預設為 2000 ms；首次 ASR 固定在每輪語音的 2000 ms 觸發。預設後續門檻為 4000、6000、8000 ms；達到 Max speech 時仍由長度限制結束該輪。切換後續間隔不改變首次 2000 ms 的門檻。
- 最大間隔仍不得超過 Max speech 的一半，並向下取整至 20 ms 的倍數。一般 Max speech 最小值改為 0.020 秒，Periodic 模式為 0.040 秒。Python 原生影格、擷取時間、定時計算、UI 步進與範圍提示使用共用設定來源。
- 載入舊設定時，舊的 2048 ms 遷移為 2000 ms；其他舊 32 ms 倍數向下對齊至 20 ms，例如 1024 → 1020 ms，另按 Max speech 上限限制。遷移不會立即寫回磁碟；下一次儲存時持久化。新提交的間隔必須符合 20 ms 步進，無效值會被拒絕。
- 模型檢查需兩檔皆存在。雙模型缺一時會顯示缺少的檔名；下載對話框列出兩個獨立連結。
- 點擊 VAD 模型的下載按鈕，兩個檔名、大小與完整連結會同時出現，可一次複製兩個連結。Euphon 使用 CrispASR 指定的 TetiAI Q8_0 版本；Silero 檔案為 GGML `.bin`，不更改副檔名。
- Settings 視窗建立與重新開啟時均關閉 Always on top。
- CrispASR 自動更新暫停，避免用不支援雙模型的正式發行包覆蓋新建置。Quick setup 需先在預設 CrispASR 目錄放好相容執行環境，再下載其餘五檔；Custom 可設定其他執行環境目錄。
- 原生雙模型路徑以 `+` 分隔，模型所在路徑不得包含 `+`。

## 驗證與限制

Python 回歸測試 137 通過（另 2 個 subtests），Vue production build 成功，前端測試 10 通過。Linux 環境中以臨時 stub 隔離 Windows 專用音訊套件；stub 未納入交付檔。

尚未在 Windows 重建 UI EXE，也未用實際 CrispASR DLL／模型／WASAPI 裝置驗證。Chromium UI 整合測試因環境缺少瀏覽器執行檔而未能啟動。此包未附新版 CrispASR 二進位檔或模型權重。

原始介面與串流實作參照：

- [原生雙模型載入、320-sample hop 與持續推論](https://github.com/CrispStrobe/CrispASR/blob/c8621443d678b8335fb980ce93697b904a3c345b/src/crispasr.cpp)
- [公開 C API](https://github.com/CrispStrobe/CrispASR/blob/c8621443d678b8335fb980ce93697b904a3c345b/include/crispasr.h)
- [雙模型功能引入提交](https://github.com/CrispStrobe/CrispASR/commit/13647155160146c922dca0176cde0a43e1b0ac52)

配套模型的直接下載連結（與 CrispASR 的固定版本相同）：

| 模型 | 檔案／下載連結 | 大小 |
| --- | --- | --- |
| Euphon VAD-R Q8_0 | [euphon-vad-r-q8_0.gguf](https://huggingface.co/tetiai/euphon-vad-r-GGUF/resolve/b5aae6f9348292cd5b737601e8eedbc9fb87d5cc/euphon-vad-r-q8_0.gguf?download=true) | 7,173,184 bytes |
| Silero VAD v6.3 | [ggml-silero-v6.3.0.bin](https://huggingface.co/cstr/silero-vad-GGUF/resolve/baa429e63d02402131ff3ed4369e9b40d4981627/ggml-silero-v6.3.0.bin?download=true) | 885,098 bytes |

來源：[CrispASR 模型 URL 定義](https://github.com/CrispStrobe/CrispASR/blob/c8621443d678b8335fb980ce93697b904a3c345b/examples/cli/crispasr_vad_cli.cpp)。
