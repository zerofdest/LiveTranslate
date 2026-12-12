# LiveTranslate - One-click installer
# Usage: Double-click install.bat (or run: powershell -ExecutionPolicy Bypass -File install.ps1)

param(
    [ValidateSet("normal", "crispasr")][string]$Mode,
    [switch]$NoPause
)

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectDir
$ReadyMarker = Join-Path $ProjectDir ".venv\.livetranslate-ready"

function Write-Step { param($msg) Write-Host "`n[$((Get-Date).ToString('HH:mm:ss'))] $msg" -ForegroundColor Cyan }
function Write-Ok   { param($msg) Write-Host "  OK: $msg" -ForegroundColor Green }
function Write-Warn { param($msg) Write-Host "  WARN: $msg" -ForegroundColor Yellow }
function Write-Err  { param($msg) Write-Host "  ERROR: $msg" -ForegroundColor Red }

function Enable-SystemProxy {
    # uv (Python download) and pip honor *_PROXY env vars but not the Windows
    # registry system proxy; bridge it here. An already-set env proxy wins.
    if ($env:HTTPS_PROXY -or $env:HTTP_PROXY) {
        Write-Host "  Using proxy from environment" -ForegroundColor Gray
        return
    }
    try {
        $reg = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings"
        $s = Get-ItemProperty -Path $reg -ErrorAction Stop
        if ($s.ProxyEnable -ne 1 -or -not $s.ProxyServer) { return }
        $server = [string]$s.ProxyServer
        $http = $null; $https = $null
        if ($server -like "*=*") {
            foreach ($part in ($server -split ';')) {
                $kv = $part -split '=', 2
                if ($kv.Count -eq 2 -and $kv[0] -eq 'http')  { $http  = $kv[1] }
                if ($kv.Count -eq 2 -and $kv[0] -eq 'https') { $https = $kv[1] }
            }
        } else {
            $http = $server; $https = $server
        }
        if (-not $http)  { $http  = $https }
        if (-not $https) { $https = $http }
        if (-not $http) { return }
        if ($http  -notmatch '^\w+://') { $http  = "http://$http" }
        if ($https -notmatch '^\w+://') { $https = "http://$https" }
        $env:HTTP_PROXY  = $http
        $env:HTTPS_PROXY = $https
        $env:ALL_PROXY   = $https
        Write-Host "  Detected Windows system proxy: $https (applied to uv/pip)" -ForegroundColor Green
    } catch {}
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Magenta
Write-Host "   LiveTranslate Installer" -ForegroundColor Magenta
Write-Host "========================================" -ForegroundColor Magenta

if (-not $Mode) {
    Write-Host "  [1] Normal (all ASR engines)" -ForegroundColor White
    Write-Host "  [2] CrispASR (client dependencies only)" -ForegroundColor White
    do {
        $choice = Read-Host "  Select installation mode [1]"
    } while ($choice -notin @("", "1", "2"))
    $Mode = if ($choice -eq "2") { "crispasr" } else { "normal" }
}
Write-Host "  Installation mode: $Mode"

Enable-SystemProxy

# Keep pip's download cache (several GB with CUDA torch) and temp files in
# the project folder instead of the system drive; both are removed once the
# install finishes.
$env:PIP_CACHE_DIR = Join-Path $ProjectDir ".pip-cache"
$env:TMP = Join-Path $ProjectDir ".tmp"
$env:TEMP = $env:TMP
New-Item -ItemType Directory -Force -Path $env:TMP | Out-Null

# ── Step 1: Find Python ──
Write-Step "Detecting Python..."

$SupportedPythonVersions = @("3.14", "3.13", "3.12", "3.11")
$SupportedPythonRange = "$($SupportedPythonVersions[-1])-$($SupportedPythonVersions[0])"

function Test-SupportedPythonVersion {
    param([string]$Version)
    return $Version -match '^Python (\d+\.\d+)\.' -and $Matches[1] -in $SupportedPythonVersions
}

function Find-Python {
    foreach ($v in $SupportedPythonVersions) {
        try {
            $exe = & py "-$v" -c "import sys; print(sys.executable)" 2>&1
            if ($LASTEXITCODE -eq 0 -and $exe -and (Test-Path $exe.Trim())) {
                $exe = $exe.Trim()
                $ver = & $exe --version 2>&1
                if ($LASTEXITCODE -eq 0 -and (Test-SupportedPythonVersion $ver)) {
                    Write-Ok "Found $ver ($exe)"
                    return $exe
                }
            }
        } catch {}
    }
    # Fall back to plain commands, rejecting unsupported versions.
    foreach ($cmd in @("python", "python3", "py")) {
        try {
            $ver = & $cmd --version 2>&1
            if ($LASTEXITCODE -eq 0 -and (Test-SupportedPythonVersion $ver)) {
                Write-Ok "Found $ver ($cmd)"
                return $cmd
            }
            if ($ver -match '^Python \d+\.\d+\.') {
                Write-Warn "$ver is outside the supported range ($SupportedPythonRange)"
            }
        } catch {}
    }
    return $null
}

$ExistingPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"
$PythonCmd = $null
if (Test-Path $ExistingPython) {
    try {
        $ver = & $ExistingPython --version 2>&1
        if ($LASTEXITCODE -eq 0 -and (Test-SupportedPythonVersion $ver)) {
            $PythonCmd = $ExistingPython
        }
    } catch {}
}
if (-not $PythonCmd) { $PythonCmd = Find-Python }

if (-not $PythonCmd) {
    Write-Warn "No supported Python ($SupportedPythonRange) found"

    # Try to install via winget
    $hasWinget = $false
    try {
        $null = & winget --version 2>&1
        if ($LASTEXITCODE -eq 0) { $hasWinget = $true }
    } catch {}

    if ($hasWinget) {
        Write-Host ""
        Write-Host "  Python can be installed automatically via winget." -ForegroundColor White
        $answer = Read-Host "  Install Python 3.12 now? [Y/n]"
        if ($answer -eq "" -or $answer -match "^[Yy]") {
            Write-Step "Installing Python 3.12 via winget..."
            & winget install Python.Python.3.12 --accept-package-agreements --accept-source-agreements
            if ($LASTEXITCODE -ne 0) {
                Write-Err "winget install failed"
                if (-not $NoPause) { Read-Host "Press Enter to exit" }
                exit 1
            }

            # Refresh PATH to pick up newly installed Python
            $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")

            $PythonCmd = Find-Python
            if (-not $PythonCmd) {
                Write-Err "Python installed but not found in PATH. Please close this window, reopen, and run install.bat again."
                if (-not $NoPause) { Read-Host "Press Enter to exit" }
                exit 1
            }
        } else {
            Write-Err "Python $SupportedPythonRange is required. Please install from https://www.python.org/downloads/"
            if (-not $NoPause) { Read-Host "Press Enter to exit" }
            exit 1
        }
    } else {
        Write-Err "Python $SupportedPythonRange not found and winget is not available."
        Write-Host "  Please install Python from https://www.python.org/downloads/" -ForegroundColor Yellow
        Write-Host "  Make sure to check 'Add Python to PATH' during installation." -ForegroundColor Yellow
        if (-not $NoPause) { Read-Host "Press Enter to exit" }
        exit 1
    }
}

# ── Step 2: Create venv ──
Write-Step "Creating virtual environment..."

# Reuse an existing venv only when it runs a supported Python version.
function Test-VenvHealthy {
    param([string]$VenvPythonExe)
    if (-not (Test-Path $VenvPythonExe)) { return $false }
    try {
        $ver = & $VenvPythonExe --version 2>&1
        if ($LASTEXITCODE -ne 0) { return $false }
        return (Test-SupportedPythonVersion $ver)
    } catch {
        return $false
    }
}

$VenvPython = ".venv\Scripts\python.exe"
if (Test-Path ".venv") {
    if (Test-VenvHealthy $VenvPython) {
        Write-Ok "Existing venv is healthy, reusing"
    } else {
        Write-Warn "Existing venv is broken, incomplete, or uses an unsupported Python. Recreating..."
        Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue
        & $PythonCmd -m venv .venv
        if ($LASTEXITCODE -ne 0) {
            Write-Err "Failed to create venv"
            if (-not $NoPause) { Read-Host "Press Enter to exit" }
            exit 1
        }
        Write-Ok "Created .venv"
    }
} else {
    & $PythonCmd -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Err "Failed to create venv"
        if (-not $NoPause) { Read-Host "Press Enter to exit" }
        exit 1
    }
    Write-Ok "Created .venv"
}

