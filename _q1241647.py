# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,
                          rs.name,rs.subject,rs.grade,rs.path
                   from questions q join resources rs on rs.id=q.resource_id where q.id=1241647""").fetchone()
    print('qid',r[0],'rid',r[1],'seq',r[2],'qtype',r[3],'pickable',r[9])
    print('卷:',r[10],'|',r[11],r[12])
    print('path:',r[13])
    print()
    print('STEM:'); print(r[4])
    print()
    print('OPTIONS:',r[5])
    print('ANSWER:',r[6])
    print()
    print('ANALYSIS:'); print(r[7])
    print()
    print('IMAGES:',r[8])
