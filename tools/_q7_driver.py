# -*- coding: utf-8 -*-
"""逐片跑 _q7_scan_all.py，从 30001 直到全库最大 id。"""
import subprocess, sys, time, sqlite3, glob, json, os
os.chdir(r"E:\jin\netclass")
PY = r"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe"
c = sqlite3.connect(r"data/app.db")
maxid = c.execute("SELECT MAX(id) FROM questions").fetchone()[0]
c.close()
lo = 30001
step = 30000
t0 = time.time()
while lo <= maxid:
    hi = min(lo + step - 1, maxid)
    p = subprocess.run([PY, r"tools\_q7_scan_all.py", str(lo), str(hi)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    line = [l for l in p.stdout.splitlines() if l.startswith("[")]
    print((line[-1] if line else p.stdout[-200:]), flush=True)
    lo = hi + 1
print("全部完成，总用时 %.0f 分钟" % ((time.time() - t0) / 60))
