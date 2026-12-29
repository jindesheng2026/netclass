# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
SUB=str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉')
UND=re.compile(r'([A-Za-z])_(\d{1,2})(?!\d)')
UNDB=re.compile(r'([A-Za-z])_\{(\d{1,2})\}')
def fix(t):
    if not t: return t
    t=UNDB.sub(lambda m: m.group(1)+m.group(2).translate(SUB), t)
    t=UND.sub(lambda m: m.group(1)+m.group(2).translate(SUB), t)
    return t
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_sub_bak'").fetchone()[0]:
        c.execute('create table _sub_bak as select * from questions where 0')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    log=[]; n=0
    for qid,st,op,an,al in rows:
        ns,no,na,nl=fix(st),fix(op),fix(an),fix(al)
        if (ns,no,na,nl)==(st,op,an,al): continue
        c.execute('insert into _sub_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',[ns,no,na,nl,qid])
        cnt=sum(len(UND.findall(x or ''))+len(UNDB.findall(x or '')) for x in (st,op,an,al))
        log.append([qid,cnt,clean(ns or '')[:100]]); n+=1
    c.commit()
    print('修复题',n,'| 总替换',sum(x[1] for x in log))
    print('池',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    p=r'E:\jin\netclass\data\export\下标字面转Unicode_20261214.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','替换处数','题干(后100字)']); w.writerows(log)
    print('台账',p, len(log))
    for qid in (1739468,9872,524172):
        r=c.execute('select stem,analysis from questions where id=?',[qid]).fetchone()
        print(' q%d | %s'%(qid,(r[0] or '')[:130]))
