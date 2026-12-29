# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
A2=re.compile(r'1\s+\+\s+1\s*(?:是|为|=|＝)')
B2=re.compile(r'(?<![0-9.])([1-9])\s+\+\s+([1-9])\s*(?:是定值|为定值|是|为)')
hitA=[]; hitB=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st in rows:
            if not st: continue
            if A2.search(st): hitA.append((qid,st))
            elif B2.search(st): hitB.append((qid,st))
print('A2 带空格 1 + 1:',len(hitA))
for q,s in hitA[:6]:
    i=A2.search(s).start(); print('  ',q,'|',repr(s[max(0,i-40):i+80]))
print('B2 带空格 n + n 是/为:',len(hitB))
for q,s in hitB[:6]:
    i=B2.search(s).start(); print('  ',q,'|',repr(s[max(0,i-40):i+80]))
