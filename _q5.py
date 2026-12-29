# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
ids=(1729850,1258452,1927763,1893629,1716677)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in ids:
        r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.subject,r.grade,r.ext from questions q join resources r on r.id=q.resource_id where q.id=?",[qid]).fetchone()
        if not r: print(qid,'不存在'); continue
        print('='*70)
        print(qid,'rid',r[1],'seq',r[2],'qtype',r[3],'pick',r[9])
        print('卷:',r[10],'|',r[11],r[12],'| ext',r[13])
        print('STEM:',(r[4] or '')[:700].replace('\n','\\n'))
        print('OPT :',(r[5] or '')[:400].replace('\n','\\n'))
        print('ANS :',(r[6] or '')[:200].replace('\n','\\n'))
        print('ANL :',(r[7] or '')[:700].replace('\n','\\n'))
        print('IMG :',(r[8] or '')[:300])
