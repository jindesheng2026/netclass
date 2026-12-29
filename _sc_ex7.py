# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== stem 含「解析/详解/思路/点拨/点评」且 >180 字 ===')
    n=0; vol=Counter(); samp=[]; std=Counter()
    for qid,st,rid,rname,subj,qt,rgrade in c.execute("select q.id,q.stem,q.resource_id,r.name,r.subject,q.qtype,r.grade from questions q join resources r on r.id=q.resource_id where q.pickable=1"):
        if not st or len(st)<180: continue
        if not re.search(u'解析|详解|思路|点拨|点评|方法总结|规律总结', st): continue
        n+=1; vol[rname or '']+=1; std[subj]+=1
        if len(samp)<8: samp.append((qid,subj,len(st),(st or '')[:100].replace(chr(10),'~')))
    print('命中',n,'题 | 卷',len(vol),'| 学科',dict(std))
    print(' 卷 top8:',vol.most_common(8))
    for s in samp: print('  #%d %s len%d | %s'%(s[0],s[1],s[2],s[3]))
