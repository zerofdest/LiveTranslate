@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "PATH=%LOCALAPPDATA%\Microsoft\WinGet\Links;%PATH%"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found.
    echo Please run install.bat first to set up the environment.
    echo.
    pause
    exit /b 1
)

findstr /i /x /c:"crispasr" ".venv\.livetranslate-ready" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] CrispASR client setup is incomplete.
    echo Please run install.bat again to finish installing and verifying dependencies.
    echo.
    pause
    exit /b 1
)

if not exist "tools\livetranslate-ui.exe" (
    echo [ERROR] Missing desktop executable. Run build_ui.bat first.
    pause
    exit /b 1
)
echo Starting LiveTranslate...
.venv\Scripts\python.exe -X "pycache_prefix=%~dp0__pycache__" -m livetranslate
if errorlevel 1 (
    echo.
    echo [ERROR] LiveTranslate exited with an error.
    pause
)
