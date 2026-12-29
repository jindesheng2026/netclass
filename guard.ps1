# guard.ps1 - single silent keeper: site on 8000 + cloudflare tunnel
# Launched directly by scheduled task JinNetClass-Guard (hidden window). No 'exit' at top level.

$ErrorActionPreference = 'SilentlyContinue'
$Root   = 'E:\jin\netclass'
$Py     = 'C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe'
$Cf     = Join-Path $Root 'tools\cloudflared.exe'
$CfLog  = Join-Path $Root 'data\_cf.log'
$UrlOut = Join-Path $Root 'data\_tunnel_url.txt'
$RunLog = Join-Path $Root 'data\_autostart.log'

function Log($m) {
    Add-Content -LiteralPath $RunLog -Value ('[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m) -Encoding UTF8
}
Set-Content -LiteralPath (Join-Path $Root 'data\_guard_beat.txt') -Value (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') -Encoding UTF8
function PortUp {
    [bool](Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)
}
function TunnelUrl {
    if (-not (Test-Path -LiteralPath $CfLog)) { return $null }
    $m = Select-String -LiteralPath $CfLog -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -AllMatches
    if (-not $m) { return $null }
    return ($m | Select-Object -Last 1).Matches[0].Value
}

# ---- 1. site ----
if (-not (PortUp)) {
    if ((Test-Path -LiteralPath $Py) -and (Test-Path -LiteralPath (Join-Path $Root 'app.py'))) {
        # per-day server log files; keep 30 days
        $day    = Get-Date -Format 'yyyyMMdd'
        $outLog = Join-Path $Root ('data\_srv_out_' + $day + '.log')
        $errLog = Join-Path $Root ('data\_srv_err_' + $day + '.log')
        Get-ChildItem -LiteralPath (Join-Path $Root 'data') -Filter '_srv_*.log' -File -ErrorAction SilentlyContinue |
            Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-30) } |
            Remove-Item -Force -ErrorAction SilentlyContinue
        Start-Process -FilePath $Py -ArgumentList 'app.py' -WorkingDirectory $Root -WindowStyle Hidden `
            -RedirectStandardOutput $outLog `
            -RedirectStandardError  $errLog
        for ($i = 0; $i -lt 20; $i++) {
            Start-Sleep -Milliseconds 700
            if (PortUp) { Log 'site started'; break }
        }
    } else { Log 'python or app.py missing' }
}

# ---- 2. tunnel ----
$CfConf  = Join-Path $env:USERPROFILE '.cloudflared\config.yml'
$CfToken = Join-Path $Root 'data\tunnel_token.txt'
$Fixed   = 'https://aijinlaoshi.com'

$tok = ''
if (Test-Path -LiteralPath $CfToken) { $tok = ((Get-Content -LiteralPath $CfToken -Raw) -replace '\s','') }

if (-not (Test-Path -LiteralPath $Cf)) { Log 'cloudflared.exe missing' }
elseif ($tok.Length -gt 40) {
    # token-managed tunnel -> fixed domain aijinlaoshi.com
    $alive = $false
    if (Get-Process cloudflared -ErrorAction SilentlyContinue) {
        for ($i = 0; $i -lt 2; $i++) {
            try {
                $r = Invoke-WebRequest ($Fixed + '/redeem') -UseBasicParsing -TimeoutSec 12
                if ($r.StatusCode -eq 200) { $alive = $true; break }
            } catch { }
            Start-Sleep -Milliseconds 900
        }
    }
    if (-not $alive) {
        Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force
        Start-Sleep -Seconds 2
        $env:TUNNEL_TRANSPORT_PROTOCOL = 'quic'
        Start-Process -FilePath $Cf -ArgumentList 'tunnel','run','--token',$tok -WindowStyle Hidden -RedirectStandardError $CfLog
        Log 'token tunnel (re)started'
    }
    Set-Content -LiteralPath $UrlOut -Value $Fixed -Encoding UTF8
}
elseif (Test-Path -LiteralPath $CfConf) {
    # named tunnel: fixed domain, no trycloudflare URL to scrape
    if (-not (Get-Process cloudflared -ErrorAction SilentlyContinue)) {
        Start-Process -FilePath $Cf -ArgumentList 'tunnel','--config',$CfConf,'run','netclass' -WindowStyle Hidden -RedirectStandardError $CfLog
        Log 'named tunnel started'
    }
}
else {
    $url = TunnelUrl
    $ok = $false
    if ((Get-Process cloudflared -ErrorAction SilentlyContinue) -and $url) {
        try {
            $r = Invoke-WebRequest ($url + '/login') -UseBasicParsing -TimeoutSec 12
            $ok = ($r.StatusCode -eq 200)
        } catch { $ok = $false }
    }
    if ($ok) {
        Set-Content -LiteralPath $UrlOut -Value $url -Encoding UTF8
    } else {
        Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force
        Start-Sleep -Seconds 2
        Start-Process -FilePath $Cf -ArgumentList 'tunnel','--url','http://127.0.0.1:8000','--no-autoupdate','--logfile',$CfLog,'--loglevel','info' -WindowStyle Hidden
        for ($i = 0; $i -lt 14; $i++) {
            Start-Sleep -Seconds 3
            $url = TunnelUrl
            if ($url) {
                try {
                    $r = Invoke-WebRequest ($url + '/login') -UseBasicParsing -TimeoutSec 12
                    if ($r.StatusCode -eq 200) {
                        Set-Content -LiteralPath $UrlOut -Value $url -Encoding UTF8
                        Log ('tunnel up ' + $url)
                        break
                    }
                } catch { }
            }
        }
    }
}

# ---- 3. system resource monitor (sys_monitor.py) ----
$MonScript = Join-Path $Root 'tools\sys_monitor.py'
$MonOut    = Join-Path $Root 'data\monitor_console.log'
$MonErr    = Join-Path $Root 'data\monitor_err.log'
$monAlive = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -match 'sys_monitor' }
if (-not $monAlive) {
    if ((Test-Path -LiteralPath $Py) -and (Test-Path -LiteralPath $MonScript)) {
        Start-Process -FilePath $Py -ArgumentList "`"$MonScript`"" -WorkingDirectory $Root -WindowStyle Hidden `
            -RedirectStandardOutput $MonOut -RedirectStandardError $MonErr
        Log 'sys_monitor started'
    }
}
