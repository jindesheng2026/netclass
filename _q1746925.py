# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('''select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
        r.name,r.subject,r.grade,r.path,q.pickable,q.has_answer
        from questions q join resources r on r.id=q.resource_id where q.id=?''',[1746925]).fetchone()
    cols='id resource seq qtype stem options answer analysis images name subject grade path pickable has_answer'.split()
    for k,v in zip(cols,r):
        print('【%s】'%k)
        print(v)
