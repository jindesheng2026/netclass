# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
P=re.compile(r'(sin|cos|tan)2\s*\n\s*(30|45|60|90)°')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1").fetchall()
    hit=[]
    for qid,st,an,al in rows:
        for m in P.finditer((st or '')+'\n'+(an or '')+'\n'+(al or '')): hit.append((qid,m.start())); break
    print('换行变体题数',len(set(h[0] for h in hit)))
    for qid in list(set(h[0] for h in hit))[:8]:
        r=c.execute('select analysis from questions where id=?',[qid]).fetchone()
        m=P.search(r[0] or '')
        print(' ',qid,'|',(r[0][max(0,m.start()-20):m.end()+15]).replace('\n','\\n') if m else '')
    # 同时看 sin2 后直接跟变量大写跨逆
