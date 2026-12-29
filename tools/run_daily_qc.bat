@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
cd /d E:\jin\netclass
"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe" tools\daily_qc.py >> data\daily_qc.log 2>&1
