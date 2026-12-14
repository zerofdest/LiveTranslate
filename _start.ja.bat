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

:livetranslate
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found.
    echo Please run install.bat first to set up the environment.
    pause
    exit /b 1
)
findstr /i /x /c:"crispasr" ".venv\.livetranslate-ready" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] CrispASR client setup is incomplete.
    echo Please run install.bat again to finish installing and verifying dependencies.
    pause
    exit /b 1
)

echo Starting LiveTranslate...
.venv\Scripts\python.exe main.py
if errorlevel 1 (
    echo [ERROR] LiveTranslate exited with an error.
    pause
)
