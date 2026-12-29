# -*- coding: utf-8 -*-
import sys, re, random, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
LOW=re.compile(r'[a-z]\d(?![0-9])')
UP=re.compile(r'[A-Z]\d')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,r.ext from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[]
for qid,rid,seq,st,ext in rows:
    st=st or ''
    if len(LOW.findall(st))>=2 and len(UP.findall(st))==0 and ('+' in st or u'﹣' in st):
        hit.append((qid,rid,seq,st,ext))
print('收紧命中',len(hit),'卷',len(set(x[1] for x in hit)),collections.Counter(x[4] for x in hit).most_common())
def cl(s,n): return (s or '').replace('\n',' ')[:n]
random.seed(93)
for x in random.sample(hit,10):
    print('qid=%s rid=%s | %s'%(x[0],x[1],cl(x[3],95)))
