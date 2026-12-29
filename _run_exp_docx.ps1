chcp 65001 > $null
$py = "C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe"
$root = "E:\jin\netclass"
Set-Location $root
$ids = Get-Content (Join-Path $root "data\export\_exp_vols_docx.txt") -Raw
$ids = ($ids -split '\s+') | Where-Object { $_ -ne '' } | ForEach-Object { [int]$_ }
$n = 2
$per = [int][math]::Ceiling($ids.Count / $n)
for ($i = 0; $i -lt $n; $i++) {
    $lo = $i * $per
    $hi = [math]::Min($ids.Count, $lo + $per) - 1
    if ($hi -lt $lo) { continue }
    $slice = $ids[$lo..$hi]
    $part = Join-Path $root ("data\export\_exp_docx_p$i.txt")
    ($slice -join ' ') | Set-Content $part -Encoding utf8
    $out = Join-Path $root ("data\export\_exp_docx_p$i.out")
    $err = Join-Path $root ("data\export\_exp_docx_p$i.err")
    Start-Process -FilePath $py -WindowStyle Hidden -ArgumentList @(
        (Join-Path $root "_exp_apply.py"), "--file", $part, "--apply"
    ) -RedirectStandardOutput $out -RedirectStandardError $err -WorkingDirectory $root
    Write-Output ("shard " + $i + " : " + $slice.Count + " vols")
}
