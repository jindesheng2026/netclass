$pause = 60
while ($true) {
    $running = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*ingest.py*' }
    if (-not $running) { break }
    Start-Sleep -Seconds $pause
}
cd E:\jin\netclass
Start-Process -FilePath python -ArgumentList 'ingest.py','parse','9000','rest' -WorkingDirectory 'E:\jin\netclass' -RedirectStandardOutput 'data\parse_rest.log' -RedirectStandardError 'data\parse_rest.err.log' -WindowStyle Hidden
