# -*- coding: utf-8 -*-
import sys, re, collections, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
SUP=str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')
A=re.compile(r'×\s*10(\d{1,2})(?![\d.])')
UNIT=re.compile(r'×10\d+\s*(米|人|元|克|千米|吨|秒|分|小时|个|件|本|度)')
CALC=re.compile(r'直接写出得数|口算|用简便方法|递等式')
SCI=re.compile(r'科学(记|计)数法|有效数字|表示为|写成')
def fix(t):
    return A.sub(lambda m: '×10'+m.group(1).translate(SUP), t) if t else t
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_sci_bak'").fetchone()[0]:
        c.execute('create table _sci_bak as select * from questions where 0')
    rows=c.execute("select q.id,q.stem,q.options,q.answer,q.analysis,r.grade from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
    todo=[]
    for qid,st,op,an,al,gr in rows:
        txt=' '.join([st or '',op or '',an or ''])
        ms=A.findall(txt)
        if not ms: continue
        if any(x.startswith('0') for x in ms): continue
        if UNIT.search(txt): continue
        if CALC.search(st or '') and (gr or '').startswith(('三','四','五','六')): continue
        coefs=[float(x) for x in re.findall(r'(\d+(?:\.\d+)?)\s*×\s*10'+'\d',txt)]
        good=all(1<=x<10 for x in coefs) if coefs else False
        nopt=len(re.findall(r'×\s*10\d',op or ''))
        if not (good or SCI.search(st or '')): continue
        if not (len(ms)>=2 or SCI.search(st or '') or nopt>=2): continue
        todo.append((qid,st,op,an,al))
    print('待修题',len(todo))
    changed=0; rows_log=[]
    for qid,st,op,an,al in todo:
        ns,no,na,nl=fix(st),fix(op),fix(an),fix(al)
        if (ns,no,na,nl)==(st,op,an,al): continue
        c.execute('insert into _sci_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',[ns,no,na,nl,qid])
        changed+=1
        n=[len(A.findall(x or '')) for x in (st,op,an,al)]
        rows_log.append([qid,sum(n),(ns or '')[:110].replace('\n','⏎'),(no or '')[:150]])
    c.commit()
    print('实际改动题',changed,'| 替换处数',sum(r[1] for r in rows_log))
    p=r'E:\jin\netclass\data\export\科学记数法上标_修复_20261214.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','替换处数','题干(后)','选项(后)']); w.writerows(rows_log)
    print('台账',p,'行',len(rows_log))
    r2=c.execute('select options from questions where id=1886752').fetchone()[0]
    print('1886752 选项后:',r2)
