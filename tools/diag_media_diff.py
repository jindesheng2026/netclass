# -*- coding: utf-8 -*-
"""诊断：找出反复补不上的目录与文件，打印失败原因"""
import os, shutil
SRC = r'E:\jin\netclass\data\media'
DST = r'D:\netclass_backup\2026-12-02\data\media'

bad = []
for d in sorted(e.name for e in os.scandir(SRC) if e.is_dir()):
    sp, dp = os.path.join(SRC, d), os.path.join(DST, d)
    try:
        src = {e.name: e.stat().st_size for e in os.scandir(sp) if e.is_file()}
    except Exception as ex:
        print('源目录读不了', d, ex); continue
    try:
        dst = {e.name: e.stat().st_size for e in os.scandir(dp) if e.is_file()} if os.path.isdir(dp) else {}
    except Exception as ex:
        print('备份目录读不了', d, ex); dst = {}
    diff = [f for f, sz in src.items() if dst.get(f) != sz]
    if diff:
        bad.append((d, diff, len(src)))

print('仍有差异的目录 %d 个，涉及文件 %d 个' % (len(bad), sum(len(x[1]) for x in bad)))
for d, diff, n in bad[:8]:
    print('  rid=%s 源 %d 文件，缺 %d 个，例：%s' % (d, n, len(diff), diff[:3]))

# 对前 3 个目录逐个试拷并打印异常
for d, diff, _ in bad[:3]:
    for f in diff[:5]:
        s, t = os.path.join(SRC, d, f), os.path.join(DST, d, f)
        try:
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(s, t)
            print('  拷成功', d, f, os.path.getsize(t))
        except Exception as ex:
            print('  拷失败', d, f, type(ex).__name__, str(ex)[:100])
