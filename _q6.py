# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
IDS=[1904776,1679135,2091865,1944856,2089566,1283123]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        r=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
                              q.pickable,q.has_answer,r.name,r.subject,r.grade
                       from questions q join resources r on r.id=q.resource_id where q.id=?""",[qid]).fetchone()
        print('='*70)
        print('%d | rid%d | seq%s | %s | %s' % (r[0],r[1],r[2],r[3],r[11][:46]))
        print('STEM:'); print(r[4])
        print('OPT:',(r[5] or '')[:400])
        print('ANS:',repr(r[6]))
        print('ANL:',(r[7] or '')[:500])
        print('IMG:',r[8])
