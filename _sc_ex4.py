# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
SOL=re.compile(u'(?:^|\\n)\\s*(?:解|答|分析|证明)\\s*[:：]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st,rid,rname,pick,qt in c.execute("select q.id,q.stem,q.resource_id,r.name,q.pickable,q.qtype from questions q join resources r on r.id=q.resource_id"):
        if not st or not pick: continue
        if len(st)<200: continue
        if not SOL.search(st): continue
        rows.append((qid,rid,rname or '',len(st),qt,st))
    print('池内 stem 含「解：/答：」行首且 >200 字',len(rows),'题')
    print(' 卷数',len(set(x[1] for x in rows)))
    print(' 卷名 top10:',Counter(x[2][:26] for x in rows).most_common(10))
    print(' 长度中位',sorted(x[3] for x in rows)[len(rows)//2] if rows else '-')
    print()
    for x in rows[:10]:
        print(' #%d rid%d len%d | %s'%(x[0],x[1],x[3],x[5][:130].replace(chr(10),'~')))
