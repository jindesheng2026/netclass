# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
STEMW=re.compile(u'求|解不等式|如图|已知|下列|多少|哪|判断|若|计算|证明|画出|请|填空|选择|回答|_|题答案|A\\.|B\\.|C\\.|D\\.|则|是________')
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
        new=ans[a0+4:a1].strip()
        front=ans[:a0]
        if a0>0 and not STEMW.search(front):
            skip.append((qid,rid,seq,front[-40:],new[:40])); continue
        if len(new)<1:
            empty.append((qid,rid,seq,ans[:80])); continue
        ok.append((qid,rid,seq,len(ans),len(new),front[-28:].replace(chr(10),'~'),new[:55].replace(chr(10),'~')))
    print('可切',len(ok),'| 跳过',len(skip),'| 真空',len(empty))
    print()
    print('--- 跳过 ---')
    for x in skip[:10]: print('#%d rid%d seq%d 前段尾:%s | 切后:%s'%(x[0],x[1],x[2],x[3].replace(chr(10),'~'),x[4]))
    print()
    print('--- 真空 ---')
    for x in empty[:10]: print('#%d rid%d seq%d %s'%(x[0],x[1],x[2],x[3].replace(chr(10),'~')))
    print()
    print('--- 可切抽12 ---')
    for x in ok[:12]: print('#%d rid%d %d->%d 前段:%s | 新:%s'%(x[0],x[1],x[3],x[4],x[5],x[6]))
