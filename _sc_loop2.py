# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
P=re.compile(r'\^\([⋅·•]\)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id from questions where pickable=1").fetchall()
    ids=[r[0] for r in rows if False]
    q=c.execute("select id,stem,answer,analysis from questions where pickable=1 and (stem like '%^(⋅)%' or stem like '%^(·)%' or stem like '%^(•)%' or answer like '%^(⋅)%' or analysis like '%^(⋅)%' or stem like '%^(。) %')").fetchall()
    print('题数',len(q))
    for qid,st,an,al in q:
        t=' || '.join([st or '',an or '',al or ''])
        segs=[t[max(0,m.start()-25):m.end()+18].replace('\n','\\n') for m in P.finditer(t)]
        print(qid,'|','  @@  '.join(segs)[:500])
    # 另一种：数字后直接点 0.1 5⋅ / 6⋅
    print('--- 无^点式 0.x y⋅ ---')
    for r in c.execute("select id,substr(stem,1,160) from questions where pickable=1 and (stem like '%⋅%') and (stem like '%0.1 5%' or stem like '%0.6 6%' or stem like '%3.33%')").fetchall():
        print(r[0],(r[1] or '').replace('\n','\\n')[:150])
