# -*- coding: utf-8 -*-
import sys, re, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
R=re.compile(r'[a-zA-Z]\d(?![0-9])[^a-zA-Z0-9]{0,4}[a-zA-Z]\d(?![0-9])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.ext,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject=%s"%("'数学'"),).fetchall()
hit=[]
for qid,rid,seq,st,ext,subj in rows:
    st=st or ''
    if R.search(st) and ('+' in st or '﹣' in st or '-' in st):
        hit.append((qid,rid,seq,st,ext))
print('命中',len(hit))
print('按扩展名',collections.Counter(x[4] for x in hit).most_common())
print('涉及卷',len(set(x[1] for x in hit)))
def cl(s,n): return (s or '').replace('\n',' ')[:n]
random.seed(91)
for x in random.sample(hit,10):
    print('qid=%s rid=%s ext=%s | %s'%(x[0],x[1],x[4],cl(x[3],90)))
