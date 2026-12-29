@echo off
chcp 65001 >nul
setlocal
echo Stopping old server on port 8000 ...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }"
timeout /t 2 >nul
echo Starting Jin Laoshi School site ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0ensure_server.ps1"
echo.
echo Local : http://127.0.0.1:8000
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do echo LAN   : http://%%a:8000
echo.
echo Teacher account: teacher / teacher123
echo Logs: data\_srv_err.log  data\_autostart.log
echo.
pause
