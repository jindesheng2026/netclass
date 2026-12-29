# -*- coding: utf-8 -*-
"""等空白图扫描跑完，自动启动裁边（避免两个重 IO 任务抢盘）。

用法：python -u tools/chain_trim_after.py
日志：data/_chain_trim.log
"""
import os
import subprocess
import sys
import time
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
LOG = 'data/_chain_trim.log'


def log(msg):
    line = '%s %s' % (datetime.now().strftime('%m-%d %H:%M:%S'), msg)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line, flush=True)


def procs(keyword):
    try:
        out = subprocess.check_output(
            ['powershell', '-NoProfile', '-Command',
             "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
             "Where-Object { $_.CommandLine -like '*%s*' } | ForEach-Object { $_.ProcessId }" % keyword],
            text=True, stderr=subprocess.DEVNULL)
        return [int(x) for x in out.split() if x.strip().isdigit()]
    except Exception:
        return []


def main():
    while True:
        p = procs('find_blank_images.py')
        if not p:
            break
        log('空白图扫描还在跑（PID %s），30 秒后再看' % '、'.join(map(str, p)))
        time.sleep(30)
    log('空白图扫描已结束，启动裁边')
    fo = open('data/_trim_run5.log', 'a', encoding='utf-8')
    subprocess.Popen([sys.executable, '-u', 'tools/trim_images.py'],
                     stdout=fo, stderr=subprocess.STDOUT, cwd=ROOT)
    time.sleep(8)
    log('裁边已拉起（PID 见下），本守护退出')
    for pid in procs('trim_images.py'):
        log('  裁边 PID %d' % pid)


if __name__ == '__main__':
    main()
