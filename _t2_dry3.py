# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'(?<![0-9])([0-9a-zA-Z])t2(＋|\\+|-|－|;|；)')
MATH=re.compile(u'(二次函数|抛物线|函数关系|函数表达式|解析式为)')
PHYS=re.compile(u'(力|速度|加速度|mg|动能|冲量|功率|sinθ|cosθ|mass)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%t2%' or analysis like '%t2%' or answer like '%t2%')").fetchall()
    ok=[]; occ=0
    for qid,rid,st,an,al in rows:
        blob=(st or '')+(an or '')+(al or '')
        if not PAT.search(blob): continue
        if PHYS.search(blob): continue
        if not MATH.search(blob): continue
        occ+=len(PAT.findall(blob)); ok.append((qid,rid))
    print('数学语境 + t2+运算符：',len(ok),'处',occ)
    import random; random.seed(9)
    for qid,rid in random.sample(ok,min(8,len(ok))):
        a=c.execute('select analysis from questions where id=?',[qid]).fetchone()[0] or ''
        s=PAT.search(a)
        if s: print(qid,rid,'|',a[max(0,s.start()-25):s.end()+15].replace('\n',' '))
        else: print(qid,rid,'(stem 命中)')
