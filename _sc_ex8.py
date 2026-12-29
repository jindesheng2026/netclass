# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
# 严判据：stem 里出现「讲解骨架」独立标记（半角方括号或全角【】的知识/方法/技巧块）
B=re.compile(u'\\[\\s*解析\\s*\\]|\\[\\s*答案\\s*\\]|【\\s*(?:技巧方法|方法归纳|方法总结|解题思路|思路点拨|知识要点|知识点梳理|规律总结|点睛)\\s*】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0; vol=Counter(); samp=[]; pickc=Counter()
    for qid,st,rid,rname,pick,src,qt in c.execute("select q.id,q.stem,q.resource_id,r.name,q.pickable,q.src_seq,q.qtype from questions q join resources r on r.id=q.resource_id"):
        if not st or not B.search(st): continue
        n+=1; vol[rname or '']+=1; pickc[pick]+=1
        if len(samp)<12: samp.append((qid,pick,src,rname or '',st[:110].replace(chr(10),'~')))
    print('stem 含讲解骨架标记',n,'题 | pickable',dict(pickc),'| 卷',len(vol))
    print(' 卷 top10:',vol.most_common(10))
    for s in samp: print('  #%d pick=%s src=%s %s | %s'%s)
