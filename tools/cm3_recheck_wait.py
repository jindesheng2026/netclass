# -*- coding: utf-8 -*-
"""等 cm3 主任务打印「汇总」后，自动跑原卷复核（origcheck2 口径）"""
import io, os, subprocess, sys, time

ROOT = r'E:\jin\netclass'
PY = r'C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe'
LOG = os.path.join(ROOT, 'data', 'export', 'cm3p_all_apply.log')
OUTL = os.path.join(ROOT, 'data', 'export', 'cm3_recheck.log')

print(u'[%s] 等主任务结束…' % time.strftime('%H:%M:%S'), flush=True)
t0 = time.time()
while time.time() - t0 < 150 * 60:
    try:
        with io.open(LOG, 'r', encoding='utf-8', errors='replace') as f:
            if u'汇总：' in f.read()[-4000:]:
                break
    except Exception:
        pass
    time.sleep(30)
time.sleep(10)
print(u'[%s] 开始复核' % time.strftime('%H:%M:%S'), flush=True)
with io.open(OUTL, 'w', encoding='utf-8') as f:
    p = subprocess.run([PY, os.path.join(ROOT, 'tools', 'cm3_recheck.py')],
                       cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
print(u'[%s] 复核结束 rc=%s' % (time.strftime('%H:%M:%S'), p.returncode), flush=True)