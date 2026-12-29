# -*- coding: utf-8 -*-
r"""next_b.py —— B 级 active 卷候选（聚合版，避免逐卷子查询）"""
import sqlite3, os

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)

rows = c.execute("""
select pb.rid, r.name, r.grade, r.subject, r.path, r.question_count, coalesce(p.n,0) pool
from pool_block pb
join resources r on r.id = pb.rid
left join (select resource_id, count(*) n from questions where pickable=1 group by resource_id) p
       on p.resource_id = pb.rid
where pb.level='B' and coalesce(pb.active,1)=1
""").fetchall()
print('B 级 active 卷:', len(rows))

cand = [x for x in rows if x[4] and os.path.exists(x[4])]
print('路径存在:', len(cand))
cand.sort(key=lambda x: -x[6])
print('\n池内题数 top 30：')
for rid, name, grade, subj, path, qc, pool in cand[:30]:
    print('  卷%-8d %-6s %-4s 池%3d/总%3s  %s' % (rid, grade, subj, pool, qc or '?', (name or '')[:44]))
c.close()
