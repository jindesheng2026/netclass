# -*- coding: utf-8 -*-
r"""stage1_verify.py —— 按 pick_questions 完整 WHERE 核验指定卷可用题数"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import pick_rules

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)

ids = [int(x) for x in sys.argv[1:]] or [53642, 17140, 17897, 1347]
base = pick_rules.QUERY_WHERE if hasattr(pick_rules, 'QUERY_WHERE') else ''
for rid in ids:
    sql = ("select count(*) from questions q join resources r on r.id=q.resource_id "
           "where r.id=? and q.pickable=1 and coalesce(r.internal_only,0)=0 "
           "and coalesce(trim(r.dup_of),'')='' "
           "and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1) "
           "and coalesce(trim(r.stage),'') in ('小学','初中') "
           "and (coalesce(r.quality,0)>=45 or r.quality is null)")
    usable = c.execute(sql, (rid,)).fetchone()[0]
    raw = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
    q = c.execute("select quality from resources where id=?", (rid,)).fetchone()
    gate = c.execute("select active from pool_block where rid=?", (rid,)).fetchone()
    print('卷%-7d  pickable=%3d  可用=%3d  quality=%s  闸active=%s'
          % (rid, raw, usable, q[0] if q else None, gate[0] if gate else '无'))
c.close()
