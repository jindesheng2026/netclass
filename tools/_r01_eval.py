# -*- coding: utf-8 -*-
"""R01 评估：R01 涉及卷上，几何重建（subsup=True）相比现状，碎片度是否下降"""
import sys, sqlite3, random, re, time
sys.path.insert(0, r'E:\jin\netclass')
import textkit

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rids = [r[0] for r in c.execute("SELECT DISTINCT resource_id FROM questions WHERE stem LIKE '%1 1 1%'")]
print('R01 涉及卷 %d' % len(rids))
random.seed(3)
sample = random.sample(rids, min(40, len(rids)))
now = time.time()
res = []
for rid in sample:
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    if not r or r['path'].lower().endswith('.docx') or r['path'].lower().endswith('.doc'):
        continue
    try:
        std, _ = textkit.extract_pdf(r['path'], subsup=False)
        rich, _ = textkit.extract_pdf(r['path'], subsup=True)
    except Exception as e:
        res.append((rid, 'ERR:' + str(e)[:40], 0, 0))
        continue
    s0 = sum(textkit._frag_score(x) for x in std)
    s1 = sum(textkit._frag_score(x) for x in rich)
    res.append((rid, r['name'][:28], s0, s1))
print('耗时 %.0fs' % (time.time() - now))
better = [x for x in res if x[3] < x[2]]
same = [x for x in res if x[3] == x[2]]
worse = [x for x in res if x[3] > x[2]]
print('改善 %d / 持平 %d / 变差 %d / 共 %d' % (len(better), len(same), len(worse), len(res)))
for x in better[:12]:
    print('  改善 rid=%d %s  %d→%d' % (x[0], x[1], x[2], x[3]))
for x in worse[:6]:
    print('  变差 rid=%d %s  %d→%d' % (x[0], x[1], x[2], x[3]))
