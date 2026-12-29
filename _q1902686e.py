# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.pickable,length(q.stem),substr(q.stem,1,90),length(q.analysis),substr(q.answer,1,30),
                             r.name
                      from questions q left join resources r on r.id=q.resource_id
                      where q.analysis like '%延长𝐵𝐶交𝑦轴于点𝐸%' or q.analysis like '%延长BC交y轴于点E%'""").fetchall()
    for i,r in enumerate(rows):
        print('---',i+1,'id',r[0],'rid',r[1],'seq',r[2],'pick',r[3],'stemlen',r[4],'anllen',r[6])
        print('   stem:',(r[5] or '').replace('\n','⏎'))
        print('   ans:',(r[7] or '').replace('\n','⏎'))
        print('   res:',r[8])
    print()
    rows2=c.execute("""select id,seq,pickable,substr(stem,1,50),substr(answer,1,20) from questions
                       where resource_id=734805 and seq<=5 order by id""").fetchall()
    for r in rows2: print(tuple(r))
