# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("""select q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,
                          rs.name,rs.grade,rs.path
                   from questions q join resources rs on rs.id=q.resource_id where q.id=2185047""").fetchone()
    print('seq',r[0],'qtype',r[1],'pickable',r[7])
    print('卷:',r[8],'|',r[9])
    print('path:',r[10])
    print()
    print('STEM:'); print(r[2])
    print()
    print('OPTIONS:',r[3])
    print('ANSWER:',repr(r[4]))
    print()
    print('ANALYSIS:'); print(r[5])
    print()
    print('IMAGES:',r[6])
