# -*- coding: utf-8 -*-
import os, sys, time
sys.stdout.reconfigure(encoding="utf-8")
M = r"E:\jin\netclass\data\media"
ds = [x for x in os.listdir(M) if x.isdigit() and os.path.isdir(os.path.join(M, x))]
t0 = time.time(); n = 0; failed = 0
for x in ds:
    p = os.path.join(M, x)
    try:
        if not os.listdir(p):
            os.rmdir(p); n += 1
    except Exception:
        failed += 1
rest = [x for x in os.listdir(M) if os.path.isdigit() if False] if False else [x for x in os.listdir(M) if x.isdigit()]
empty_left = sum(1 for x in rest if not os.listdir(os.path.join(M, x)))
print("删除空目录 %d 个，失败 %d，用时 %.0fs" % (n, failed, time.time()-t0))
print("剩余目录 %d，其中空目录 %d" % (len(rest), empty_left))
