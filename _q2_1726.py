# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1726313,2094747):
        r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.subject,r.grade,r.path,q.pickable,q.has_answer from questions q join resources r on r.id=q.resource_id where q.id=?",[qid]).fetchone()
        print('#'*30,'q%d'%r[0],'rid',r[1],'s',r[2],r[3],'pk',r[13],'has_ans',r[14])
        print('卷:',(r[9] or '')[:70],'|',r[10],r[11])
        print('path:',r[12])
        print('STEM:',r[4])
        print('OPTS:',r[5])
        print('ANS :',r[6])
        print('ANL :',r[7])
        print('IMG :',r[8])
        print()
