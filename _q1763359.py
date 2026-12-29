# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    qid=1763359
    r=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,
                          rs.name,rs.subject,rs.grade,rs.path
                   from questions q join resources rs on rs.id=q.resource_id where q.id=?""",[qid]).fetchone()
    print('rid=%s seq=%s qtype=%s pickable=%s grade=%s sub=%s'%(r[1],r[2],r[3],r[9],r[12],r[11]))
    print('卷:',r[10]); print('原卷:',r[13])
    print('--- stem ---'); print(r[4])
    print('--- options ---'); print(r[5])
    print('--- answer ---'); print(r[6])
    print('--- analysis ---'); print((r[7] or '')[:1500])
    print('--- images ---'); print(r[8])
