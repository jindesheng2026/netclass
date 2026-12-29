# -*- coding: utf-8 -*-
import sys, re, random, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
R_GAP = re.compile(r'[\u4e00-\u9fa5]\s+[\u4e00-\u9fa5]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.path from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
hit=[r for r in rows if R_GAP.search(r[4] or '')]
print('中文间空格命中:',len(hit))
random.seed(3)
s=random.sample(hit,14)
for i,h in enumerate(s,1):
    print('【%d】qid=%s rid=%s seq=%s %s'%(i,h[0],h[1],h[2],h[3]))
    print('  题:',(h[4] or '').replace('\n',' ')[:140])
    print('  答:',(h[5] or '').replace('\n',' ')[:70])
