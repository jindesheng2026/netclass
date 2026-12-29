# -*- coding: utf-8 -*-
import sys, re, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
MED=r'E:\jin\netclass\data\media'
EXTS=['png','wmf','jpg','jpeg','gif','emf']
MAIN=re.compile(r'^(p\d+_\d+)')
EXTONLY=re.compile(r'^(p\d+_\d+)\.(png|wmf|jpg|jpeg|gif|emf)\s*$', re.I)
IMGF=re.compile(r'【IMG:[^】]*】')

def segs(t):
    out=[]
    for m in re.finditer(r'【IMG:', t):
        j=t.find('】', m.end()); k=t.find('【IMG:', m.end())
        if j<0 and k<0:
            out.append((m.start(), m.end(), t[m.end():], len(t))); break
        e=min([x for x in (j,k) if x>=0])
        if k>=0 and k==e:
            out.append((m.start(), m.end(), t[m.end():e], e))
    return out

def fix_one(rid, t):
    """返回 (新文本, 改了几段, 改不了几段)"""
    ch=0; bad=0; edits=[]
    for st0,en0,name,endpos in segs(t):
        nm=name.strip()
        me=EXTONLY.match(nm)
        if me:
            f=me.group(1)+'.'+me.group(2).lower()
            if os.path.exists(os.path.join(MED,str(rid),f)):
                # 后面紧跟同名完整标记 → 删断头
                tail=t[endpos:]
                m2=re.match(r'【IMG:([^】]*)】', tail)
                if m2 and m2.group(1).strip()==f:
                    edits.append((st0, endpos, ''))
                else:
                    edits.append((st0, endpos, '【IMG:%s】'%f))
                ch+=1; continue
        mb=MAIN.match(nm)
        if mb:
            base=mb.group(1); rest=nm[len(base):]
            for e in EXTS:
                f=base+'.'+e
                if os.path.exists(os.path.join(MED,str(rid),f)):
                    rest2=rest.lstrip('.')
                    edits.append((st0, endpos, '【IMG:%s】%s'%(f, rest2)))
                    ch+=1; break
            else:
                bad+=1
            continue
        bad+=1
    for a,b,rep in sorted(edits, reverse=True):
        t=t[:a]+rep+t[b:]
    return t, ch, bad

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,analysis,qtype from questions where pickable=1").fetchall()
okq=0; badq=0; chsum=0; samples=[]
for qid,rid,seq,st,al,qt in rows:
    st=st or ''; al=al or ''
    n1,ch1,b1=fix_one(rid,st)
    n2,ch2,b2=fix_one(rid,al)
    if ch1+ch2==0 and b1+b2==0: continue
    if ch1+ch2>0:
        okq+=1; chsum+=ch1+ch2
        if len(samples)<6 and ch1>0 and b1>0: samples.append((qid,rid,seq,'STEM',st[:150],n1[:150]))
        elif len(samples)<6 and ch2>0 and b2>0: samples.append((qid,rid,seq,'ANL',al[:150],n2[:150]))
    if b1+b2>0: badq+=1
print('池内 %d 题'%len(rows))
print('可改题 %d（改 %d 段）| 仍有改不了的题 %d'%(okq,chsum,badq))
print('--- 抽样 before/after ---')
for qid,rid,seq,fld,a,b in samples:
    print('q%d r%d s%d [%s]'%(qid,rid,seq,fld))
    print('  BEFORE:',a.replace('\n','|'))
    print('  AFTER :',b.replace('\n','|'))
    print()
