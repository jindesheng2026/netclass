# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    q=tuple(c.execute('''select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable
        ,r.name,r.path,r.ext,r.grade,r.subject,r.stage
        from questions q join resources r on r.id=q.resource_id where q.id=?''',[1964052]).fetchone())
    cols='id resource seq qtype stem options answer analysis images pickable name path ext grade subject stage'.split()
    for k,v in zip(cols,q): print('【%s】%s'%(k,v))
