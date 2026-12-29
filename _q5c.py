# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1697080,1889656,1883521,1748233,1741822):
        rid,name,pth=c.execute("select rs.id,rs.name,rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=?",[qid]).fetchone()
        print('q%d rid%d %s'%(qid,rid,name))
for rid,fn in ((0,'p733566_207.png'),):
    pass
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rid=c.execute("select resource_id from questions where id=1697080").fetchone()[0]
    d=os.path.join(r'E:\jin\netclass\data\media',str(rid))
    for fn in ('p733566_207.png','p733566_208.png','p733566_209.png','p733566_210.png','p733566_201.png'):
        p=os.path.join(d,fn)
        print(fn, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '')
    rid2=c.execute("select resource_id from questions where id=1889656").fetchone()[0]
    d2=os.path.join(r'E:\jin\netclass\data\media',str(rid2))
    for fn in ('p734410_p56_1.png','p734410_p56_2.png','p734410_p56_3.png'):
        p=os.path.join(d2,fn)
        print(fn, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '')
    print(d); print(d2)
