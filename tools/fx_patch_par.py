# -*- coding: utf-8 -*-
u"""FX 并行 patch：把候选卷切片给多个 fx_rebuild 进程跑（只 patch、不删增题）"""
import os, sys, sqlite3, subprocess, time, argparse, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
PY = r'C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe'
DB = os.path.join(ROOT, 'data', 'app.db')

ap = argparse.ArgumentParser()
ap.add_argument('--total', type=int, default=40)
ap.add_argument('--workers', type=int, default=4)
a = ap.parse_args()

CJK = re.compile(u'[一-龥]')
c = sqlite3.connect(DB, timeout=180)
BASE = """FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级') AND q.pickable=1 AND r.ext='.pdf'"""
tot = {}
for rid, n in c.execute('SELECT q.resource_id, count(*) ' + BASE + ' GROUP BY q.resource_id'):
    tot[rid] = n
bad = {}
for rid, s in c.execute("SELECT q.resource_id, q.stem " + BASE + " AND instr(q.stem, char(10)) > 0"):
    last = (s or u'').rstrip().split('\n')[-1]
    flat = re.sub(u'\\s+', '', last)
    rr = len(CJK.findall(last)) / max(1, len(flat))
    if len(flat) < 34 and rr < 0.35:
        bad[rid] = bad.get(rid, 0) + 1
keep = [rid for rid, n in tot.items() if n >= 5 and bad.get(rid, 0) / float(n) >= 0.25]
c.close()
rids = keep[:a.total]
print(u'候选卷 %d，本次 %d，并发 %d' % (len(keep), len(rids), a.workers), flush=True)
n = max(1, (len(rids) + a.workers - 1) // a.workers)
chunks = [rids[i:i + n] for i in range(0, len(rids), n)]
env = dict(os.environ, PARSE_XAWARE='1')
t0 = time.time()
procs = []
for i, ch in enumerate(chunks):
    lg = open(os.path.join(ROOT, 'data', 'export', 'fxp_%d.log' % i), 'w', encoding='utf-8')
    p = subprocess.Popen([PY, os.path.join(ROOT, 'tools', 'fx_rebuild.py'),
                          '--rids', ','.join(str(x) for x in ch), '--patch', '--apply'],
                         stdout=lg, stderr=subprocess.STDOUT, env=env)
    procs.append(p)
for p in procs:
    p.wait()
print(u'全部完成，用时 %.1f 分钟' % ((time.time() - t0) / 60.0), flush=True)
for i in range(len(chunks)):
    print(u'--- 分片%d ---' % i, flush=True)
    p = os.path.join(ROOT, 'data', 'export', 'fxp_%d.log' % i)
    for line in open(p, encoding='utf-8').read().splitlines()[-4:]:
        print(u'  ' + line, flush=True)
