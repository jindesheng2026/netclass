# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
P2=re.compile(r'(?<=[。；，、）】])\s*页\s+')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    rows=c.execute("select id,stem from questions where pickable=1 and stem like '%页%'").fetchall()
arr=[(q,s) for q,s in rows if P2.search(s or '')]
print('P2 命中',len(arr))
random.seed(41)
for q,s in random.sample(arr,12):
    print('qid=%s %s'%(q,(s or '').replace('\n','⏎')[:130]))
    print()
