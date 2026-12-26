# Build in an existing compatible virtual environment when available. Use a
# temporary environment only when a global interpreter is selected. No settings,
# downloaded engines, virtual environments or models go into the output.
[CmdletBinding()]
param(
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]*$')][string]$Version,
    [ValidateSet("3.11", "3.12", "3.13", "3.14")][string]$PythonVersion,
    [string]$PythonExe,
    [switch]$CheckPython,
    [switch]$RebuildUI
)

$ErrorActionPreference = "Stop"
if ($env:OS -ne "Windows_NT") { throw "Run this builder on Windows x64." }
$ProjectDir = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot "common.ps1")

function Get-BuildPython {
    # Send ASCII source via stdin. Windows PowerShell 5.1 can strip embedded
    # quotes from a python -c argument, including the keys in the JSON below.
    $Probe = @'
import json, sys, sysconfig
print(json.dumps({
    "executable": sys.executable,
    "venv": sys.prefix != sys.base_prefix,
    "version": "%d.%d" % sys.version_info[:2],
    "implementation": sys.implementation.name,
    "platform": sysconfig.get_platform(),
}, ensure_ascii=True))
'@
    $Versions = if ($PythonVersion) { @($PythonVersion) } else { @("3.14", "3.13", "3.12", "3.11") }
    $Wanted = if ($PythonVersion) { $PythonVersion } else { "3.11-3.14" }
    $Reasons = @()
    $Candidates = @()
    if ($PythonExe) {
        $Candidates += @{Exe=$PythonExe; Flags=@()}
    } else {
        $Roots = @()
        if ($env:VIRTUAL_ENV) { $Roots += $env:VIRTUAL_ENV }
        $Roots += Join-Path $ProjectDir ".venv"
        $Roots += Join-Path $ProjectDir "venv"
        foreach ($Root in ($Roots | Select-Object -Unique)) {
            $Path = Join-Path $Root "Scripts\python.exe"
            if (Test-Path -LiteralPath $Path -PathType Leaf) {
                $Candidates += @{Exe=$Path; Flags=@()}
            } else {
                $Reasons += "  $Path - not found"
            }
        }
        if (Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue) {
            foreach ($Number in $Versions) {
                $Candidates += @{Exe="py.exe"; Flags=@("-$Number")}
            }
        }
        if (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue) {
            $Candidates += @{Exe="python.exe"; Flags=@()}
        }
    }
    foreach ($Candidate in $Candidates) {
        $Executable = $Candidate.Exe
        $Flags = $Candidate.Flags
        $Label = (@($Executable) + $Flags) -join " "
        try {
            $Lines = @($Probe | & $Executable @Flags -I '-' 2>&1)
            if ($LASTEXITCODE -ne 0) {
                throw "exit $LASTEXITCODE - $($Lines -join ' ')"
            }
            if (-not $Lines.Count) { throw "no output from Python" }
            $Info = $Lines[-1] | ConvertFrom-Json -ErrorAction Stop
            if (-not $Info.executable) { throw "no interpreter path in probe output" }
            if ($Info.implementation -ne "cpython" -or $Info.platform -ne "win-amd64" -or
                $Info.version -notin $Versions) {
                throw "found $($Info.implementation) $($Info.version) ($($Info.platform))"
            }
            return $Info
        } catch {
            $Reasons += "  $Label - $($_.Exception.Message)"
        }
    }
    throw "No matching x64 CPython $Wanted found.`n$($Reasons -join [Environment]::NewLine)"
}

