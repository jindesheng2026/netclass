# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.pickable,length(q.stem),substr(q.stem,1,70)
                      from questions q where q.analysis like '%延长𝐵𝐶交𝑦轴于点𝐸%' or q.analysis like '%延长BC交y轴于点E%'""").fetchall()
    print('同解析题:',len(rows))
    for r in rows: print(r)
    print()
    rows2=c.execute("""select id,seq,pickable,substr(stem,1,50),substr(answer,1,20) from questions
                       where resource_id=734805 and seq<=5 order by id""").fetchall()
    for r in rows2: print(r)
