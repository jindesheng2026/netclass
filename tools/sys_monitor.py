# -*- coding: utf-8 -*-
"""
独立系统资源监控（不跑任何解析/业务任务）
采样: CPU / 内存 / 磁盘容量 / 磁盘IO忙时 / Top 进程
日志: E:\\jin\\netclass\\data\\sys_monitor.log
用法:
  python sys_monitor.py            # 常驻监控, 默认 2 秒采样
  python sys_monitor.py --once     # 只采一次并退出(自检)
  python sys_monitor.py --interval 5
"""
import argparse
import os
import sys
import time
import logging
from datetime import datetime

import psutil

BASE = r"E:\jin\netclass\data"
LOG_FILE = os.path.join(BASE, "sys_monitor.log")
WATCH_DISKS = ["C:", "E:"]
TOP_N = 3

CPU_WARN = 80.0
MEM_WARN = 85.0
DISK_BUSY_WARN = 90.0

os.makedirs(BASE, exist_ok=True)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    encoding="utf-8",
)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def disk_io_snapshot():
    snap = {}
    try:
        io = psutil.disk_io_counters(perdisk=True)
        if io:
            for name, data in io.items():
                snap[name] = getattr(data, "busy_time", 0)
    except Exception:
        pass
    return snap


def disk_busy_prev(prev, now, interval_sec):
    out = {}
    if not prev or not now:
        return out
    for name, busy_now in now.items():
        busy_prev = prev.get(name, busy_now)
        delta = max(0, busy_now - busy_prev)
        out[name] = min(100.0, delta / (interval_sec * 1000) * 100)
    return out


def top_processes():
    procs = []
    for p in psutil.process_iter(["name", "cpu_percent", "memory_info"]):
        try:
            info = p.info
            name = info.get("name")
            if not name:
                try:
                    name = p.name()
                except Exception:
                    name = "?"
            if "Idle" in name:
                continue
            mem = info.get("memory_info")
            procs.append((
                name,
                info.get("cpu_percent") or 0.0,
                mem.rss / 1024 / 1024 if mem else 0,
            ))
        except Exception:
            continue
    procs.sort(key=lambda x: x[1], reverse=True)
    return procs[:TOP_N]


def sample(prev_io, interval):
    cpu = psutil.cpu_percent(interval=0.4)
    vm = psutil.virtual_memory()
    mem_used_gb = vm.used / 1024**3
    mem_total_gb = vm.total / 1024**3
    mem_avail_gb = vm.available / 1024**3
    mem_pct = vm.percent

    io_now = disk_io_snapshot()
    busy = disk_busy_prev(prev_io, io_now, interval)

    disk_cap = []
    for d in WATCH_DISKS:
        try:
            u = psutil.disk_usage(d)
            disk_cap.append(f"{d} 容量{u.percent:.0f}%({u.used/1024/1024/1024:.1f}/{u.total/1024/1024/1024:.1f}G)")
        except Exception:
            disk_cap.append(f"{d} 不可用")

    top = top_processes()
    top_str = "; ".join(f"{n} CPU{c:.0f}% 内存{m:.0f}M" for n, c, m in top)

    parts = [
        f"CPU {cpu:.1f}%",
        f"内存 {mem_pct:.0f}%({mem_used_gb:.1f}/{mem_total_gb:.1f}G 可用{mem_avail_gb:.1f}G)",
        " ".join(disk_cap),
    ]
    for d in WATCH_DISKS:
        if d in busy:
            parts.append(f"{d}IO忙{busy[d]:.0f}%")
    parts.append("Top: " + top_str)
    line = " | ".join(parts)

    warns = []
    if cpu > CPU_WARN:
        warns.append(f"CPU>{CPU_WARN}")
    if mem_pct > MEM_WARN:
        warns.append(f"内存>{MEM_WARN}%")
    for d in WATCH_DISKS:
        if busy.get(d, 0) > DISK_BUSY_WARN:
            warns.append(f"{d}IO忙>{DISK_BUSY_WARN}%")
    if warns:
        line = "[WARN " + ",".join(warns) + "] " + line

    return line, io_now


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--once", action="store_true")
    args = ap.parse_args()

    print(f"监控日志: {LOG_FILE}")
    print(f"采样间隔: {args.interval}s  监控磁盘: {','.join(WATCH_DISKS)}")

    prev_io = disk_io_snapshot()
    time.sleep(0.2)

    if args.once:
        line, _ = sample(prev_io, args.interval)
        print(line)
        logging.info(line)
        return

    try:
        while True:
            line, prev_io = sample(prev_io, args.interval)
            print(line, flush=True)
            logging.info(line)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("监控已停止")


if __name__ == "__main__":
    main()
