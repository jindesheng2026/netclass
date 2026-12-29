# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BK=re.compile(u'【知识点\\s*\\d|【题型\\s*\\d|【变式\\s*\\d')
BADEND=re.compile(u'[．。！？\\]）)]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,analysis from questions where pickable=1 and analysis is not null").fetchall()
    ok=0; bad=0; samples=[]
    for q,an in rows:
        m=BK.search(an)
        if not m: continue
        head=an[:m.start()].rstrip()
        if BADEND.search(head) and len(head)>20:
            ok+=1
            if len(samples)<12: samples.append((q,head[-70:]))
        else:
            bad+=1
    print('解析截断后仍以句末标点收尾:',ok,' 否则:',bad)
    for q,t in samples: print(' ',q,'|',repr(t))
