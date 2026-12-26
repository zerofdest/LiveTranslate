@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0desktop" || exit /b 1
where npm.cmd >nul 2>&1 || (
    echo [ERROR] Install Node.js 22.12+ with npm before building the UI.
    exit /b 1
)
where cargo.exe >nul 2>&1 || (
    echo [ERROR] Install Rust stable with the x64 MSVC toolchain and Visual Studio C++ Build Tools.
    exit /b 1
)
set "CARGO_TARGET_DIR=%CD%\src-tauri\target"
call npm.cmd ci --no-fund --no-audit
if errorlevel 1 exit /b 1
call npm.cmd run build
if errorlevel 1 exit /b 1
call npm.cmd test
if errorlevel 1 exit /b 1
cargo.exe build --manifest-path src-tauri\Cargo.toml --locked --release --target x86_64-pc-windows-msvc
if errorlevel 1 exit /b 1
if not exist "..\tools" mkdir "..\tools"
copy /y "%CARGO_TARGET_DIR%\x86_64-pc-windows-msvc\release\livetranslate-ui.exe" "..\tools\livetranslate-ui.exe" >nul
if errorlevel 1 exit /b 1
echo Built tools\livetranslate-ui.exe. Launch from _start.bat.
exit /b 0
