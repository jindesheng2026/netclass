# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
SUP=str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')
MINUS='⁻'
CAR=re.compile(r'\^(\d+)')
CARB=re.compile(r'\^\{(-?\d+)\}')
CARN=re.compile(r'\^-(\d+)(?!\d)')
def fix(t):
    if not t or '^' not in t: return t
    t=CARB.sub(lambda m: (MINUS if m.group(1).startswith('-') else '')+m.group(1).lstrip('-').translate(SUP), t)
    t=CARN.sub(lambda m: MINUS+m.group(1).translate(SUP), t)
    t=CAR.sub(lambda m: m.group(1).translate(SUP), t)
    return t
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_sup_bak'").fetchone()[0]:
        c.execute('create table _sup_bak as select * from questions where 0')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    log=[]; n=0; tot=0
    for qid,st,op,an,al in rows:
        if '^' not in ''.join([st or '',op or '',an or '',al or '']): continue
        ns,no,na,nl=fix(st),fix(op),fix(an),fix(al)
        if (ns,no,na,nl)==(st,op,an,al): continue
        c.execute('insert into _sup_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',[ns,no,na,nl,qid])
        k=sum(len(CAR.findall(x or ''))+len(CARB.findall(x or '')) for x in (st,op,an,al))
        tot+=k; n+=1
        log.append([qid,k,clean(ns or '')[:90]])
    c.commit()
    print('上标字面 修复题',n,'处约',tot)
    print('池',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    p=r'E:\jin\netclass\data\export\上标字面转Unicode_20261214.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','替换处数','题干(后90字)']); w.writerows(log)
    print('台账',p,len(log))
    for qid in (1739468,1268356,1746717,1763920):
        r=c.execute('select stem,analysis from questions where id=?',[qid]).fetchone()
        print(' q%d | %s'%(qid,(r[0] or '')[:110]))
        if qid==1739468: print('    解析:',(r[1] or '')[:90])
