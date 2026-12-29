# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
STEMW=re.compile(u'求|解不等式|如图|已知|下列|多少|哪|判断|若|计算|证明|画出|请|下列|填空|选择|回答')
CUTMK=re.compile(u'【解析】|【详解】|【解答】|【点睛】|【分析】|【小问')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ok=[]; skip=[]; empty=[]
    for qid,ans,anl,rid,seq in c.execute("select q.id,q.answer,q.analysis,q.resource_id,q.seq from questions q where q.pickable=1"):
        if not ans or u'【答案】' not in ans: continue
        if not anl or len(anl.strip())<20: continue
        a0=ans.find(u'【答案】')
        m=CUTMK.search(ans, a0+4)
        a1=m.start() if m else len(ans)
        new=ans[a0:a1].strip()
        front=ans[:a0]
        if a0>0 and not STEMW.search(front[:120]):
            skip.append((qid,rid,seq,front[-40:],new[:50])); continue
        if len(new.replace(u'【答案】','').strip())<3:
            empty.append((qid,rid,seq,new)); continue
        ok.append((qid,rid,seq,len(ans),len(new),front[-30:].replace(chr(10),'~'),new[:60].replace(chr(10),'~')))
    print('可切',len(ok),'| 前段像答案跳过',len(skip),'| 切后空',len(empty))
    print()
    print('--- 跳过（前段无题干词）---')
    for x in skip[:8]: print('#%d rid%d seq%d 前段尾:%s | 切后:%s'%(x[0],x[1],x[2],x[3].replace(chr(10),'~'),x[4]))
    print()
    print('--- 切后空 ---')
    for x in empty[:8]: print('#%d rid%d seq%d %s'%(x[0],x[1],x[2],x[3].replace(chr(10),'~')))
    print()
    print('--- 可切抽样 ---')
    for x in ok[:10]: print('#%d rid%d %d->%d 前段:%s | 新:%s'%(x[0],x[1],x[3],x[4],x[5],x[6]))
