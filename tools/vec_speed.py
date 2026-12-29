# -*- coding: utf-8 -*-
r"""vec_speed.py —— 对比 get_drawings / get_cdrawings 的单卷耗时"""
import os, sys, time, sqlite3
import pymupdf

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
rows = c.execute("""select r.id, r.path from resources r
    where r.ext='.pdf' and r.dup_of is null and r.question_count>=3
      and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)
    order by r.id limit 12""").fetchall()
print('样本 12 卷')
for fn_name in ('get_drawings', 'get_cdrawings'):
    t0 = time.time(); tot = 0
    for rid, path in rows:
        if not path or not os.path.exists(path):
            continue
        doc = pymupdf.open(path)
        for i in range(min(2, doc.page_count)):
            pg = doc[i]
            arr = getattr(pg, fn_name)()
            tot += len(arr)
        doc.close()
    dt = time.time() - t0
    print('%-14s 12卷x2页 用时 %.1fs (%.2fs/卷) 图形对象 %d' % (fn_name, dt, dt / 12, tot))
c.close()
