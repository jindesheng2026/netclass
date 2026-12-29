# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
RV=re.compile(r'(?<![﹣\-A-Za-z])V[A-Z]{2,3}')
RVbad=re.compile(r'[锥体棱]')
cV=0; sV=[]; cH=0; sH=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st in rows:
            if not st: continue
            for m in RV.finditer(st):
                pre=st[max(0,m.start()-8):m.start()]
                if RVbad.search(pre): continue
                cV+=1
                if len(sV)<25: sV.append((qid,st[max(0,m.start()-25):m.start()+30].replace('\n','⏎')))
                break
            if '^' in st:
                cH+=1
                if len(sH)<20:
                    i=st.index('^'); sH.append((qid,st[max(0,i-25):i+30].replace('\n','⏎')))
print('V(△) 收窄后题数:',cV)
for q,s in sV: print('  ',q,'|',s)
print()
print('含 ^ 题数:',cH)
for q,s in sH: print('  ',q,'|',s)
