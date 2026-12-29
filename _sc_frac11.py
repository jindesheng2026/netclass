# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
P1=re.compile(r'1\s*\+\s*1\s*(?:是|=|为|＝)')
P2=re.compile(r'(?<![0-9.])[1-9]\s*\+\s*[1-9]\s*(?:是定值|为定值|=)')
P3=re.compile(r'[1-9]\s*[＋+]\s*[1-9]\s*是定值')
hit1=[]; hit2=[]
n=0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=c.execute("""select q.id,q.stem from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st in rows:
            if not st: continue
            n+=1
            if P1.search(st): hit1.append((qid,st[:90]))
            elif P3.search(st): hit2.append((qid,st[:90]))
print('扫数学池内',n,'题')
print('A. 1 + 1 是/= 形态:',len(hit1))
for q,s in hit1[:10]: print('  ',q,'|',s.replace('\n','⏎'))
print('B. 数字+数字 是定值:',len(hit2))
for q,s in hit2[:10]: print('  ',q,'|',s.replace('\n','⏎'))
