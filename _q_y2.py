# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1252404,1645628):
        r=c.execute('select q.resource_id,q.seq,r.path,r.ext from questions q join resources r on r.id=q.resource_id where q.id=?',[qid]).fetchone()
        print(qid,'rid',r[0],'seq',r[1],'ext',r[3]); print('  ',r[2])
