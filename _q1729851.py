# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
                          q.pickable,q.has_answer,r.name,r.subject,r.grade,r.path
                   from questions q join resources r on r.id=q.resource_id where q.id=?""",[1729851]).fetchone()
    for k,v in zip(['id','rid','seq','qtype','stem','options','answer','analysis','images','pick','hasans','name','subj','grade','path'],r):
        print('%-8s %r' % (k,v))
