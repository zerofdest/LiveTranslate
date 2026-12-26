# Windows 建置啟動修正

將修正包解壓至專案根目錄並覆蓋同名檔案，保留 `scripts/` 子目錄。執行檔仍由你在 Windows 建置。

## 雙擊行為

- `build_ui.bat`、`build_release.bat` 會將建置工作放在獨立 CMD 子程序中執行，主視窗即時保留輸出。
- 成功或失敗後均會顯示退出碼或成功訊息並等待按鍵。子程序遇到 CMD 語法錯誤、外部工具退出或 PowerShell 失敗，也會回到外層視窗。
- 缺少 UI 原始碼、npm、Cargo、release PowerShell 腳本或 PyInstaller spec 時，會指出缺少的項目。
- release 內部呼叫 UI 建置時不會多次暫停；CI 或已設定 `LIVETRANSLATE_BUILD_NO_PAUSE` 的程序也不暫停。
- BAT 使用 ASCII、CRLF，停用延遲展開；路徑加引號，工作目錄以 `pushd` 設定。非零退出碼（含原生工具的負數崩潰碼）會傳回外層。

## 本次補齊的檔案

兩個 BAT，以及 `scripts/build_release.ps1`、`scripts/common.ps1`、`scripts/pyi_windows.py`、`requirements.txt`、`requirements-build.txt`、`LiveTranslate.spec`。

release 腳本使用已更新的版本：優先使用啟用中的 venv，再找專案 `.venv`；有效的既有 venv 直接重用。之後依序嘗試 Python 3.14、3.13、3.12、3.11；只在選到全域 Python 時建立臨時 venv。顯式指定 `-PythonExe` 或 `-PythonVersion` 仍有效。

## 使用

1. 先雙擊 `build_ui.bat` 建置目前修改過的 UI。需要 Node.js 22.12+、Rust stable、x64 MSVC toolchain 及 Visual Studio C++ Build Tools。
2. 再雙擊 `build_release.bat` 建置 PyInstaller onedir。也可從終端傳入 `-RebuildUI`，由 release 一併建置 UI。
3. 若建置失敗，主視窗會停住；保留最後一段錯誤訊息即可進一步定位，無需追拍閃退畫面。

目前環境是 Linux，沒有 Windows CMD／PowerShell／MSVC；已檢查檔案編碼、路徑、標籤與退出流程，未宣稱 Windows 實機建置通過。
