# -*- coding: utf-8 -*-
import sys, re, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
MAP={'a':'ₐ','e':'ₑ','h':'ₕ','i':'ᵢ','j':'ⱼ','k':'ₖ','l':'ₗ','m':'ₘ','n':'ₙ','o':'ₒ','p':'ₚ','r':'ᵣ','s':'ₛ','t':'ₜ','u':'ᵤ','v':'ᵥ','x':'ₓ'}
UNDL=re.compile(r'([A-Za-z])_([a-z])(?![a-z])')
UNDLB=re.compile(r'([A-Za-z])_\{([a-z])\}')
def rep(t):
    if not t: return t,0,0
    ok=skip=0
    def f(m):
        nonlocal ok,skip
        c=m.group(2)
        if c in MAP: ok+=1; return m.group(1)+MAP[c]
        skip+=1; return m.group(0)
    t=UNDLB.sub(f,t); t=UNDL.sub(f,t)
    return t,ok,skip
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_subl_bak'").fetchone()[0]:
        c.execute('create table _subl_bak as select * from questions where 0')
    rows=c.execute("select id,stem,options,answer,analysis,resource_id from questions where pickable=1").fetchall()
    log=[]; okt=0; skt=0; n=0; unmappable=collections.Counter()
    for qid,st,op,an,al,rid in rows:
        ns,o1,s1=rep(st); no,o2,s2=rep(op); na,o3,s3=rep(an); nl,o4,s4=rep(al)
        if (ns,no,na,nl)==(st,op,an,al): continue
        c.execute('insert into _subl_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',[ns,no,na,nl,qid])
        okt+=o1+o2+o3+o4; skt+=s1+s2+s3+s4; n+=1
        log.append([qid,o1+o2+o3+o4,clean(ns or '')[:90]])
    c.commit()
    print('字母下标 修复题',n,'可转',okt,'无法转(留字面)',skt)
    p=r'E:\jin\netclass\data\export\字母下标转Unicode_20261214.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','替换处数','题干(后90字)']); w.writerows(log)
    print('台账',p,len(log))
    # 剩余字面统计
    left=collections.Counter()
    for qid,st,op,an,al,rid in rows:
        for txt in (st,op,an,al):
            for m in UNDL.finditer(txt or ''): left[m.group(0)]+=1
    print('残留字面 top8:',left.most_common(8),'总',sum(left.values()))
    r=c.execute('select stem from questions where id=524172').fetchone()
    print('524172 后:',r[0][:120])
