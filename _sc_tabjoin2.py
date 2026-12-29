# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
pat=re.compile(u'(?<=[0-9])[ \\u00a0\\t]+(人数（人）|次数（人）|人数|次数|频数|数量)\\s*\\|')
hits=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem from questions where pickable=1 and stem like '%|%|%'").fetchall()
for qid,st in rows:
    m=pat.search(st or '')
    if m: hits.append((qid,st[max(0,m.start()-50):m.end()+50]))
print('同一行内「数字+空格+人数/次数+竖线」:',len(hits))
for q in hits[:20]:
    print(' ',q[0],'|',q[1].replace('\n','⏎'))
