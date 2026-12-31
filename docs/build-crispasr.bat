@echo off
setlocal EnableExtensions DisableDelayedExpansion

:: Usage: build-crispasr.bat [rtx50|cuda|vulkan] [-j N] ["CrispASR directory"]
set "profile=rtx50"
set "jobs=16"
set "repo_dir=%~dp0CrispASR"

:parse_args
if "%~1"=="" goto :args_done
if /i "%~1"=="-h" goto :help
if /i "%~1"=="--help" goto :help
if /i "%~1"=="-j" (
    if "%~2"=="" goto :bad_args
    set "jobs=%~2"
    shift /1
    shift /1
    goto :parse_args
)
if /i "%~1"=="rtx50" (
    set "profile=rtx50"
    shift /1
    goto :parse_args
)
if /i "%~1"=="cuda" (
    set "profile=cuda"
    shift /1
    goto :parse_args
)
if /i "%~1"=="vulkan" (
    set "profile=vulkan"
    shift /1
    goto :parse_args
)
if /i "%~1"=="vulcan" (
    set "profile=vulkan"
    shift /1
    goto :parse_args
)
:: An optional repository directory must be the final argument.
if not "%~2"=="" goto :bad_args
set "repo_dir=%~1"
if "%repo_dir:~0,1%"=="-" goto :bad_args

:args_done
setlocal enabledelayedexpansion
:: Enter the selected repository and update it.
cd /d "!repo_dir!"
if errorlevel 1 (
    echo [ERROR] Cannot enter repository: !repo_dir!
    goto :failed
)
echo [INFO] Repository: !CD!
echo [INFO] Build template: !profile!
echo [INFO] Parallel jobs: !jobs!

git switch main
if errorlevel 1 goto :failed

git pull --ff-only origin main
if errorlevel 1 goto :failed

git remote get-url upstream >nul 2>&1
if not errorlevel 1 (
    git pull --no-rebase upstream main && git submodule sync --recursive && git submodule update --init --recursive
) else (
    git submodule sync --recursive && git submodule update --init --recursive
)

if errorlevel 1 (
    echo [ERROR] Git update failed.
    goto :failed
)

:: Find vswhere.exe
set "vswhere=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "!vswhere!" (
    echo [ERROR] vswhere.exe not found. Please install Visual Studio Build Tools.
    goto :failed
)

:: Accept both the current MSVC component and versioned MSVC components.
set "vs_path="
for /f "usebackq tokens=*" %%i in (`"!vswhere!" -latest -products * -requires Microsoft.VisualStudio.Component.VC.*.x86.x64 -property installationPath`) do (
    set "vs_path=%%i"
)

if not defined vs_path (
    echo [ERROR] Visual Studio C++ build tools not found.
    goto :failed
)

:: Initialize MSVC Environment
set "vcvars=!vs_path!\VC\Auxiliary\Build\vcvars64.bat"
if not exist "!vcvars!" (
    echo [ERROR] vcvars64.bat not found at !vcvars!
    goto :failed
)

set "vc_config=!vs_path!\VC\Auxiliary\Build"
set "vc_root=!vs_path!\VC\Tools\MSVC"
set "vc_version="
set "best_major=-1"
set "best_minor=-1"
set "best_build=-1"

:: Prefer the global default, then platform defaults, then installed versions.
if exist "!vc_config!\Microsoft.VCToolsVersion.default.txt" (
    for /f "usebackq delims=" %%V in ("!vc_config!\Microsoft.VCToolsVersion.default.txt") do call :consider_version "%%V"
)
if not defined vc_version (
    for %%F in ("!vc_config!\Microsoft.VCToolsVersion.v*.default.txt") do (
        if exist "%%~fF" for /f "usebackq delims=" %%V in ("%%~fF") do call :consider_version "%%V"
    )
)
if not defined vc_version (
    for /d %%D in ("!vc_root!\*") do call :consider_version "%%~nxD"
)
if not defined vc_version (
    echo [ERROR] No usable MSVC toolset found.
    goto :failed
)

echo [INFO] Initializing MSVC !vc_version!...
call "!vcvars!" -vcvars_ver=!vc_version!
if errorlevel 1 goto :failed

:: Configure the selected build template.
for %%I in ("!CD!") do set "repo_name=%%~nxI"
set "build_dir=..\build-!repo_name!-!profile!"
echo [INFO] Configuring !profile! in !build_dir!...

if /i "!profile!"=="rtx50" (
    cmake --fresh -B "!build_dir!" -G Ninja ^
        -DCMAKE_BUILD_TYPE=Release ^
        -DGGML_CUDA=ON ^
        -DCMAKE_CUDA_ARCHITECTURES="120a-real;120-virtual"
) else if /i "!profile!"=="cuda" (
    cmake --fresh -B "!build_dir!" -G Ninja ^
        -DCMAKE_BUILD_TYPE=Release ^
        -DGGML_CUDA=ON
) else (
    cmake --fresh -B "!build_dir!" -G Ninja ^
        -DCMAKE_BUILD_TYPE=Release ^
        -DGGML_VULKAN=ON
)
if errorlevel 1 (
    echo [ERROR] CMake configuration failed.
    goto :failed
)

echo [INFO] Building !profile! with -j !jobs!...
cmake --build "!build_dir!" --target crispasr-cli crispasr-lib -j !jobs!
if errorlevel 1 (
    echo [ERROR] Build failed.
    goto :failed
)

echo [SUCCESS] Build complete: !build_dir!
exit /b 0

:bad_jobs
echo [ERROR] Invalid -j value: "!jobs!". Expected a positive integer.
call :usage
goto :failed

:bad_args
echo [ERROR] Invalid arguments.
call :usage
goto :failed

:help
call :usage
exit /b 0

:usage
echo Usage: %~nx0 [rtx50^|cuda^|vulkan] [-j N] ["CrispASR directory"]
echo Default: rtx50, -j 8, CrispASR next to this script
exit /b 0

:consider_version
:: Only consider installed x64 toolsets; compare version components numerically.
if not exist "!vc_root!\%~1\bin\HostX64\x64\cl.exe" exit /b 0
for /f "tokens=1-3 delims=." %%a in ("%~1") do (
    if not "%~1"=="%%a.%%b.%%c" exit /b 0
    for /f "delims=0123456789" %%n in ("%%a%%b%%c") do exit /b 0
    if %%a LSS !best_major! exit /b 0
    if %%a EQU !best_major! if %%b LSS !best_minor! exit /b 0
    if %%a EQU !best_major! if %%b EQU !best_minor! if %%c LEQ !best_build! exit /b 0
    set "vc_version=%~1"
    set "best_major=%%a"
    set "best_minor=%%b"
    set "best_build=%%c"
)
exit /b 0

:failed
echo(
pause
goto :failed