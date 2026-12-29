# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cnt=Counter(); rows=[]
    for qid,anl,st,rid in c.execute("select q.id,q.analysis,q.stem,q.resource_id from questions q where q.pickable=1"):
        if not anl: continue
        a=anl.count(u'【分析】'); b=anl.count(u'【解答】'); e=anl.count(u'【解析】'); h=anl.count(u'【详解】')
        if a>=2 or b>=2 or e>=2 or h>=2:
            cnt[(a,b,e,h)]+=1
            rows.append((qid,rid,a,b,e,h,len(anl),anl,st))
    print('解析里同类标记出现 ≥2',len(rows),'题')
    print(' (分析,解答,解析,详解) 组合 top10:',cnt.most_common(10))
    print()
    for x in rows[:8]:
        anl=x[7]
        m2=[m.start() for m in re.finditer(u'【分析】|【解答】|【解析】|【详解】', anl)]
        print('#%d rid%d 分析%d 解答%d 解析%d 详解%d len%d'%(x[0],x[1],x[2],x[3],x[4],x[5],x[6]))
        if len(m2)>=2:
            print('   第1标记后:',anl[m2[0]:m2[0]+60].replace(chr(10),'~'))
            print('   第2标记前40:',anl[max(0,m2[1]-45):m2[1]].replace(chr(10),'~'))
            print('   第2标记:',anl[m2[1]:m2[1]+60].replace(chr(10),'~'))
