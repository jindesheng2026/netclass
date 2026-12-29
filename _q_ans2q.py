# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1704564,1895523):
        r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.subject,r.grade,r.path,q.pickable from questions q join resources r on r.id=q.resource_id where q.id=?",[qid]).fetchone()
        if not r: print(qid,'不存在'); continue
        print('='*72)
        print('qid',r[0],'rid',r[1],'seq',r[2],'type',r[3],'pickable',r[13])
        print('卷',(r[9] or '')[:80],'|',r[10],r[11])
        print('path',r[12])
        print('STEM >>>',(r[4] or '')[:700])
        print('OPTS >>>',(r[5] or '')[:400])
        print('ANS >>>',(r[6] or '')[:200])
        print('ANL >>>',(r[7] or '')[:400])
        print('IMGS >>>',r[8][:300] if r[8] else r[8])
