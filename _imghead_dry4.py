# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
MED=r'E:\jin\netclass\data\media'
EXTS=['png','wmf','jpg','jpeg','gif','emf']
MAIN=re.compile(r'^(p\d+_\d+)')
OKTAIL={'','png','wmf','jpg','jpeg','gif','emf'}
def segs(t):
    out=[]
    for m in re.finditer(r'【IMG:', t):
        j=t.find('】', m.end()); k=t.find('【IMG:', m.end())
        if j<0 and k<0:
            out.append((m.start(), m.end(), t[m.end():], len(t))); break
        e=min([x for x in (j,k) if x>=0])
        if k>=0 and k==e: out.append((m.start(), m.end(), t[m.end():e], e))
    return out
def fix_one(rid,t):
    ch=0; bad=0; edits=[]
    for st0,en0,name,endpos in segs(t):
        nm=name.strip()
        mb=MAIN.match(nm)
        if not mb: bad+=1; continue
        base=mb.group(1); rest=nm[len(base):].strip().lstrip('.')
        if rest.lower() not in OKTAIL: bad+=1; continue   # 名字里混了正文 → 不碰
        hit=None
        for e in EXTS:
            f=base+'.'+e
            if os.path.exists(os.path.join(MED,str(rid),f)): hit=f; break
        if not hit: bad+=1; continue
        m2=re.match(r'【IMG:([^】]*)】', t[endpos:])
        rep = '' if (m2 and m2.group(1).strip()==hit) else ('【IMG:'+hit+'】')
        edits.append((st0,endpos,rep)); ch+=1
    for a,b,rep in sorted(edits, reverse=True): t=t[:a]+rep+t[b:]
    return t,ch,bad
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis from questions where pickable=1").fetchall()
okq=0; chsum=0; left=0; both=0; ctxout=[]
for qid,rid,seq,st,al in rows:
    n1,c1,b1=fix_one(rid,st or ''); n2,c2,b2=fix_one(rid,al or '')
    if c1+c2==0: continue
    okq+=1; chsum+=c1+c2
    if (b1+b2)>0: both+=1
    if any(x[2].strip() for x in segs(n1)): left+=1
    if any(x[2].strip() for x in segs(n2)): left+=1
    if len(ctxout)<9 and (b1+b2)==0:
        for old,new in ((st or '',n1),(al or '',n2)):
            if old==new: continue
            i=0
            while i<min(len(old),len(new)) and old[i]==new[i]: i+=1
            ctxout.append((qid,rid,seq,old[max(0,i-45):i+45],new[max(0,i-45):i+80]))
            break
print('纯形态可改题',okq,'段',chsum,'| 其中还有改不了段的题',both,'| 改后残留断头字段',left)
print('--- 改动点上下文（全干净题）---')
for qid,rid,seq,a,b in ctxout:
    print('q%d r%d s%d'%(qid,rid,seq))
    print('  B:',a.replace('\n','|'))
    print('  A:',b.replace('\n','|'))