$Pip = ".venv\Scripts\pip.exe"
$Python = ".venv\Scripts\python.exe"

# Do not mark an incomplete install as ready.
Remove-Item -LiteralPath $ReadyMarker -Force -ErrorAction SilentlyContinue

# Older portable environments created by uv may not contain pip.
if (-not (Test-Path $Pip)) {
    $BundledUv = Join-Path $ProjectDir "tools\uv.exe"
    if (Test-Path $BundledUv) {
        & $BundledUv pip install --python $Python pip
    } else {
        & $Python -m ensurepip --upgrade
    }
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Pip)) {
        Write-Err "Failed to install pip"
        if (-not $NoPause) { Read-Host "Press Enter to exit" }
        exit 1
    }
}

# Upgrade pip first
Write-Step "Upgrading pip..."
& $Python -m pip install --upgrade pip --quiet
if ($LASTEXITCODE -ne 0) {
    Write-Warn "pip upgrade failed (non-critical, continuing with current pip)"
} else {
    Write-Ok "pip upgraded"
}

if ($Mode -eq "normal") {
# ── Step 3: Detect GPU ──
Write-Step "Detecting GPU..."

$HasNvidia = $false
$CudaVer = "cu126"
try {
    $gpu = & nvidia-smi --query-gpu=name,driver_version --format=csv,noheader 2>$null
    if ($LASTEXITCODE -eq 0 -and $gpu) {
        $HasNvidia = $true
        Write-Ok "NVIDIA GPU detected: $($gpu.Trim())"

        # Detect compute capability to choose CUDA version
        # Blackwell (sm_120, compute_cap >= 12.0) requires cu128
        $cc = & nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>$null
        if ($LASTEXITCODE -eq 0 -and $cc) {
            $ccVal = [double]($cc.Trim())
            if ($ccVal -ge 12.0) {
                $CudaVer = "cu128"
                Write-Ok "Blackwell+ architecture (sm_$($cc.Trim() -replace '\.','')) detected, using CUDA 12.8"
            } else {
                Write-Ok "Compute capability $($cc.Trim()), using CUDA 12.6"
            }
        }
    }
} catch {}

if (-not $HasNvidia) {
    Write-Warn "No NVIDIA GPU detected, will install CPU-only PyTorch"
}

# Let user choose
Write-Host ""
if ($HasNvidia) {
    $cudaLabel = if ($CudaVer -eq "cu128") { "CUDA 12.8" } else { "CUDA 12.6" }
    Write-Host "  [1] $cudaLabel (recommended for your NVIDIA GPU)" -ForegroundColor White
    Write-Host "  [2] CPU only" -ForegroundColor White
    $choice = Read-Host "  Select PyTorch version [1]"
    if ($choice -eq "2") { $HasNvidia = $false }
} else {
    Write-Host "  [1] CPU only" -ForegroundColor White
    Write-Host "  [2] CUDA (if you have NVIDIA GPU)" -ForegroundColor White
    $choice = Read-Host "  Select PyTorch version [1]"
    if ($choice -eq "2") { $HasNvidia = $true }
}

# ── Step 4: Install PyTorch ──
Write-Step "Installing PyTorch (this may take a few minutes)..."

if ($HasNvidia) {
    Write-Host "  Using index: $CudaVer" -ForegroundColor Gray
    & $Pip install torch torchaudio --index-url https://download.pytorch.org/whl/$CudaVer
} else {
    & $Pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
}

if ($LASTEXITCODE -ne 0) {
    Write-Err "PyTorch installation failed"
    if (-not $NoPause) { Read-Host "Press Enter to exit" }
    exit 1
}
Write-Ok "PyTorch installed"
} else {
    Write-Step "Skipping GPU detection and PyTorch (CrispASR mode)"
}

