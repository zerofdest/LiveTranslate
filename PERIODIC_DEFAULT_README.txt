將本包解壓至 LiveTranslate 專案根目錄，覆蓋相同路徑的檔案。

預設值集中於 livetranslate/config/defaults.py：

    PERIODIC_ASR_DEFAULT = True

新設定或缺少 periodic_asr 欄位時預設啟用。既有設定明確指定 false 時保留關閉選擇。
設定正規化、ASR 設定建立與字幕顯示策略均讀取此共用預設值。
原有 20 ms 步進、2000 ms 預設間隔與首次觸發時間不變。

本次修改不需要重建 Tauri UI；使用原始碼啟動時，覆蓋檔案後重新啟動程式即可。
若使用 PyInstaller 打包版，則需重新打包 Python 後端。

Python 回歸測試 137 項及 2 個子測試通過。
