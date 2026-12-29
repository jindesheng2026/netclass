# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
TAIL=re.compile(u'故选|故答案为|故填|故答案|答案[为是]|答[:：]|所以[答案]?[:：]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    A=[];B=[];C=[]
    for qid,anl,rid in c.execute("select q.id,q.analysis,q.resource_id from questions q where q.pickable=1"):
        if not anl: continue
        a=anl.count(u'【分析】');b=anl.count(u'【解答】');e=anl.count(u'【解析】');h=anl.count(u'【详解】')
        if max(a,b,e,h)<2: continue
        kinds=[k for k,v in (('分析',a),('解答',b),('解析',e),('详解',h)) if v>=2]
        if len(kinds)==1: A.append((qid,rid,kinds[0],anl))
        elif set(kinds)<= {'分析','详解'} and (a==h or abs(a-h)<=1): B.append((qid,rid,a,h,anl))
        else: C.append((qid,rid,a,b,e,h,anl))
    print('单一标记重复',len(A),'| 分析+详解配对（正常多小问）',len(B),'| 其他混合',len(C))
    print()
    print('--- 单一标记重复：按标记类型 ---')
    print(Counter(x[2] for x in A).most_common())
    print()
    print('--- 单一重复里，第2处之前有收尾语的 ---')
    n=0
    for qid,rid,k,anl in A:
        tag=u'【%s】'%k
        pos=[m.start() for m in re.finditer(re.escape(tag),anl)]
        if len(pos)<2: continue
        seg=anl[pos[0]:pos[1]]
        if TAIL.search(seg):
            n+=1
            if n<=8:
                print('#%d rid%d %s 2处间距%d'%(qid,rid,k,len(seg)))
                print('   前:',seg[-70:].replace(chr(10),'~'))
                print('   2处:',anl[pos[1]:pos[1]+60].replace(chr(10),'~'))
    print('命中',n,'题')
