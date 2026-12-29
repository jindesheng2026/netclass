# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
UNDL=re.compile(r'([A-Za-z])_([a-z])(?![a-z])')
BAD=re.compile(r'([A-Za-z])_\{([a-z])\}')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,options,answer,analysis from questions where pickable=1").fetchall()
    pats=collections.Counter(); n=0
    for qid,st,op,an,al in rows:
        for txt in (st,op,an,al):
            for m in UNDL.finditer(txt or ''): pats[m.group(0)]+=1
            for m in BAD.finditer(txt or ''): pats[m.group(1)+'_{'+m.group(2)+'}']+=1
    print('字母_小写字母 形态总数',sum(pats.values()))
    for k,v in pats.most_common(15): print('  ',k,v)
