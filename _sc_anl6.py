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
        if not anl or len(anl.strip())<20: continue
        mks=MK.findall(ans); shape[tuple(mks)]+=1
        rows.append((qid,rid,seq,mks,ans,anl))
    print('answer 含【答案】 且 analysis 已有≥20字：',len(rows),'题')
    print('形态:',shape.most_common(10))
    print()
    for x in rows[:10]:
        ans=x[4]; a0=ans.find(u'【答案】')
        print('#%d rid%d seq%d 标记:%s pos%d/%d 前段占比%.0f%%'%(x[0],x[1],x[2],'/'.join(x[3]),a0,len(ans),100.0*a0/len(ans)))
        print('   复制前40:',x[4][:40].replace(chr(10),'~'))
        print('   切后60:',x[4][a0:a0+60].replace(chr(10),'~'))
        print('   后段尾40:',x[4][-40:].replace(chr(10),'~'))
