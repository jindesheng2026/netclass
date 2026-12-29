# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    an=c.execute('select answer from questions where id=1262099').fetchone()[0]
    print('=== #1262099 answer 全文（后 700 字）===')
    print(an[340:])
    print()
    print('=== 全库 2,813 题结构分布 ===')
    A=re.compile(u'【答案】'); P=re.compile(u'【解析】|【详解】|【分析】|【解答】')
    both=0; onlyA=0; onlyP=0; posA=[]; can=[]
    for qid,a,anl in c.execute("select id,answer,analysis from questions where pickable=1"):
        if not a: continue
        ma=A.search(a); mp=P.search(a)
        if not ma: continue
        if mp: both+=1
        else: onlyA+=1
        posA.append(ma.start()/max(1,len(a)))
        if mp and ma.start()<mp.start() and not (anl or '').strip():
            can.append((qid,ma.start(),mp.start(),len(a)))
    print('有【答案】且也有解析标记',both,'| 只有【答案】',onlyA)
    print('【答案】位置（占全长比例）中位',sorted(posA)[len(posA)//2] if posA else '-')
    print('可拆（且 analysis 为空）',len(can))
    for x in can[:8]: print('  #%d 答案段起%d 解析起%d 总长%d'%x)
