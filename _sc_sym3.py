# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
R_D=re.compile('\u00d0'); R_C=re.compile('\u00a2')
outD=[]; outC=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem,q.answer,q.analysis from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st,an,al in rows:
            txt=' '.join(x for x in (st,an,al) if x)
            for m in R_D.finditer(txt):
                if len(outD)<40:
                    outD.append((qid,txt[max(0,m.start()-18):m.start()+22]))
            for m in R_C.finditer(txt):
                if len(outC)<40:
                    outC.append((qid,txt[max(0,m.start()-18):m.start()+22]))
print('=== Ð 上下文 40 例 ===')
for q,s in outD: print(q,'|',s.replace('\n','⏎'))
print()
print('=== ¢ 上下文 40 例 ===')
for q,s in outC: print(q,'|',s.replace('\n','⏎'))
