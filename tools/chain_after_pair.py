# -*- coding: utf-8 -*-
"""配对补 dry 结束后，串行接力跑：裁边 -> 空白图扫描。

用法：python -u tools/chain_after_pair.py [等待的PID]
不传 PID 则自己找命令行含 fill_from_teacher.py 的 python 进程。
两个子任务各自写自己的日志（_trim_chain.log / _blank_chain.log），
本脚本只记起止与退出码到 data/_chain.log，避免日志互相覆盖。
"""
import os
import sys
import time
import ctypes
import subprocess
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

STILL_ACTIVE = 259
CHAIN_LOG = 'data/_chain.log'


def log(msg):
    line = '%s %s' % (datetime.now().strftime('%m-%d %H:%M:%S'), msg)
    with open(CHAIN_LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line, flush=True)


def alive(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(h)
    return bool(ok) and code.value == STILL_ACTIVE


def find_pair_pid():
    """通过 PowerShell 找命令行含 fill_from_teacher 的 python 进程"""
    try:
        out = subprocess.check_output(
            ['powershell', '-NoProfile', '-Command',
             "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
             "Where-Object { $_.CommandLine -like '*fill_from_teacher*' -and "
             "$_.CommandLine -like '*dry*' } | "
             "ForEach-Object { $_.ProcessId }"],
            text=True, stderr=subprocess.DEVNULL)
        pids = [int(x) for x in out.split() if x.strip().isdigit()]
        return pids[0] if pids else None
    except Exception:
        return None


def pair_finished_normally():
    """dry 正常结束会打印「清单已出」"""
    try:
        with open('data/_pair_dry.log', encoding='utf-8', errors='ignore') as f:
            f.seek(max(0, os.path.getsize('data/_pair_dry.log') - 8000))
            return '清单已出' in f.read()
    except Exception:
        return False


def find_procs(keyword):
    """找命令行含指定关键字的 python 进程（用来避免同一脚本被重复启动）"""
    try:
        out = subprocess.check_output(
            ['powershell', '-NoProfile', '-Command',
             "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
             "Where-Object { $_.CommandLine -like '*%s*' } | "
             "ForEach-Object { $_.ProcessId }" % keyword],
            text=True, stderr=subprocess.DEVNULL)
        return [int(x) for x in out.split() if x.strip().isdigit()]
    except Exception:
        return []


def run(name, script, logfile, keyword):
    # 若这个脚本已经被外部手动启动，就等它跑完，不再重复启动（否则两个进程抢同一份进度文件）
    exist = find_procs(keyword)
    if exist:
        log('%s 已有外部进程在跑（PID %s），等它结束' % (name, '、'.join(map(str, exist))))
        while find_procs(keyword):
            time.sleep(60)
        log('%s 外部进程已结束，跳过重复启动' % name)
        return 0
    log('%s 开始：%s' % (name, script))
    t0 = time.time()
    with open(logfile, 'a', encoding='utf-8') as fo:
        code = subprocess.call([sys.executable, '-u', script], stdout=fo, stderr=subprocess.STDOUT)
    mins = (time.time() - t0) / 60
    log('%s 结束：退出码 %s，用时 %.1f 分钟，日志 %s' % (name, code, mins, logfile))
    return code


def main():
    pid = int(sys.argv[1]) if len(sys.argv) > 1 else None
    if pid is None:
        pid = find_pair_pid()
    if pid is None:
        log('没找到在跑的配对补进程，按「已完成」处理，直接进入接力')
    else:
        log('接力守护已启动，盯住配对补 PID %d（每 60 秒查一次）' % pid)
        while alive(pid):
            time.sleep(60)

    if pair_finished_normally():
        log('配对补 dry 已正常结束（日志出现「清单已出」）')
    else:
        log('警告：配对补进程已消失，但日志里没有「清单已出」，可能是中断/崩溃，请稍后核对其结果')

    log('等 90 秒，让核对表 watcher 把结果写完')
    time.sleep(90)

    c1 = run('裁边', 'tools/trim_images.py', 'data/_trim_chain.log', 'trim_images.py')
    c2 = run('空白图扫描', 'tools/find_blank_images.py', 'data/_blank_chain.log', 'find_blank_images.py')

    # 空白图扫完自动合并一份汇总
    try:
        subprocess.call([sys.executable, 'tools/find_blank_images.py', '--merge'])
    except Exception as e:
        log('合并失败：%s' % e)

    log('接力全部结束（裁边 %s / 空白图 %s）' % (c1, c2))


if __name__ == '__main__':
    main()
