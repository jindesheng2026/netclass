# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 池内无题号（src_seq 为 null/0）===')
    n=0; vol=Counter(); samp=[]
    for qid,st,rid,rname,src,seq in c.execute("select q.id,q.stem,q.resource_id,r.name,q.src_seq,q.seq from questions q join resources r on r.id=q.resource_id where q.pickable=1"):
        if src not in (None,0,'', '0'): continue
        n+=1; vol[rname or '']+=1
        if len(samp)<8: samp.append((qid,rid,seq,rname or '',(st or '')[:80].replace(chr(10),'~')))
    print('命中',n,'题 | 卷',len(vol))
    print(' 卷 top10:',vol.most_common(10))
    for s in samp: print('  #%d rid%d seq%s %s | %s'%s)
    print()
    print('=== 其中 stem 含【例/方法/总结/要点/技巧】 ===')
    k=0; smp2=[]
    for qid,st,src in c.execute("select q.id,q.stem,q.src_seq from questions q where q.pickable=1"):
        if src not in (None,0,'','0'): continue
        if st and re.search(u'【\\s*例|方法总结|方法归纳|要点提炼|解题技巧|【方法】|【总结】', st):
            k+=1
            if len(smp2)<8: smp2.append((qid,(st or '')[:100].replace(chr(10),'~')))
    print('命中',k,'题')
    for s in smp2: print('  #%d | %s'%s)