function Publish-Release {
    param(
        [string]$Python,
        [string]$Stage,
        [string]$Destination,
        [string]$Archive,
        [string]$Work
    )
    # Archive the clean, self-checked bundle before exposing it to the user.
    # The Python standard library preserves the LiveTranslate directory and
    # supports ZIP64. Stage the ZIP so a failed compression cannot destroy an
    # earlier release.
    $PendingArchive = Join-Path $Work "release.zip"
    Write-Host "[BUILD] Compressing $Archive"
    & $Python -I -m zipfile -c $PendingArchive $Stage
    if ($LASTEXITCODE -ne 0) { throw "Creating release ZIP failed." }

    [System.IO.Directory]::Move($Stage, $Destination)
    # Atomically replace the fixed-name ZIP only after a successful build.
    & $Python -I -c 'import os, sys; os.replace(sys.argv[1], sys.argv[2])' $PendingArchive $Archive
    if ($LASTEXITCODE -ne 0) { throw "Publishing release ZIP failed." }
    Write-Host "[OK] $(Join-Path $Destination 'LiveTranslate.exe')" -ForegroundColor Green
    Write-Host "[OK] $Archive" -ForegroundColor Green
}

$Selected = Get-BuildPython
$Python = [string]$Selected.executable
Write-Host "[BUILD] CPython $($Selected.version) ($($Selected.platform)), venv=$($Selected.venv): $Python"
if ($CheckPython) { return }

$Output = Join-Path $ProjectDir "release"
$Archive = Join-Path $ProjectDir "Livetranslate-Windows-x64.zip"
$Name = if ($Version) { "LiveTranslate-$Version" } else { "LiveTranslate" }
$Destination = Join-Path $Output $Name
if ((-not $Version) -and (Test-Path -LiteralPath $Destination)) {
    $Destination = Join-Path $Output ("LiveTranslate-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
}
if (Test-Path -LiteralPath $Destination) {
    throw "Output already exists. Choose a different -Version to preserve $Destination"
}

$Work = Join-Path $Output (".build-" + [guid]::NewGuid().ToString("N").Substring(0,12))
$Venv = Join-Path $Work "env"
$Dist = Join-Path $Work "dist"
$Stage = Join-Path $Dist "LiveTranslate"
Push-Location -LiteralPath $ProjectDir
try {
    if ($RebuildUI -or -not (Test-Path -LiteralPath "tools\livetranslate-ui.exe" -PathType Leaf)) {
        & (Join-Path $ProjectDir "build_ui.bat")
        if ($LASTEXITCODE -ne 0) { throw "Desktop build failed." }
    }
    foreach ($File in @("tools\livetranslate-ui.exe", "tools\WebView2Loader.dll", "THIRD-PARTY-NOTICES.txt")) {
        if (-not (Test-Path -LiteralPath $File -PathType Leaf)) { throw "Missing release file: $File" }
    }
    Enable-SystemProxy
    [void][System.IO.Directory]::CreateDirectory($Work)
    if ($Selected.venv) {
        Write-Host "[BUILD] Reusing virtual environment: $Python"
    } else {
        Write-Host "[BUILD] Creating isolated environment with $Python"
        & $Python -I -m venv $Venv
        if ($LASTEXITCODE -ne 0) { throw "Could not create build environment." }
        $Python = Join-Path $Venv "Scripts\python.exe"
    }
    & $Python -I -m pip install --disable-pip-version-check --only-binary=:all: -r requirements-build.txt
    if ($LASTEXITCODE -ne 0) { throw "Installing build dependencies failed." }
    & $Python -I -m pip check
    if ($LASTEXITCODE -ne 0) { throw "Inconsistent dependencies in build environment." }

    Write-Host "[BUILD] Freezing LiveTranslate (PyInstaller onedir)"
    & $Python -I -m PyInstaller --distpath $Dist --workpath (Join-Path $Work "work") LiveTranslate.spec
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }

    # Run from outside the stage with no application data, engines or models.
    & (Join-Path $Stage "LiveTranslate.exe") --check-bundle
    if ($LASTEXITCODE -ne 0) { throw "Frozen runtime check failed." }
    Publish-Release -Python $Python -Stage $Stage -Destination $Destination -Archive $Archive -Work $Work
} finally {
    Pop-Location
    if (Test-Path -LiteralPath $Work) {
        Remove-Item -LiteralPath $Work -Recurse -Force -ErrorAction SilentlyContinue
    }
}
