# -*- coding: utf-8 -*-
r"""smoke_qc.py —— 真实解析冒烟：找 3 卷 pending 跑 parse_one，看质检是否介入"""
import sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import ingest

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
rows = c.execute("""select id,name from resources
                    where parse_status in ('pending','failed')
                      and ext in ('.pdf','.docx','.doc')
                      and coalesce(trim(stage),'') in ('小学','初中')
                    limit 3""").fetchall()
print('待解析样例:', [(r[0], r[1][:30]) for r in rows])
for rid, name in rows:
    res = ingest.parse_one(rid, force=False)
    c2 = sqlite3.connect(r'E:\jin\netclass\data\app.db')
    grade = c2.execute("select count(*), coalesce(sum(pickable),0) from questions where resource_id=?", (rid,)).fetchone()
    gate = c2.execute("select level,reason,note from pool_block where rid=? and coalesce(active,1)=1", (rid,)).fetchone()
    c2.close()
    print('\n卷%-7d %s' % (rid, name[:34]))
    print('  解析: %s' % {k: res.get(k) for k in ('ok', 'status', 'count', 'answer_count', 'seconds', 'msg')})
    print('  入库: 题%d / pickable%d | 质检: %s' % (grade[0], grade[1], gate or 'PASS'))
c.close()
