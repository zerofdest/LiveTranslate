@echo off
setlocal enabledelayedexpansion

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

:: Check executable locations.
echo(
echo ===== Executable locations =====
set "check_failed=0"
for %%T in (cl link dumpbin nvcc cmake ninja) do (
    echo(
    echo [%%T]
    where.exe %%T
    if errorlevel 1 (
        echo [ERROR] %%T not found in PATH.
        set "check_failed=1"
    )
)

:: Check CUDA 13 runtime DLLs in PATH (excluding the current directory).
echo(
echo ===== CUDA runtime DLLs =====
for %%D in (cudart64_13.dll cublas64_13.dll cublasLt64_13.dll) do (
    echo(
    echo [%%D]
    where.exe $PATH:%%D
    if errorlevel 1 (
        echo [ERROR] %%D not found in PATH.
        set "check_failed=1"
    )
)

:: Check versions without compiling anything.
echo(
echo ===== Tool versions =====
echo(
echo [cl /Bv]
where.exe /q cl
if not errorlevel 1 cl /Bv
:: cl /Bv may report D8003 because no source file was supplied.

for %%T in (nvcc cmake ninja) do (
    echo(
    echo [%%T --version]
    where.exe /q %%T
    if not errorlevel 1 (
        %%T --version
        if errorlevel 1 set "check_failed=1"
    )
)

:: Show the active environment.
echo(
echo ===== Environment variables =====
for %%V in (VCToolsVersion VCToolsInstallDir WindowsSDKVersion WindowsSdkDir CUDA_PATH) do (
    if defined %%V (
        echo %%V=!%%V!
    ) else (
        echo %%V=[NOT SET]
        set "check_failed=1"
    )
)

echo(
if "!check_failed!"=="0" (
    echo [SUCCESS] Environment check completed.
    exit /b 0
)
echo [WARNING] Environment check completed with missing tools, DLLs, variables or version errors.
goto :failed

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