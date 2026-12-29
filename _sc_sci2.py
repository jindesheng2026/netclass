# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
A=re.compile(r'(\d+(?:\.\d+)?)\s*×\s*10(\d{1,3})(?![\d.])')
UNIT=re.compile(r'×10\d+\s*(米|人|元|克|千米|吨|秒|分|小时|个|件|本|度)')
CALC=re.compile(r'直接写出得数|口算|用简便方法|递等式')
SCI=re.compile(r'科学(记|计)数法|有效数字|表示为|写成')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,r.grade,q.qtype from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
    tier=collections.Counter(); a1=[]; a2=[]; skipc=collections.Counter()
    for qid,rid,st,op,an,gr,qt in rows:
        txt=' '.join([st or '',op or '',an or ''])
        ms=A.findall(txt)
        if not ms: continue
        coefs=[float(x[0]) for x in ms]
        good=all(1<=x<10 for x in coefs)
        z=any(x[1].startswith('0') for x in ms)
        if UNIT.search(txt): skipc['单位']+=1; continue
        if CALC.search(st or '') and (gr or '').startswith(('三','四','五','六')): skipc['小学口算']+=1; continue
        if z: skipc['×10x0']+=1; continue
        if not good: skipc['系数不合规']+=1; continue
        nopt=len(re.findall(r'×\s*10\d',op or ''))
        if SCI.search(st or '') or nopt>=2: a1.append((qid,rid,st,op,ms))
        elif len(ms)>=2: a2.append((qid,rid,st,op,ms))
        tier['A1' if (SCI.search(st or '') or nopt>=2) else 'A2']+=1
    print('跳过',dict(skipc))
    print('A1 强证据(科学记数法字样 或 选项≥2处)',len(a1))
    print('A2 弱证据(题内≥2处但无字样)',len(a2))
    print('--- A1 抽样 5 ---')
    for qid,rid,st,op,ms in a1[:5]:
        print(' ',qid,ms,'|',(op or '')[:90],'|',(st or '')[:60].replace('\n','\\n'))
    print('--- A2 抽样 4 ---')
    for qid,rid,st,op,ms in a2[:4]:
        print(' ',qid,ms,'|',(st or '')[:90].replace('\n','\\n'))
