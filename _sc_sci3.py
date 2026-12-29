# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
A=re.compile(r'(\d+(?:\.\d+)?)\s*×\s*10(\d{1,3})(?![\d.])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.stem,q.options,q.answer,r.subject,r.grade from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
    three=[]; a2s=[]
    for qid,st,op,an,sj,gr in rows:
        txt=' '.join([st or '',op or '',an or ''])
        for m in A.findall(txt):
            if len(m[1])==3: three.append((qid,m))
    print('3位指数样本:')
    for qid,m in three[:8]: print('  ',qid,m)
    # A2 扩样 20
    print('--- A2 扩样 ---')
    cnt=0
    for qid,st,op,an,sj,gr in rows:
        txt=' '.join([st or '',op or '',an or ''])
        ms=A.findall(txt)
        if len(ms)<2: continue
        if not all(1<=float(x[0])<10 for x in ms): continue
        if any(x[1].startswith('0') for x in ms): continue
        if re.search(r'×10\d+\s*(米|人|元|克|千米|吨|秒|分|小时|个|件|本|度)',txt): continue
        if re.search(r'科学(记|计)数法|有效数字|表示为|写成',st or '') or len(re.findall(r'×\s*10\d',op or ''))>=2: continue
        print(' ',qid,sj,ms,'|',(st or '')[:110].replace('\n','\\n')); cnt+=1
        if cnt>=20: break
