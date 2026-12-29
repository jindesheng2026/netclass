# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
SUP=re.compile(r'\^(\d|-\d)')
SUPB=re.compile(r'\^\{(\d|-?\d)\}')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    pats=collections.Counter(); nq=0
    for qid,st,op,an,al in rows:
        f=False
        for txt in (st,op,an,al):
            for m in SUP.finditer(txt or ''): pats['^'+m.group(1)]+=1; f=True
            for m in SUPB.finditer(txt or ''): pats['^{'+m.group(1)+'}']+=1; f=True
        if f: nq+=1
    print('^ 字面上标 命中题',nq,'形态',sum(pats.values()))
    for k,v in pats.most_common(12): print('  ',k,v)
