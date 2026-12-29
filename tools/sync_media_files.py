# -*- coding: utf-8 -*-
"""逐个资源目录比对文件名与大小，补齐已存在目录里的缺文件"""
import os, sys, shutil, time
from concurrent.futures import ThreadPoolExecutor

SRC = r'E:\jin\netclass\data\media'
DST = r'D:\netclass_backup\2026-12-02\data\media'
START = time.time()
BUDGET = float(sys.argv[1]) if len(sys.argv) > 1 else 250

def scan(p):
    out = {}
    try:
        with os.scandir(p) as it:
            for e in it:
                if e.is_file():
                    out[e.name] = e.stat().st_size
    except Exception:
        pass
    return out

dirs = sorted(e.name for e in os.scandir(SRC) if e.is_dir())
todo = []
for i, d in enumerate(dirs):
    if time.time() - START > BUDGET:
        print('时间到，已扫 %d/%d 个目录，建议再跑一次' % (i, len(dirs)))
        break
    s = scan(os.path.join(SRC, d))
    t = scan(os.path.join(DST, d)) if os.path.isdir(os.path.join(DST, d)) else {}
    diff = [f for f, sz in s.items() if t.get(f) != sz]
    if diff:
        todo.append((d, diff))

print('待补目录 %d 个' % len(todo))

def cp(item):
    d, files = item
    n = 0
    for f in files:
        sp, dp = os.path.join(SRC, d, f), os.path.join(DST, d, f)
        try:
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            shutil.copy2(sp, dp); n += 1
        except Exception:
            pass
    return n

total = 0
with ThreadPoolExecutor(max_workers=32) as ex:
    for n in ex.map(cp, todo):
        total += n
print('补写 %d 个文件' % total)
