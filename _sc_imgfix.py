# -*- coding: utf-8 -*-
import sys, re, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
MED=r'E:\jin\netclass\data\media'
EXTS=['png','wmf','jpg','jpeg','gif','emf']
MAIN=re.compile(r'^(p\d+_\d+)')
def heads(t):
    out=[]
    for m in re.finditer(r'【IMG:', t):
        j=t.find('】', m.end()); k=t.find('【IMG:', m.end())
        if j<0 and k<0: out.append((m.end(), t[m.end():])); break
        e=min([x for x in (j,k) if x>=0])
        if k>=0 and k==e: out.append((m.end(), t[m.end():e]))
    return out
def resolve(rid,nm):
    nm=nm.strip()
    m=MAIN.match(nm)
    if not m: return None
    base=m.group(1); d=os.path.join(MED,str(rid))
    for e in EXTS:
        f=base+'.'+e
        if os.path.exists(os.path.join(d,f)): return base+'.'+e, nm[len(base):]
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,analysis from questions where pickable=1").fetchall()
res=collections.Counter(); ok_q=set(); tot_q=set()
for qid,rid,st,al in rows:
    for t in (st or '', al or ''):
        hs=heads(t)
        if not hs: continue
        tot_q.add(qid)
        for pos,nm in hs:
            if nm.strip()=='':
                res['C 空名']+=1; continue
            f2=resolve(rid,nm)
            if f2:
                res['可修:文件已定位']+=1; ok_q.add(qid)
            else:
                fo=t[pos+len(nm):]
                m2=re.match(r'【IMG:([^】]*)】',fo)
                if m2 and m2.group(1).strip()==nm.strip():
                    res['A 同名重复(可删)']+=1; ok_q.add(qid)
                else:
                    res['不可修']+=1
print('涉及题',len(tot_q),'| 至少一段可修',len(ok_q),'| 全不可修题',len(tot_q-ok_q))
for k,v in res.items(): print(' ',k,v)
