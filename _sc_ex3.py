# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
SOL=re.compile(u'解[:：]|答[:：]|分析[:：]|【解析】|【详解】|【答案】|【分析】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st,rid,rname,pick,qt,seq in c.execute("select q.id,q.stem,q.resource_id,r.name,q.pickable,q.qtype,q.seq from questions q join resources r on r.id=q.resource_id"):
        if not st or not pick: continue
        if not (re.search(u'【\\s*例', st) or re.search(u'【\\s*变式', st)): continue
        if not SOL.search(st): continue
        rows.append((qid,rid,rname or '',len(st),qt,seq,st))
    print('池内【例/变式】且含解/答标记',len(rows),'题')
    from collections import Counter as C
    print(' 卷 top8:',C(x[2][:30] for x in rows).most_common(8))
    print()
    for x in rows[:10]:
        print(' #%d len%d %s seq%d | %s'%(x[0],x[3],x[4],x[5],x[6][:110].replace(chr(10),'~')))
    print()
    print('长度分布: <=100',sum(1 for x in rows if x[3]<=100),'| 101-300',sum(1 for x in rows if 100<x[3]<=300),'| >300',sum(1 for x in rows if x[3]>300))
