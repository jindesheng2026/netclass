# -*- coding: utf-8 -*-
r"""next_b2.py —— 按题量 20~45、名称含期中/期末 筛候选，并报 PDF 页数"""
import sqlite3, os, sys
sys.stderr = open(os.devnull, 'w')
import fitz

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
rows = c.execute("""
select pb.rid, r.name, r.grade, r.subject, r.path, r.question_count, coalesce(p.n,0) pool
from pool_block pb
join resources r on r.id = pb.rid
left join (select resource_id, count(*) n from questions where pickable=1 group by resource_id) p
       on p.resource_id = pb.rid
where pb.level='B' and coalesce(pb.active,1)=1
  and r.subject='数学'
  and (r.name like '%期中%' or r.name like '%期末%')
  and r.question_count between 20 and 45
order by pool desc
limit 40
""").fetchall()

print('候选 %d 卷（数学·期中期末·20~45 题）\n' % len(rows))
for rid, name, grade, subj, path, qc, pool in rows:
    if not path or not os.path.exists(path):
        continue
    try:
        d = fitz.open(path)
        np_ = d.page_count
        d.close()
    except Exception as e:
        np_ = -1
    print('  卷%-7d %-6s 池%3d/总%3s 页%-3d %s' % (rid, grade or '?', pool, qc, np_, (name or '')[:50]))
c.close()
