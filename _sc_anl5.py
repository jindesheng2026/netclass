# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
MK=re.compile(u'【答案】|【解析】|【详解】|【解答】|【点睛】|【分析】|【小问')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]; shape=Counter()
    for qid,ans,anl,rid,seq in c.execute("select q.id,q.answer,q.analysis,q.resource_id,q.seq from questions q where q.pickable=1"):
        if not ans or u'【答案】' not in ans: continue
        if anl and anl.strip(): pass
        mks=MK.findall(ans)
        shape[tuple(mks)]+=1
        rows.append((qid,rid,seq,mks,ans,anl))
    print('answer 含【答案】且 analysis 已有内容',len(rows),'题')
    print()
    print('形态 top12:',shape.most_common(12))
    print()
    for x in rows[:10]:
        print('#%d rid%d seq%d 标记:%s'%(x[0],x[1],x[2],'/'.join(x[3])))
        print('   answer前70:',x[4][:70].replace(chr(10),'~'))
        print('   answer长%d analysis长%d'%(len(x[4]),len(x[5] or '')))
