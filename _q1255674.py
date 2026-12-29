# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,r.name,r.subject,r.grade,r.path
                   from questions q join resources r on r.id=q.resource_id where q.id=1255674""").fetchone()
    print('%d rid%d seq%s %s | %s | %s/%s'%(r[0],r[1],r[2],r[3],r[9][:40],r[10],r[11]))
    print('PATH:',r[12])
    print('STEM:'); print(r[4])
    print('OPT:'); print(r[5])
    print('ANS:',repr(r[6]))
    print('ANL:'); print(r[7])
    print('IMG:',r[8])
with app.app.test_request_context('/'):
    print('HTML:'); print(app.render_q(r[4],r[1]))
