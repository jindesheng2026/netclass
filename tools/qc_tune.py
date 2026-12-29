# -*- coding: utf-8 -*-
r"""qc_tune.py —— 看池内卷的 fffd / mix 比例分布，据此定阈值"""
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
SQL = """
select r.id, r.name, count(*) n,
       sum(case when instr(q.stem, char(65533))>0 then 1 else 0 end) fffd,
       sum(case when (instr(q.stem,'A.')>0 or instr(q.stem,'A．')>0)
                  and (instr(q.stem,'B.')>0 or instr(q.stem,'B．')>0)
                  and (instr(q.stem,'C.')>0 or instr(q.stem,'C．')>0) then 1 else 0 end) mix
from questions q join resources r on r.id=q.resource_id
where q.pickable=1
  and coalesce(trim(r.dup_of),'')=''
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists(select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
group by r.id
"""
rows = c.execute(SQL).fetchall()
import collections
for key, idx in (('fffd', 3), ('mix', 4)):
    vals = sorted(((x[idx] or 0) / x[2] for x in rows), reverse=True)
    n = len(vals)
    print('\n== %s 比例分位（%d 卷）==' % (key, n))
    for p in (100, 99.9, 99.5, 99, 98, 95):
        i = min(n - 1, int(n * (100 - p) / 100))
        print('  top %.1f%%  阈值 %.3f' % (p, vals[i]))
    print('  >=0.30: %d 卷 / >=0.50: %d 卷 / >=0.80: %d 卷' % (
        sum(1 for v in vals if v >= 0.30), sum(1 for v in vals if v >= 0.50),
        sum(1 for v in vals if v >= 0.80)))
c.close()
