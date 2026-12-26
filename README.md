# LiveTranslate 桌面版

Windows x64 版以 Vue 3 顯示介面，Tauri 2 管理原生視窗、系統匣及檔案對話框。Python 繼續處理音訊、VAD、CrispASR、翻譯、設定與模型管理。

## 啟動

將整個資料夾放在可寫入的位置。系統需有 Microsoft Edge WebView2 Runtime，使用本機 llama.cpp 時也需要 Windows Terminal（`wt.exe`）。

| 使用情境 | 操作 |
| --- | --- |
| 執行已打包的程式 | 雙擊根目錄的 `LiveTranslate.exe`。請保留同層的 `_internal` 和 `tools`。Python 與依賴已隨附。 |
| 從原始碼直接執行 | 建議安裝 x64 Python 3.12，先執行 `install.bat`，之後用 `_start.bat` 啟動。 |
| 從原始碼製作發行目錄 | 在專案根目錄執行 `build_release.bat`。可直接使用隨附的 Tauri 介面，無須先執行 `install.bat`。 |

由後端建立工作階段並啟動介面。單獨執行 `tools/livetranslate-ui.exe` 會因缺少連線資訊而結束。原始碼套件內隨附的介面執行檔未簽章。

- **沿用設定**　結束舊版並備份 `data`，把整個資料夾複製到新版啟動檔旁。設定在 `data/user_settings.json`，其中可能包含 API 金鑰。可一併複製 `models`、`CrispASR`、`llama.cpp`，或在設定中指向現有目錄。若有自訂絕對路徑，請確認仍然有效。
- **首次設定**　發行目錄不含模型與推論引擎。可依 GPU 偵測結果進行快速設定，或在自訂設定中指定已有的檔案、模型與遠端翻譯 API。下載引擎和模型仍需網路與額外空間。
- **排查啟動問題**　在發行目錄開啟 PowerShell，執行 `.\LiveTranslate.exe --check-bundle` 檢查打包內容。自檢不會連網、啟動介面、開啟音訊裝置或寫入設定。若一般啟動後看不到視窗，請確認 WebView2 已安裝，左鍵點擊系統匣圖示，並查看 `data/logs`。

## 從原始碼打包 PyInstaller onedir

在 Windows x64 上安裝標準 x64 CPython（建議 3.12，支援 3.11～3.14），於原始碼根目錄執行以下命令。

```powershell
.\build_release.bat
```

腳本建立臨時建置環境，通常需連網安裝 `requirements-build.txt` 中的相依套件。它使用 `LiveTranslate.spec` 收集 Python 執行階段、擴充模組、語言檔和更新記錄，並保留獨立的 Tauri 介面。建置完成會自動執行離線自檢，通過後才將成品移入發行目錄。開發用的 `.venv` 不受影響。

首次輸出為 `release\LiveTranslate\LiveTranslate.exe`。若目錄已存在，新目錄名稱會加上時間，避免覆蓋舊版設定與模型。腳本會顯示實際路徑。分發時請複製整個輸出資料夾。發行目錄內的 `data` 和 `models` 會在一般啟動時建立。

| 選項 | 用途 |
| --- | --- |
| `.\build_release.bat -RebuildUI` | 修改 Vue 或 Rust 後先重建介面，再打包。 |
| `.\build_release.bat -PythonVersion 3.12` | 指定已安裝的 Python 次版本。 |
| `.\build_release.bat -PythonExe "D:\Python312\python.exe"` | 使用指定的 x64 Python。 |
| `.\build_release.bat -Version v1.0` | 輸出到 `release\LiveTranslate-v1.0`。若有同名目錄，建置會停止。 |

也可執行 `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\build_release.ps1`，使用相同選項。修改 Python 程式碼後，重新執行打包命令即可。若缺少 `tools/livetranslate-ui.exe`，腳本會自動建置介面。

## 操作與 OBS

- 浮窗可以切換來源語言、目標語言、ASR 及翻譯模型。按 `Ctrl` + `,` 開啟設定。右鍵點選紀錄可複製文字，更多選單可匯出原文、譯文或兩者。匯出範圍為浮窗目前保留的紀錄。
- 浮窗穿透時標題列仍可操作。左鍵點擊系統匣圖示可顯示浮窗並解除穿透。獨立字幕視窗的穿透可由系統匣切換。主浮窗標題列的減號可隱藏視窗，叉號會結束程式。
- 在字幕視窗上按住滑鼠中鍵即可拖曳，放開時儲存位置。開啟字幕視窗的滑鼠穿透會停用拖曳，可在設定或系統匣解除。
- 啟用獨立字幕視窗後，在 OBS 使用「視窗擷取」選擇 **LiveTranslate Subtitle**，執行檔為 `livetranslate-ui.exe`。從較早版本移轉時可能需要重新選取來源。此版沒有提供瀏覽器來源網址。依實機擷取結果核對透明區域、換行和自動隱藏。
- 字幕可分別調整原文、主譯文和附加譯文。背景圖支援 PNG、JPEG、WebP、BMP，每張上限 10 MiB。日誌在浮窗內檢視。監控列的 CPU 與記憶體數值只涵蓋 Python 程序，評估整體資源時還要計入 Tauri、WebView2 和推論引擎。

## 架構與效能

Python 每次啟動介面時建立暫時的 127.0.0.1 連線，使用一次性隨機權杖驗證，再關閉接聽端。Rust 處理視窗與訊息轉送，Vue 使用打包在執行檔中的本機資源。這條通道與翻譯 API 分開，音訊取樣及推論工作留在 Python 後端。

設定與字幕視窗按需建立。傳送事件由獨立執行緒處理，尚未送出的監控值可由最新值取代。當介面來不及接收時，先減少送往介面的日誌，檔案與終端機日誌獨立運作。浮窗沿用紀錄上限，預設保留最近 50 筆。模型下載、硬體探測與設定寫入分開排程。

## 開發（原始碼套件）

- Vue 入口在 `desktop/src/App.vue`，視窗及通訊位於 `desktop/src-tauri/src`，Python 介接在 `livetranslate/desktop`。詳細索引見 `CODEBASE_MAP.md`，測試方式見 `tests/README.md`。
- 僅重建介面時需要 Node.js 22.12+ 或 24、Rust 1.97+（x64 MSVC）、Visual Studio C++ Build Tools 與 Windows SDK。關閉應用程式後執行 `build_ui.bat`，會依鎖定檔安裝前端依賴、建置 Vue、執行前端測試並編譯 Tauri。

## 驗證範圍

隨附的 Tauri 介面執行檔以 GNU 工具鏈交叉建置，另做 MSVC 目標的程式碼檢查。測試涵蓋 Python 回歸、前端狀態、Rust 訊息協定，以及 Chromium 搭配實際 Python 設定服務的互動流程。瀏覽器測試模擬原生視窗、音訊裝置與模型。測試結果無法代表 Windows 實際延遲或記憶體占用。

打包自檢僅涵蓋執行階段與資源載入。建議在相同音源、模型與設定下核對 Windows 實機的首次啟動、WASAPI 回送與麥克風、GPU 推論、跨螢幕 DPI、系統匣和 OBS 擷取。比較新舊介面時可分別記錄冷啟動時間、第一句顯示時間、穩定運行後的整組程序記憶體及 CPU 占用。
