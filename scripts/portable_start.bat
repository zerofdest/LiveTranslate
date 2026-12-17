@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "PATH=%LOCALAPPDATA%\Microsoft\WinGet\Links;%PATH%"
if not exist ".venv\Scripts\python.exe" goto setup
findstr /i /x /c:"crispasr" ".venv\.livetranslate-ready" >nul 2>&1
if errorlevel 1 goto setup
goto launch

:setup
    echo First run: setting up environment. This downloads Python and dependencies and may take several minutes...
    powershell -ExecutionPolicy Bypass -File "%~dp0scripts\bootstrap.ps1"
    if errorlevel 1 (
        echo.
        echo [ERROR] Setup failed. See messages above.
        pause
        exit /b 1
    )

:launch
echo Starting LiveTranslate...
.venv\Scripts\python.exe -m livetranslate
if errorlevel 1 (
    echo.
    echo [ERROR] LiveTranslate exited with an error.
    pause
)
