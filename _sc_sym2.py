# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
R_D=re.compile('\u00d0')          # Ð
R_C=re.compile('\u00a2')          # ¢
R_V=re.compile(r'V[A-Z]{2,3}')
cD=cC=cV=0; sD=[]; sC=[]; sV=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st in rows:
            if not st: continue
            if R_D.search(st):
                cD+=1
                if len(sD)<5: sD.append((qid,st[:70]))
            if R_C.search(st):
                cC+=1
                if len(sC)<5: sC.append((qid,st[:70]))
            if R_V.search(st):
                cV+=1
                if len(sV)<5: sV.append((qid,st[:70]))
print('Ð (∠乱码) 题数:',cD)
for q,s in sD: print('   ',q,'|',s.replace('\n','⏎'))
print('¢ (′乱码) 题数:',cC)
for q,s in sC: print('   ',q,'|',s.replace('\n','⏎'))
print('V+大写字母 (△乱码) 题数:',cV)
for q,s in sV: print('   ',q,'|',s.replace('\n','⏎'))
