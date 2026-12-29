# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
B=re.compile(r'([a-zA-Z])([23])(?![0-9])([a-zA-Z])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.stem,q.options,q.answer from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
    hit=[]
    for qid,st,op,an in rows:
        txt=' '.join([st or '',op or '',an or ''])
        ms=B.findall(txt)
        if not ms: continue
        if not any(re.search(r'(?<![a-zA-Z])%s(?![0-9a-zA-Z])'%re.escape(a),txt) for a,b,cc in ms): continue
        hit.append((qid,st,op,an,ms))
    print('候选',len(hit))
    for qid,st,op,an,ms in hit[:14]:
        print(' ',qid,'|',ms,'|',(st or '')[:130].replace('\n','\\n'))
