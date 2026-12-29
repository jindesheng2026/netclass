# -*- coding: utf-8 -*-
r"""q3.py —— 只测 join 写法和查询计划"""
import sqlite3, time, os
DB = r'E:\jin\netclass\data\app.db'
print('DB 大小 %.0f MB' % (os.path.getsize(DB) / 1048576), flush=True)
c = sqlite3.connect(DB, timeout=5)

def plan(sql):
    print('--', flush=True)
    for r in c.execute('EXPLAIN QUERY PLAN ' + sql):
        print('   ', r, flush=True)

sqlA = """select count(*) from resources r
    where r.ext='.pdf' and r.dup_of is null
      and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)"""
sqlB = """select count(*) from resources r join
    (select distinct resource_id rid from questions where pickable=1) p on p.rid=r.id
    where r.ext='.pdf' and r.dup_of is null"""

for name, sql in (('A exists', sqlA), ('B join', sqlB)):
    plan(sql)
    t0 = time.time()
    try:
        n = c.execute(sql).fetchone()[0]
        print('%s -> %d  用时 %.2fs' % (name, n, time.time() - t0), flush=True)
    except Exception as e:
        print('%s ERR %s' % (name, e), flush=True)
c.close()
