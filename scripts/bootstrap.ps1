$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Uv = Join-Path $Root "tools\uv.exe"
$Ready = Join-Path $Root ".venv\.livetranslate-ready"
$env:UV_LINK_MODE = "copy"

Write-Host "  Installation mode: CrispASR (client dependencies only)"

# Keep every download inside the app folder instead of the system drive:
# managed Python would default to %APPDATA%\uv, the wheel cache to
# %LOCALAPPDATA%\uv, and temp files to %TEMP% on C:.
$env:UV_PYTHON_INSTALL_DIR = Join-Path $Root "tools\python"
$env:UV_CACHE_DIR = Join-Path $Root ".uv-cache"
$env:TMP = Join-Path $Root ".tmp"
$env:TEMP = $env:TMP
New-Item -ItemType Directory -Force -Path $env:TMP | Out-Null

# A failed setup must never leave the environment looking complete.
Remove-Item -LiteralPath $Ready -Force -ErrorAction SilentlyContinue

. (Join-Path $PSScriptRoot "common.ps1")

Enable-SystemProxy

$PythonVersion = "__PYTHON_VERSION__"
if ($PythonVersion -eq ("__" + "PYTHON_VERSION__")) { $PythonVersion = "3.12" }
Write-Host "Creating virtual environment with Python $PythonVersion..." -ForegroundColor Cyan
& $Uv venv --python $PythonVersion --managed-python --allow-existing --seed .venv
if ($LASTEXITCODE -ne 0) { Write-Host "Failed to create venv" -ForegroundColor Red; exit 1 }
$Py = ".venv\Scripts\python.exe"

Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor Cyan
& $Uv pip install --python $Py -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "Dependency install failed" -ForegroundColor Red; exit 1 }

& $Uv pip check --python $Py
if ($LASTEXITCODE -ne 0) { Write-Host "Installed dependencies are inconsistent" -ForegroundColor Red; exit 1 }

Set-Content -LiteralPath $Ready -Value "crispasr" -Encoding ascii

# The wheel cache and temp files are only needed during setup; drop them so
# the app folder does not keep a second copy of every downloaded wheel.
Remove-Item -Recurse -Force $env:UV_CACHE_DIR, $env:TMP -ErrorAction SilentlyContinue

Write-Host "Setup complete." -ForegroundColor Green