# ── Step 5: Install mode-specific dependencies ──
if ($Mode -eq "crispasr") {
    Write-Step "Installing dependencies from requirements-crispasr.txt..."
    & $Pip install -r requirements-crispasr.txt
} else {
    Write-Step "Installing dependencies from requirements.txt..."
    & $Pip install -r requirements.txt
}
if ($LASTEXITCODE -ne 0) {
    Write-Err "Failed to install dependencies"
    if (-not $NoPause) { Read-Host "Press Enter to exit" }
    exit 1
}
Write-Ok "Dependencies installed"

Set-Content -LiteralPath $ReadyMarker -Value $Mode -Encoding ascii
Write-Ok "Environment is ready"

Remove-Item -Recurse -Force $env:PIP_CACHE_DIR, $env:TMP -ErrorAction SilentlyContinue

# ── Done ──
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "   Installation complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  To start LiveTranslate:" -ForegroundColor White
Write-Host "    Double-click start.bat" -ForegroundColor Yellow
Write-Host "    or run: .venv\Scripts\python.exe main.py" -ForegroundColor Yellow
Write-Host ""
if ($Mode -eq "normal") {
    Write-Host "  First launch may download ASR models (~1GB)." -ForegroundColor White
} else {
    Write-Host "  CrispASR uses an external ASR server; no local ASR models are downloaded." -ForegroundColor White
}
Write-Host ""
if (-not $NoPause) { Read-Host "Press Enter to exit" }
