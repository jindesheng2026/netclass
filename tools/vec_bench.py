# -*- coding: utf-8 -*-
r"""vec_bench.py —— 逐卷计时，找出拖慢的卷"""
import os, time, sqlite3, sys
import pymupdf
sys.stderr = open(os.devnull, 'w')

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
rows = c.execute("""select r.id, r.path, r.question_count from resources r
    where r.ext='.pdf' and r.dup_of is null and r.question_count>=3
      and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)
    order by r.id limit 300""").fetchall()
timing = []
for rid, path, qn in rows:
    if not path or not os.path.exists(path):
        continue
    t0 = time.time()
    try:
        doc = pymupdf.open(path)
        n = doc.page_count
        idx = list(range(min(3, n)))
        if n > 6:
            idx.append(n // 2)
        for i in idx:
            pg = doc[i]
            _ = len(pg.get_text('text') or '')
            _ = pg.get_drawings()
        doc.close()
    except Exception as e:
        timing.append((time.time() - t0, rid, 'EXC ' + type(e).__name__, n if 'n' in dir() else 0))
        continue
    timing.append((time.time() - t0, rid, qn, n))
timing.sort(reverse=True)
print('共 %d 卷，总耗时 %.1fs' % (len(timing), sum(x[0] for x in timing)))
print('最慢 10 卷：')
for t, rid, qn, n in timing[:10]:
    print('  %.1fs 卷%-7s 题%-4s 页%-4s' % (t, rid, qn, n))
c.close()
