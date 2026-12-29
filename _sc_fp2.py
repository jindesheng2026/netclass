# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
P=re.compile(r'\(\s*(-?\d+)\s*\)\s*/\s*\(\s*(-?\d+)\s*\)')
def f(m): return m.group(1)+'/'+m.group(2)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.stem,q.answer,q.analysis from questions q where q.pickable=1").fetchall()
n=0; ch=0; samples=[]
bad=[]
for qid,st,an,al in rows:
    a,b,c3=st or '',an or '',al or ''
    if not P.search(' '.join([a,b,c3])): continue
    n+=1
    # 替换后再查是否有形如 1/2/3 的三连
    na=P.sub(f,a); nb=P.sub(f,b); nc=P.sub(f,c3)
    ch+=1
    if re.search(r'\d/\d/+\d',na+nb+nc) or re.search(r'\d/\d/\d',na+nb+nc):
        bad.append((qid,(na+nb+nc)[:80]))
    if len(samples)<14:
        src=[x for x in (a,b,c3) if P.search(x)][0]
        samples.append((qid,P.sub(f,src)[:110]))
print('题数',n,'替换题数',ch,'疑似异常',len(bad))
print('--- 抽样替换后 ---')
for x in samples: print(' q%d | %s'%(x[0],x[1]))
print('--- 异常抽样 ---')
for x in bad[:6]: print(' q%d | %s'%x)
