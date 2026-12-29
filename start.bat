@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8

set "PYEXE="
set "PYARGS="
if defined NETCLASS_PYTHON (
  if exist "%NETCLASS_PYTHON%" set "PYEXE=%NETCLASS_PYTHON%"
)
if not defined PYEXE (
  where python >nul 2>nul
  if not errorlevel 1 set "PYEXE=python"
)
if not defined PYEXE (
  where py >nul 2>nul
  if not errorlevel 1 (
    set "PYEXE=py"
    set "PYARGS=-3"
  )
)
if not defined PYEXE (
  echo 没有找到 python，请先安装 Python 3.10+ 并勾选 Add to PATH，或设置 NETCLASS_PYTHON。
  pause
  exit /b 1
)
start "金老师网校 - 服务窗口" cmd /k "%PYEXE%" %PYARGS% app.py
timeout /t 4 >nul
start "" http://127.0.0.1:8000
exit /b 0
