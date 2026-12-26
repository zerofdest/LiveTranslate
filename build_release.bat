@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Keep the parent alive even if the child hits a CMD parser error or EXIT.
if defined LIVETRANSLATE_BUILD_RELEASE_CHILD goto :build
set "LT_BUILD_PAUSE=1"
if defined CI set "LT_BUILD_PAUSE="
if defined LIVETRANSLATE_BUILD_NO_PAUSE set "LT_BUILD_PAUSE="
set "LIVETRANSLATE_BUILD_NO_PAUSE=1"
set "LIVETRANSLATE_BUILD_RELEASE_CHILD=1"
echo [BUILD] LiveTranslate release
"%ComSpec%" /d /v:off /s /c ""%~f0" %*"
set "LT_BUILD_RC=%errorlevel%"
echo.
if "%LT_BUILD_RC%"=="0" echo [OK] Release build completed.
if not "%LT_BUILD_RC%"=="0" echo [ERROR] Release build failed. Exit code: %LT_BUILD_RC%. See the output above.
echo.
if defined LT_BUILD_PAUSE pause
exit /b %LT_BUILD_RC%

:build
set "LIVETRANSLATE_BUILD_RELEASE_CHILD="
if not exist "%~dp0scripts\build_release.ps1" goto :missing_script
if not exist "%~dp0LiveTranslate.spec" goto :missing_project
pushd "%~dp0"
if not "%errorlevel%"=="0" exit /b 1
where powershell.exe >nul 2>&1
if not "%errorlevel%"=="0" goto :missing_powershell
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build_release.ps1" %*
exit /b %errorlevel%

:missing_script
echo [ERROR] Missing release builder: "%~dp0scripts\build_release.ps1"
echo Extract the scripts folder into the project root before running this file.
exit /b 1

:missing_project
echo [ERROR] Missing PyInstaller specification: "%~dp0LiveTranslate.spec"
echo Extract all build support files into the project root before running this file.
exit /b 1

:missing_powershell
echo [ERROR] powershell.exe was not found in PATH.
echo Windows PowerShell is required by scripts\build_release.ps1.
exit /b 1
