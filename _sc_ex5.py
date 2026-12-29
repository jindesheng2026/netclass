# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
A=re.compile(u'【答案】|【解析】|【详解】|【分析】|【解答】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== stem 里含【答案】/【解析】 的池内题 ===')
    n=0; vol=Counter(); samp=[]; ln=[]
    for qid,st,rid,rname,pick,qt,anl in c.execute("select q.id,q.stem,q.resource_id,r.name,q.pickable,q.qtype,q.analysis from questions q join resources r on r.id=q.resource_id"):
        if not st or not pick: continue
        if not A.search(st): continue
        n+=1; vol[rname or '']+=1; ln.append(len(st))
        if len(samp)<10: samp.append((qid,len(st),bool((anl or '').strip()),st[:110].replace(chr(10),'~')))
    print('命中',n,'题 | 卷',len(vol),'| 长度中位',sorted(ln)[len(ln)//2] if ln else '-')
    print(' 卷 top8:',vol.most_common(8))
    for s in samp: print('  #%d len%d anl=%s | %s'%s)
    print()
    print('=== 讲义类卷池内题数 ===')
    t=0; volok=set()
    for qid,rname in c.execute("select q.id,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1"):
        if rname and re.search(u'讲|专题|复习|学案|教案|导学|讲义|精讲|串讲', rname):
            t+=1; volok.add(rname)
    print('讲义类卷池内题',t,'| 卷',len(volok))
