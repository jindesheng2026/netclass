# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
ids=[1646495,1724428,1724827,1724851,1747535,1747559,2118188,2118257]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in ids:
        r=c.execute('select q.resource_id,q.seq,r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=?',[qid]).fetchone()
        print(qid,'rid=%s seq=%s'%(r[0],r[1]))
        print('  ',r[2])
