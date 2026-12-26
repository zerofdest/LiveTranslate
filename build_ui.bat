@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Keep the parent alive even if the child hits a CMD parser error or EXIT.
if defined LIVETRANSLATE_BUILD_UI_CHILD goto :build
set "LT_BUILD_PAUSE=1"
if defined CI set "LT_BUILD_PAUSE="
if defined LIVETRANSLATE_BUILD_NO_PAUSE set "LT_BUILD_PAUSE="
set "LIVETRANSLATE_BUILD_NO_PAUSE=1"
set "LIVETRANSLATE_BUILD_UI_CHILD=1"
echo [BUILD] LiveTranslate UI
"%ComSpec%" /d /v:off /s /c ""%~f0" %*"
set "LT_BUILD_RC=%errorlevel%"
echo.
if "%LT_BUILD_RC%"=="0" echo [OK] UI build completed.
if not "%LT_BUILD_RC%"=="0" echo [ERROR] UI build failed. Exit code: %LT_BUILD_RC%. See the output above.
echo.
if defined LT_BUILD_PAUSE pause
exit /b %LT_BUILD_RC%

:build
set "LIVETRANSLATE_BUILD_UI_CHILD="
if not exist "%~dp0desktop\package.json" goto :missing_source
if not exist "%~dp0desktop\src-tauri\Cargo.toml" goto :missing_source
pushd "%~dp0desktop"
if not "%errorlevel%"=="0" exit /b 1
where npm.cmd >nul 2>&1
if not "%errorlevel%"=="0" goto :missing_npm
where cargo.exe >nul 2>&1
if not "%errorlevel%"=="0" goto :missing_cargo
set "CARGO_TARGET_DIR=%CD%\src-tauri\target"
echo [1/4] Installing frontend dependencies...
call npm.cmd ci --no-fund --no-audit
if not "%errorlevel%"=="0" exit /b
echo [2/4] Building the frontend...
call npm.cmd run build
if not "%errorlevel%"=="0" exit /b
echo [3/4] Running frontend tests...
call npm.cmd test
if not "%errorlevel%"=="0" exit /b
echo [4/4] Building the Windows UI executable...
cargo.exe build --manifest-path src-tauri\Cargo.toml --locked --release --target x86_64-pc-windows-msvc
if not "%errorlevel%"=="0" exit /b
if not exist "..\tools\" mkdir "..\tools"
if not "%errorlevel%"=="0" exit /b
copy /y "%CARGO_TARGET_DIR%\x86_64-pc-windows-msvc\release\livetranslate-ui.exe" "..\tools\livetranslate-ui.exe"
if not "%errorlevel%"=="0" exit /b
echo [OK] Built tools\livetranslate-ui.exe. Launch from _start.bat.
exit /b 0

:missing_source
echo [ERROR] UI source is incomplete beside this BAT file.
echo [ERROR] Expected: "%~dp0desktop\package.json"
echo [ERROR] Expected: "%~dp0desktop\src-tauri\Cargo.toml"
echo Extract the build files into the project root before running this file.
exit /b 1

:missing_npm
echo [ERROR] npm.cmd was not found in PATH.
echo Install Node.js 22.12+ with npm, then open this file again.
exit /b 1

:missing_cargo
echo [ERROR] cargo.exe was not found in PATH.
echo Install Rust stable with the x64 MSVC toolchain and Visual Studio C++ Build Tools.
echo Open this file again after installation.
exit /b 1
