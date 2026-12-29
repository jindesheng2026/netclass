# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
R=re.compile('\u00b4')   # ´ acute
n=0; s=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem,q.options,q.answer from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st,op,an in rows:
            t=' '.join(x for x in (st,op,an) if x)
            if not t or R.search(t) is None: continue
            n+=1
            if len(s)<25:
                m=R.search(t); s.append((qid,t[max(0,m.start()-20):m.start()+25].replace('\n','⏎')))
print('含 ´ 题数:',n)
for q,x in s: print('  ',q,'|',x)
