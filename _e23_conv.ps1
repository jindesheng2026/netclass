# 单进程批量转 wmf → png（每文件独立 try，失败不中断）
param([string]$ListFile)
Add-Type -AssemblyName System.Drawing
$pairs = Get-Content -LiteralPath $ListFile -Encoding UTF8
$ok = 0; $bad = 0
$sw = [System.Diagnostics.Stopwatch]::StartNew()
foreach ($line in $pairs) {
  if (-not $line) { continue }
  $parts = $line -split "`t"
  $src = $parts[0]; $dst = $parts[1]
  if (Test-Path -LiteralPath $dst) { $ok++; continue }
  try {
    $img = [System.Drawing.Image]::FromFile($src)
    $bmp = New-Object System.Drawing.Bitmap($img.Width, $img.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::White)
    $g.DrawImage($img, 0, 0, $img.Width, $img.Height)
    $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose(); $img.Dispose()
    $ok++
  } catch { $bad++ }
  if (($ok + $bad) % 100 -eq 0) {
    Write-Output ("  进度 {0}  ok {1} bad {2}  {3:N0}s" -f ($ok + $bad), $ok, $bad, $sw.Elapsed.TotalSeconds)
  }
}
Write-Output ("完成 ok {0} bad {1}  {2:N0}s" -f $ok, $bad, $sw.Elapsed.TotalSeconds)
