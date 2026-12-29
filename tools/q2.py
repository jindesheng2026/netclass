# -*- coding: utf-8 -*-
r"""q2.py —— 逐条查询计时，无缓冲输出"""
import sqlite3, time, sys
sys.stderr = open(os.devnull, 'w') if False else sys.stderr
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=5)

def t(label, sql, args=()):
    t0 = time.time()
    try:
        n = c.execute(sql, args).fetchone()[0]
    except Exception as e:
        print('%-30s ERR %s' % (label, e), flush=True); return
    print('%-30s %8d  %.2fs' % (label, n, time.time() - t0), flush=True)

t('resources 总数', 'select count(*) from resources')
t('resources pdf', "select count(*) from resources where ext='.pdf'")
t('questions pickable', 'select count(*) from questions where pickable=1')
t('pickable 卷数', 'select count(distinct resource_id) from questions where pickable=1')
t('exists 写法', """select count(*) from resources r
    where r.ext='.pdf' and r.dup_of is null
      and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)""")
t('join 写法', """select count(*) from resources r join
    (select distinct resource_id rid from questions where pickable=1) p on p.rid=r.id
    where r.ext='.pdf' and r.dup_of is null""")
t('pool_block', 'select count(*) from pool_block')
c.close()
