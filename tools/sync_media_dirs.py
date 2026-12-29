# -*- coding: utf-8 -*-
"""按目录比对，精准补齐 media 缺失文件（不做全盘 robocopy 扫描）"""
import os, sys, shutil
from concurrent.futures import ThreadPoolExecutor

SRC = r'E:\jin\netclass\data\media'
DST = r'D:\netclass_backup\2026-12-02\data\media'
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 260   # 秒，留出统计时间

def subdirs(p):
    with os.scandir(p) as it:
        return [e.name for e in it if e.is_dir()]

a, b = set(subdirs(SRC)), set(subdirs(DST))
missing_dirs = sorted(a - b)
print('源目录 %d，备份 %d，整目录缺 %d' % (len(a), len(b), len(missing_dirs)))

def cp_dir(d):
    s, t = os.path.join(SRC, d), os.path.join(DST, d)
    n = 0
    try:
        for root, dirs, files in os.walk(s):
            rel = os.path.relpath(root, s)
            out = t if rel == '.' else os.path.join(t, rel)
            os.makedirs(out, exist_ok=True)
            for f in files:
                sp = os.path.join(root, f)
                dp = os.path.join(out, f)
                if not os.path.exists(dp) or os.path.getsize(dp) != os.path.getsize(sp):
                    shutil.copy2(sp, dp); n += 1
    except Exception as e:
        print('  失败', d, str(e)[:60])
    return n

done = 0
with ThreadPoolExecutor(max_workers=32) as ex:
    for n in ex.map(cp_dir, missing_dirs):
        done += n
print('补齐整目录：%d 个目录，写入 %d 个文件' % (len(missing_dirs), done))
