# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1886752,2091863):
        r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.subject,r.grade,r.path,r.parse_msg from questions q join resources r on r.id=q.resource_id where q.id=?",[qid]).fetchone()
        if not r: print(qid,'不存在'); continue
        print('='*70)
        print('qid',r[0],'rid',r[1],'seq',r[2],'type',r[3])
        print('卷',(r[9] or '')[:70],'|',r[10],r[11])
        print('path',r[12])
        print('stem:',r[4])
        print('opts:',r[5])
        print('ans:',r[6])
        print('anl:',(r[7] or '')[:300])
        print('imgs:',r[8])
