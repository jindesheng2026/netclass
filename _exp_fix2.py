# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0,r'E:\jin\netclass')
os.environ['PARSE_QEDGE']='1'; os.environ['PARSE_SECT']='1'
import db, parser
MAP={}
for ch,b in zip('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'): MAP[ord(ch)]=b
for ch,b in zip('₀₁₂₃₄₅₆₇₈₉','0123456789'): MAP[ord(ch)]=b
SUP=set('⁰¹²³⁴⁵⁶⁷⁸⁹'); SUB=set('₀₁₂₃₄₅₆₇₈₉')
def norm(s): return (s or '').translate(MAP)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    r=c.execute('select id,path,name,ext,subject,grade from resources where id=735578').fetchone()
    new=parser.parse_resource({'id':r[0],'path':r[1],'name':r[2],'ext':r[3],'subject':r[4],'grade':r[5]})[1] or []
    old=c.execute('select id,seq,stem from questions where resource_id=735578 order by seq').fetchall()
    nk={}
    for q in new: nk.setdefault(norm(q.get('stem') or ''),[]).append(q.get('stem') or '')
    plan=[]
    for qid,seq,st in old:
        ns=norm(st or '')
        best=None;bl=0
        for k,v in nk.items():
            L=0
            for a,b in zip(ns,k):
                if a!=b: break
                L+=1
            if L>bl: bl=L; best=v[0]
        if not best or bl<25: continue
        # 前缀覆盖，只替换 上标/下标 位
        out=list(st); ok=True; n=0
        for i in range(bl):
            if st[i]!=best[i]:
                if best[i] in SUP or best[i] in SUB:
                    out[i]=best[i]; n+=1
                else: ok=False; break
        if not ok or n==0: continue
        plan.append((qid,seq,''.join(out),n))
    print('补修',len(plan))
    for qid,seq,nst,n in plan:
        c.execute('update questions set stem=? where id=?',[nst,qid])
        print('qid=%s seq=%s 改%s处 | %s'%(qid,seq,n,repr(nst[:95])))
    c.commit()
