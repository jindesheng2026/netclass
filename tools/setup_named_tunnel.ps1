# setup_named_tunnel.ps1
# 把临时 trycloudflare 地址换成固定域名（Cloudflare Named Tunnel）
#
# 前置（必须你本人做）：
#   1. 买好域名，并把 NS 指到 Cloudflare（在 CF 后台 Add a site 之后会给两条 NS）
#   2. 执行一次登录授权：
#        & "E:\jin\netclass\tools\cloudflared.exe" tunnel login
#      浏览器里选中你的域名 → Authorize
#
# 然后运行：
#   pwsh -File E:\jin\netclass\tools\setup_named_tunnel.ps1 -Domain jinlaoshiwang.com -Sub juan
#
# 结果：https://juan.jinlaoshiwang.com 永久指向本机 8000，证书自动续

param(
    [Parameter(Mandatory = $true)][string]$Domain,
    [string]$Sub = 'juan',
    [string]$TunnelName = 'netclass',
    [int]$Port = 8000
)

$ErrorActionPreference = 'Stop'
$Root   = 'E:\jin\netclass'
$Cf     = Join-Path $Root 'tools\cloudflared.exe'
$CfHome = Join-Path $env:USERPROFILE '.cloudflared'
$Cert   = Join-Path $CfHome 'cert.pem'
$Conf   = Join-Path $CfHome 'config.yml'
$HostName = ('{0}.{1}' -f $Sub, $Domain)

if (-not (Test-Path $Cf)) { throw "找不到 cloudflared：$Cf" }

if (-not (Test-Path $Cert)) {
    Write-Host ''
    Write-Host ' 还没有 Cloudflare 授权凭证。请先执行：' -ForegroundColor Yellow
    Write-Host ('   & "{0}" tunnel login' -f $Cf) -ForegroundColor Cyan
    Write-Host ' 浏览器里选中你的域名并点 Authorize，然后重跑本脚本。'
    Write-Host ''
    exit 1
}

Write-Host ('[1/5] 准备隧道 {0}' -f $TunnelName) -ForegroundColor Cyan
$tid = $null
try {
    $list = (& $Cf tunnel list --output json 2>$null) | ConvertFrom-Json
    $hit = $list | Where-Object { $_.name -eq $TunnelName } | Select-Object -First 1
    if ($hit) { $tid = $hit.id }
} catch { }

if (-not $tid) {
    & $Cf tunnel create $TunnelName | Out-Null
    $list = (& $Cf tunnel list --output json) | ConvertFrom-Json
    $hit = $list | Where-Object { $_.name -eq $TunnelName } | Select-Object -First 1
    $tid = $hit.id
}
if (-not $tid) { throw '创建隧道失败，检查 cloudflared 输出' }
Write-Host ('     tunnel id = {0}' -f $tid) -ForegroundColor Green

Write-Host '[2/5] 写 config.yml' -ForegroundColor Cyan
$cred = Join-Path $CfHome ('{0}.json' -f $tid)
if (-not (Test-Path $cred)) { throw "缺少隧道凭证文件 $cred，先 cloudflared tunnel create" }
$yaml = @"
tunnel: $tid
credentials-file: $cred
no-autoupdate: true
ingress:
  - hostname: $HostName
    service: http://127.0.0.1:$Port
  - service: http_status:404
"@
Set-Content -LiteralPath $Conf -Value $yaml -Encoding UTF8
Write-Host "     $Conf" -ForegroundColor Green

Write-Host '[3/5] 绑 DNS' -ForegroundColor Cyan
& $Cf tunnel route dns $TunnelName $HostName 2>&1 | ForEach-Object { Write-Host "     $_" }

Write-Host '[4/5] 停掉临时隧道，起命名隧道' -ForegroundColor Cyan
Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
$log = Join-Path $Root 'data\_cf.log'
Start-Process -FilePath $Cf `
    -ArgumentList 'tunnel', '--config', $Conf, 'run', $TunnelName `
    -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $Root 'data\_cf_out.log') `
    -RedirectStandardError  $log
Start-Sleep -Seconds 8

Write-Host '[5/5] 验证' -ForegroundColor Cyan
$url = 'https://' + $HostName + '/redeem'
$ok = $false
for ($i = 0; $i -lt 8; $i++) {
    try {
        $r = Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 15
        if ($r.StatusCode -eq 200) { $ok = $true; break }
    } catch { Start-Sleep -Seconds 3 }
}
if ($ok) {
    Write-Host ''
    Write-Host (' 完成：{0} 已指向本机，HTTP 200' -f $url) -ForegroundColor Green
    Set-Content -LiteralPath (Join-Path $Root 'data\_tunnel_url.txt') -Value ('https://' + $HostName) -Encoding UTF8
    Write-Host ' 这个地址可以印到卡券上了。' -ForegroundColor Green
} else {
    Write-Host ''
    Write-Host ' DNS 可能还没生效（Cloudflare 一般 1–3 分钟），稍后用浏览器打开：' -ForegroundColor Yellow
    Write-Host ('   {0}' -f $url) -ForegroundColor Cyan
    Write-Host (' 隧道日志：{0}' -f $log)
}
