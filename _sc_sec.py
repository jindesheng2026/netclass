# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEC=re.compile(u'^[一二三四五六七八九十]+、.{0,18}$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hits=[]
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1").fetchall():
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f: continue
            ls=[x.strip() for x in f.split('\n') if x.strip()]
            if len(ls)>=2 and SEC.match(ls[-1]) and not re.search(u'题|分|共', ls[-1]):
                hits.append((qid,lab,ls[-1]))
    print('命中',len(hits),'题',len(set(h[0] for h in hits)))
    from collections import Counter
    print(Counter(h[2] for h in hits).most_common(12))
    for h in hits[:8]: print(' ',h)
