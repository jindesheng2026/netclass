# 8 进程分片跑 PDF 卷上下标回写
$py = "C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe"
$wd = "E:\jin\netclass"
$n = 8
$per = [math]::Ceiling(2977 / $n)
for ($i = 0; $i -lt $n; $i++) {
    $s = $i * $per
    Start-Process -FilePath $py `
        -ArgumentList "_exp_apply.py", "--apply", "--file", "data\export\_exp_vols_pdf.txt", "--skip", "$s", "--limit", "$per" `
        -WorkingDirectory $wd -WindowStyle Hidden `
        -RedirectStandardOutput "$wd\data\export\_exp_p$i.out" `
        -RedirectStandardError "$wd\data\export\_exp_p$i.err"
    "片$i 起始$s 每片$per"
}
Start-Sleep 3
Get-Process python -ErrorAction SilentlyContinue | Measure-Object | ForEach-Object { "python 进程数 " + $_.Count }
