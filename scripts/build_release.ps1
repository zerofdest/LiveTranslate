# LiveTranslate - Portable release builder
# Produces a self-contained zip that runs without a system Python install.
# First launch uses bundled uv to fetch the selected Python and CrispASR client dependencies.

param(
    [string]$Version = "",
    [ValidateSet("3.11", "3.12", "3.13", "3.14")][string]$PythonVersion = "3.12"
)

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

function Write-Step { param($msg) Write-Host "`n[BUILD] $msg" -ForegroundColor Cyan }
function Write-Ok   { param($msg) Write-Host "  OK: $msg" -ForegroundColor Green }

$UvUrl  = "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip"
$OutDir = Join-Path $ProjectDir "release"
$Stage  = Join-Path $OutDir "LiveTranslate"

$Sha   = (& git rev-parse --short HEAD).Trim()
$Stamp = Get-Date -Format "yyyyMMdd"
$Tag   = if ($Version) { $Version } else { "$Stamp-$Sha" }
$ZipPath = Join-Path $OutDir "LiveTranslate-portable-$Tag.zip"

# Export only the tracked application source, documentation and setup files.
# Do not include user-owned root files, model weights or generated state.
$SourcePaths = @("livetranslate", "scripts", "docs", "LICENSE",
                  "README.md", "README.ja.md", "README.zh.md", "README.zh_hant.md",
                  "requirements.txt", "pyproject.toml")
$DropList = @("scripts\install.ps1", "scripts\build_release.ps1", "scripts\test_audio.py")

# ── 1. Clean staging ──
Write-Step "Preparing staging directory..."
if (Test-Path $OutDir) { Remove-Item -Recurse -Force $OutDir }
New-Item -ItemType Directory -Force -Path $Stage | Out-Null

# ── 2. Export tracked source via git archive ──
Write-Step "Exporting source (git archive HEAD)..."
$Tar = Join-Path $OutDir "src.tar"
& git archive --format=tar -o $Tar HEAD @SourcePaths
if ($LASTEXITCODE -ne 0) { throw "git archive failed" }
& tar -x -f $Tar -C $Stage
if ($LASTEXITCODE -ne 0) { throw "tar extraction failed" }
Remove-Item $Tar
foreach ($d in $DropList) {
    $p = Join-Path $Stage $d
    if (Test-Path $p) { Remove-Item -Recurse -Force $p }
}
Write-Ok "Source exported"

# ── 3. Download and bundle uv ──
Write-Step "Downloading uv..."
$UvZip = Join-Path $OutDir "uv.zip"
Invoke-WebRequest -Uri $UvUrl -OutFile $UvZip
$ToolsDir = Join-Path $Stage "tools"
New-Item -ItemType Directory -Force -Path $ToolsDir | Out-Null
Expand-Archive -Path $UvZip -DestinationPath $ToolsDir -Force
Remove-Item $UvZip
$UvExe = Join-Path $ToolsDir "uv.exe"
if (-not (Test-Path $UvExe)) { throw "uv.exe not found after extract" }
Write-Ok ("Bundled " + (& $UvExe --version))

# ── 4. Write portable launcher + bootstrap ──
Write-Step "Writing launcher..."
Copy-Item -LiteralPath (Join-Path $Stage "scripts\portable_start.bat") -Destination (Join-Path $Stage "start.bat") -Force
$Bootstrap = Get-Content -LiteralPath (Join-Path $Stage "scripts\bootstrap.ps1") -Raw
$Bootstrap = $Bootstrap.Replace("__PYTHON_VERSION__", $PythonVersion)
Set-Content -Path (Join-Path $Stage "scripts\bootstrap.ps1") -Value $Bootstrap -Encoding ASCII
Remove-Item -LiteralPath (Join-Path $Stage "scripts\portable_start.bat")
Write-Ok "Launcher written"

# ── 5. Zip ──
Write-Step "Creating archive..."
Compress-Archive -Path $Stage -DestinationPath $ZipPath -Force
$sizeMb = [math]::Round((Get-Item $ZipPath).Length / 1MB, 1)
Write-Ok "Created $ZipPath ($sizeMb MB)"
Write-Host "`nDone. Distribute: $ZipPath" -ForegroundColor Green
