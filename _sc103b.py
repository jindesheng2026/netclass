# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('--- 循环点族（^(⋅)/^(·)/^(•)）---')
    rows=c.execute("select id,resource_id,seq,stem,answer from questions where pickable=1 and (stem like '%^(⋅)%' or stem like '%^(·)%' or stem like '%^(•)%' or answer like '%^(⋅)%' or answer like '%^(·)%')").fetchall()
    for r in rows:
        print(r[0],'r%s s%s'%(r[1],r[2]),'ANS',(r[4] or '')[:40])
        print('   ',(r[3] or '').replace('\n','\\n')[:420])
    print('--- sin2 样本 12 ---')
    for r in c.execute("select id,substr(stem,1,220) from questions where pickable=1 and stem like '%sin2%' limit 12").fetchall():
        print(r[0],(r[1] or '').replace('\n','\\n')[:200])
