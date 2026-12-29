# ensure_tunnel.ps1 - keep a Cloudflare quick tunnel to the school site alive
# Prints/stores the current public URL in data\_tunnel_url.txt

$ErrorActionPreference = 'SilentlyContinue'
$Root = 'E:\jin\netclass'
$Cf   = Join-Path $Root 'tools\cloudflared.exe'
$Log  = Join-Path $Root 'data\_cf.log'
$Out  = Join-Path $Root 'data\_tunnel_url.txt'
$EnvLog = Join-Path $Root 'data\_autostart.log'

function Write-Log($msg) {
    Add-Content -LiteralPath $EnvLog -Value ('[{0}] tunnel: {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg) -Encoding UTF8
}

function Get-TunnelUrl {
    if (-not (Test-Path -LiteralPath $Log)) { return $null }
    $m = Select-String -LiteralPath $Log -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -AllMatches
    if (-not $m) { return $null }
    return ($m | Select-Object -Last 1).Matches[0].Value
}

function Test-Public($u) {
    if (-not $u) { return $false }
    try {
        $r = Invoke-WebRequest ($u + '/login') -UseBasicParsing -TimeoutSec 15
        return ($r.StatusCode -eq 200)
    } catch { return $false }
}

if (-not (Test-Path -LiteralPath $Cf)) { Write-Log 'cloudflared.exe missing'; exit 1 }

$url = Get-TunnelUrl
if ((Get-Process cloudflared -ErrorAction SilentlyContinue) -and (Test-Public $url)) {
    Set-Content -LiteralPath $Out -Value $url -Encoding UTF8
    Write-Host $url
    exit 0
}

Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2
Start-Process -FilePath $Cf -ArgumentList 'tunnel','--url','http://127.0.0.1:8000','--no-autoupdate','--logfile',$Log,'--loglevel','info' -WindowStyle Hidden

for ($i = 0; $i -lt 12; $i++) {
    Start-Sleep -Seconds 3
    $url = Get-TunnelUrl
    if ($url -and (Test-Public $url)) {
        Set-Content -LiteralPath $Out -Value $url -Encoding UTF8
        Write-Log ('up ' + $url)
        Write-Host $url
        exit 0
    }
}

Write-Log 'FAILED to establish tunnel (see data\_cf.log)'
exit 2
