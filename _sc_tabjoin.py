# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
pat=re.compile(u'(?<=[0-9])\\s+(人数|次数|频数|人数（人）|次数（人）|数量|人数人)\\s*\\|')
hits=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,resource_id,stem,options from questions where pickable=1 and stem like '%|%|%'""").fetchall()
print('池内含竖线题:',len(rows))
for qid,rid,st,op in rows:
    m=pat.search(st or '')
    if m:
        hits.append((qid,st[max(0,m.start()-40):m.end()+40]))
print('命中「数字+空格+人数/次数+竖线」:',len(hits))
for h in hits[:15]:
    print(' ',h[0],'|',h[1].replace('\n','⏎'))
