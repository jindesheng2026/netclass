# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem from questions where pickable=1 and stem like '%'||char(10)||'%'").fetchall()
    print('含换行题干',len(rows))
    hit=[]
    for qid,s in rows:
        lines=[x.strip() for x in s.split('\n')]
        short=[x for x in lines if 0<len(x)<=3]
        if short: hit.append((qid,short,s))
    print('含超短行',len(hit))
    for qid,short,s in hit[:10]:
        print('==',qid,'短线:',short)
        print('  ',s[:150].replace('\n','⏎'))
