# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
P=re.compile(r'\(\s*[-\d]+\s*\)\s*/\s*\(\s*[-\d]+\s*\)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.stem,q.answer,q.analysis,q.pickable from questions q where q.pickable=1").fetchall()
    hit=[]
    for qid,st,an,al,pk in rows:
        s=' | '.join([st or '',an or '',al or ''])
        m=P.findall(s)
        if m: hit.append((qid,m))
print('命中题数',len(hit))
c2=collections.Counter()
for qid,m in hit:
    for x in m: c2[x.replace(' ','')]+=1
print('形态top15',c2.most_common(15))
print('样式抽样',[x[1][:3] for x in hit[:8]])
