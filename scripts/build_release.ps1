# Build in an existing compatible virtual environment when available. Use a
# temporary environment only when a global interpreter is selected. No settings,
# downloaded engines, virtual environments or models go into the output.
[CmdletBinding()]
param(
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]*$')][string]$Version,
    [ValidateSet("3.11", "3.12", "3.13", "3.14")][string]$PythonVersion,
    [string]$PythonExe,
    [switch]$RebuildUI
)

$ErrorActionPreference = "Stop"
if ($env:OS -ne "Windows_NT") { throw "Run this builder on Windows x64." }
$ProjectDir = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot "common.ps1")

function Get-BuildPython {
    param([string]$Directory)
    # Use the selected interpreter directly, even if its path contains Unicode.
    $Probe = @"
import json, sys, sysconfig
version = '%d.%d' % sys.version_info[:2]
supported = version in ('3.11', '3.12', '3.13', '3.14')
matches = not '$PythonVersion' or version == '$PythonVersion'
x64 = sysconfig.get_platform() == 'win-amd64' and sys.implementation.name == 'cpython'
if not (x64 and supported and matches):
    sys.exit(1)
print(json.dumps({"executable": sys.executable, "venv": sys.prefix != sys.base_prefix}))
"@
    if ($PythonExe) {
        $Candidates = @(@{Exe=$PythonExe; Flags=@()})
    } else {
        $Candidates = @()
        # Prefer the activated venv, then the project's own .venv.
        if ($env:VIRTUAL_ENV) {
            $ActivePython = Join-Path $env:VIRTUAL_ENV "Scripts\python.exe"
            if (Test-Path -LiteralPath $ActivePython -PathType Leaf) {
                $Candidates += @{Exe=$ActivePython; Flags=@()}
            }
        }
        $LocalPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"
        if (Test-Path -LiteralPath $LocalPython -PathType Leaf) {
            $Candidates += @{Exe=$LocalPython; Flags=@()}
        }
        if (Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue) {
            $Versions = if ($PythonVersion) { @($PythonVersion) } else { @("3.14","3.13","3.12","3.11") }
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
        try {
            $ProbeResult = & $Executable @Flags -I -c $Probe 2>$null
            if ($LASTEXITCODE -ne 0) { continue }
            $Info = $ProbeResult | ConvertFrom-Json -ErrorAction Stop
            if (-not $Info.executable) { continue }
        } catch { continue }

        $SelectedPython = [string]$Info.executable
        if ($Info.venv) {
            Write-Host "[BUILD] Reusing virtual environment: $SelectedPython"
            return $SelectedPython
        }

        Write-Host "[BUILD] Creating isolated environment with $SelectedPython"
        & $SelectedPython -I -m venv $Directory | Out-Host
        if ($LASTEXITCODE -ne 0) { throw "Could not create build environment." }
        return (Join-Path $Directory "Scripts\python.exe")
    }
    throw "No matching x64 CPython 3.11-3.14 found. Install Python 3.14 x64 or pass -PythonExe with the full path to python.exe."
}

$Output = Join-Path $ProjectDir "release"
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
    foreach ($File in @("tools\livetranslate-ui.exe", "tools\WebView2Loader.dll", "tools\THIRD-PARTY-NOTICES.txt")) {
        if (-not (Test-Path -LiteralPath $File -PathType Leaf)) { throw "Missing desktop file: $File" }
    }
    Enable-SystemProxy
    [void][System.IO.Directory]::CreateDirectory($Work)
    $Python = Get-BuildPython -Directory $Venv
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
    [System.IO.Directory]::Move($Stage, $Destination)
    Write-Host "[OK] $(Join-Path $Destination 'LiveTranslate.exe')" -ForegroundColor Green
} finally {
    Pop-Location
    if (Test-Path -LiteralPath $Work) {
        Remove-Item -LiteralPath $Work -Recurse -Force -ErrorAction SilentlyContinue
    }
}
