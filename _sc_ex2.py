# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 任意位置含【例 标记 ===')
    n=0; vol=Counter(); picks=Counter(); samp=[]
    for qid,st,rname,pick in c.execute("select q.id,q.stem,r.name,q.pickable from questions q join resources r on r.id=q.resource_id"):
        if not st: continue
        if re.search(u'【\\s*例', st) or re.search(u'【\\s*变式', st):
            n+=1; vol[rname]+=1; picks[pick]+=1
            if len(samp)<8: samp.append((qid,pick,st[:80].replace(chr(10),'~')))
    print('命中',n,'题 | pickable',dict(picks),'| 卷',len(vol))
    for s in samp: print('  #%d pick=%s | %s'%s)
    print()
    print('=== 讲义类卷（name 含 讲/专题/复习/学案/教案/导学）===')
    n2=0; byp=Counter(); names=Counter()
    for rid,rname,subj in c.execute("select id,name,subject from resources where name is not null"):
        if re.search(u'讲|专题|复习|学案|教案|导学|讲义|精讲|串讲', rname):
            names[rname]+=1
    print('讲义类卷',len(names),'个')
    cnt=0; pk=Counter(); ex=Counter()
    for qid,st,pick in c.execute("select q.id,q.stem,q.pickable from questions q join resources r on r.id=q.resource_id where r.name is not null"):
        pass
