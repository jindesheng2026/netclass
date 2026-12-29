# -*- coding: utf-8 -*-
r"""vec_qtest.py —— 单独测候选卷查询耗时，定位慢在哪一步"""
import sqlite3, time, os, sys
sys.stderr = open(os.devnull, 'w')
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=300)
print('索引:')
for r in c.execute("select name, tbl_name from sqlite_master where type='index' and tbl_name in ('questions','resources')"):
    print('  ', r)

t0 = time.time()
n = c.execute("""select count(*) from resources r
    where r.ext='.pdf' and r.dup_of is null
      and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)""").fetchone()[0]
print('exists 写法 count: %d 卷 用时 %.1fs' % (n, time.time() - t0))

t0 = time.time()
rows = c.execute("""select r.id, r.name, r.stage, r.subject, r.question_count, r.path
    from resources r
    where r.ext='.pdf' and r.dup_of is null
      and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)
      and not exists(select 1 from pool_block pb where pb.rid=r.id)
    order by r.id""").fetchall()
print('全量候选 %d 卷 用时 %.1fs' % (len(rows), time.time() - t0))
c.close()
