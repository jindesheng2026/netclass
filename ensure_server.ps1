# ensure_server.ps1 - keep the school site listening on port 8000
# Safe to run repeatedly: exits immediately if the port is already listening.
#
# Portability notes:
#   * Site root defaults to the folder containing this script (no hard-coded E:\jin\netclass).
#   * Python lookup order: NETCLASS_PYTHON env -> original default Python313 path
#     -> python on PATH -> interpreter reported by py -3 -> common install dirs.
#   * Optional env vars: NETCLASS_ROOT (site root), NETCLASS_PYTHON (full python.exe path).
#   * If Flask / python-docx are missing, logs the exact pip install command and exits 1.

$ErrorActionPreference = 'SilentlyContinue'

$ScriptDir = $PSScriptRoot
if (-not $ScriptDir) { $ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path }
$Root = if ($env:NETCLASS_ROOT) { $env:NETCLASS_ROOT } else { $ScriptDir }
$Port = 8000

if (-not (Test-Path -LiteralPath $Root)) {
    Write-Host "Site root not found: $Root"
    exit 1
}
$LogD = Join-Path $Root 'data'
if (-not (Test-Path -LiteralPath $LogD)) {
    New-Item -ItemType Directory -Path $LogD -Force | Out-Null
}
$LogF = Join-Path $LogD '_autostart.log'

function Write-Log($msg) {
    $line = '[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    Add-Content -LiteralPath $LogF -Value $line -Encoding UTF8
}

function Find-Python {
    $cands = New-Object System.Collections.Generic.List[string]
    if ($env:NETCLASS_PYTHON) {
        if (Test-Path -LiteralPath $env:NETCLASS_PYTHON) { return $env:NETCLASS_PYTHON }
        Write-Log "NETCLASS_PYTHON points to a missing file: $env:NETCLASS_PYTHON"
        return $null
    }
    # 1) keep original default path first
    $cands.Add('C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe')
    # 2) python on PATH
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source) { $cands.Add($cmd.Source) }
    # 3) interpreter resolved by py launcher
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py -and $py.Source) {
        $exe = & $py.Source -3 -c "import sys; print(sys.executable)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $exe) {
            $first = ($exe | Select-Object -First 1)
            if ($first) { $cands.Add(([string]$first).Trim()) }
        }
    }
    # 4) common install locations (newest first)
    $patterns = @()
    if ($env:LOCALAPPDATA) { $patterns += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python*\python.exe') }
    if ($env:ProgramFiles) { $patterns += (Join-Path $env:ProgramFiles 'Python*\python.exe') }
    $patterns += 'C:\Python*\python.exe'
    foreach ($pat in $patterns) {
        Get-ChildItem -Path $pat -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending |
            ForEach-Object { $cands.Add($_.FullName) }
    }
    foreach ($c in $cands) {
        if (-not $c) { continue }
        if (-not (Test-Path -LiteralPath $c)) { continue }
        & $c -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) { return $c }
    }
    return $null
}

$Py = Find-Python
if (-not $Py) {
    Write-Log "python not found (tried NETCLASS_PYTHON, Python313 default, PATH, py -3, common install dirs)"
    exit 1
}
if (-not (Test-Path -LiteralPath (Join-Path $Root 'app.py'))) {
    Write-Log "app.py missing in $Root"
    exit 1
}

$ver = (& $Py --version 2>&1 | Select-Object -First 1)
Write-Log "python: $Py ($ver)"

# app.py imports flask and export_doc(python-docx) at startup; fail with a clear hint
& $Py -c "import flask, docx" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Log "python dependencies missing (flask / python-docx). Run: `"$Py`" -m pip install -r requirements.txt"
    exit 1
}

$listening = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($listening) { exit 0 }

Start-Process -FilePath $Py -ArgumentList 'app.py' -WorkingDirectory $Root -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $LogD '_srv_out.log') `
    -RedirectStandardError  (Join-Path $LogD '_srv_err.log')

for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 700
    if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
        Write-Log "started, port $Port listening (python: $Py, root: $Root)"
        exit 0
    }
}

Write-Log "FAILED to bind port $Port - see data\_srv_err.log (python: $Py, root: $Root)"
exit 2
