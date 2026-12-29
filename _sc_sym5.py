# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
R3=re.compile(r'(?<![﹣\-A-Za-z])V[A-Z]{3}')
c3=0; s3=[]; cDeg=0; cPr=0; sDeg=[]; sPr=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem,q.answer,q.analysis from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st,an,al in rows:
            txt=' '.join(x for x in (st,an,al) if x)
            if not txt: continue
            m=R3.search(txt)
            if m:
                c3+=1
                if len(s3)<25: s3.append((qid,txt[max(0,m.start()-22):m.start()+26].replace('\n','⏎')))
            if '^∘' in txt:
                cDeg+=1
                if len(sDeg)<8:
                    i=txt.index('^∘'); sDeg.append((qid,txt[max(0,i-20):i+18].replace('\n','⏎')))
            if '^′' in txt:
                cPr+=1
                if len(sPr)<8:
                    i=txt.index('^′'); sPr.append((qid,txt[max(0,i-20):i+18].replace('\n','⏎')))
print('V+3字母 题数:',c3)
for q,s in s3: print('  ',q,'|',s)
print()
print('^∘ 题数:',cDeg)
for q,s in sDeg: print('  ',q,'|',s)
print()
print('^′ 题数:',cPr)
for q,s in sPr: print('  ',q,'|',s)
