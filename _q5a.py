# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
Q=[1883521,1748233,1697080,1741822,1889656]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in Q:
        r=c.execute("""select q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,
                              rs.name,rs.subject,rs.grade,rs.path
                       from questions q join resources rs on rs.id=q.resource_id where q.id=?""",[qid]).fetchone()
        if not r: print('q%d 不存在'%qid); continue
        print('='*24,'q%d  seq=%s  %s  pickable=%s'%(qid,r[0],r[1],r[6]))
        print('卷:',r[7],'|',r[8],r[9])
        print('STEM:',(r[2] or '').replace('\n','|'))
        print('OPT :',(r[3] or '')[:300])
        print('ANS :',r[4])
        print('ANL :',(r[5] or '').replace('\n','|')[:600])
        print()
