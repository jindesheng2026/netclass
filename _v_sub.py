# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db, app
UNDL=re.compile(r'([A-Za-z])_([a-z])(?![a-z])')
UNDN=re.compile(r'([A-Za-z])_(\d{1,2})(?!\d)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    left=collections.Counter(); nq=0
    for qid,st,op,an,al in rows:
        f=False
        for txt in (st,op,an,al):
            for m in UNDL.finditer(txt or ''): left[m.group(0)]+=1; f=True
            for m in UNDN.finditer(txt or ''): left[m.group(0)]+=1; f=True
        if f: nq+=1
    print('仍含字面下标 题',nq,'形态',sum(left.values()))
    for k,v in left.most_common(10): print('  ',k,v)
    r=c.execute('select stem,analysis from questions where id=1739468').fetchone()
with app.app.test_request_context('/'):
    h=app.render_q(r[0],735437)
    print()
    print('1739468 渲染:',h[:240])
print()
print('1739468 解析渲染片段:')
with app.app.test_request_context('/'):
    print(app.render_q(r[1],735437)[:400])
