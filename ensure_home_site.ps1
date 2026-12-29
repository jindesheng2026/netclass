# ensure_home_site.ps1 - 保证「深圳各小区最低单价房源」静态站点在 8021 上监听
# 站点根目录：E:\jin\netclass\home   （同时通过网校 Flask 的 /static/fang/ 对外）
# 可重复执行：端口已在监听就直接退出。

$ErrorActionPreference = 'SilentlyContinue'
$Root = 'E:\jin\netclass'
$Py   = 'C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe'
$Port = 8021
$Log  = Join-Path $Root 'data\_home_autostart.log'

function Write-Log($msg) {
    Add-Content -LiteralPath $Log -Value ('[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg) -Encoding UTF8
}

if (-not (Test-Path -LiteralPath $Py)) { Write-Log "python not found"; exit 1 }
if (-not (Test-Path -LiteralPath (Join-Path $Root 'tools\home_site_server.py'))) { Write-Log 'home_site_server.py missing'; exit 1 }
if (-not (Test-Path -LiteralPath (Join-Path $Root 'home\index.html'))) { Write-Log 'home\index.html missing'; exit 1 }

if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { exit 0 }

Start-Process -FilePath $Py -ArgumentList 'tools\home_site_server.py', '8021' -WorkingDirectory $Root -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $Root 'data\_home_out.log') `
    -RedirectStandardError  (Join-Path $Root 'data\_home_err.log')

for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 500
    if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
        Write-Log 'started, port 8021 listening'
        Write-Host ('http://192.168.3.12:{0}/' -f $Port)
        exit 0
    }
}
Write-Log 'FAILED to start on 8021'
exit 2