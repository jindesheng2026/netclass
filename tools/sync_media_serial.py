# -*- coding: utf-8 -*-
"""串行补齐 media 差异文件（低并发，失败可见）"""
import os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor

SRC = r'E:\jin\netclass\data\media'
DST = r'D:\netclass_backup\2026-12-02\data\media'
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 4
BUDGET = float(sys.argv[2]) if len(sys.argv) > 2 else 240
t0 = time.time()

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

todo, scanned = [], 0
for d in sorted(e.name for e in os.scandir(SRC) if e.is_dir()):
    if time.time() - t0 > BUDGET:
        break
    scanned += 1
    src = scan(os.path.join(SRC, d))
    dst = scan(os.path.join(DST, d)) if os.path.isdir(os.path.join(DST, d)) else {}
    diff = [f for f, sz in src.items() if dst.get(f) != sz]
    if diff:
        todo.append((d, diff))
print('扫描 %d 个目录，待补 %d 个目录 / %d 个文件' % (scanned, len(todo), sum(len(x[1]) for x in todo)))

ok = fail = 0
errs = []
def cp(item):
    global ok, fail
    d, files = item
    for f in files:
        s, t = os.path.join(SRC, d, f), os.path.join(DST, d, f)
        try:
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(s, t)
            ok += 1
            if os.path.getsize(t) != os.path.getsize(s):
                fail += 1; errs.append((d, f, 'size mismatch'))
        except Exception as ex:
            fail += 1
            if len(errs) < 10:
                errs.append((d, f, type(ex).__name__, str(ex)[:80]))

with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    list(ex.map(cp, todo))
print('成功 %d，失败 %d' % (ok, fail))
for e in errs[:6]:
    print('  ', e)
