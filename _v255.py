# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
IMG=re.compile(r'【IMG:[^】]*】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1724363,565,7472,7476):
        r=c.execute("select resource_id,stem from questions where id=?",[qid]).fetchone()
        rid,st=r
        with app.app.test_request_context('/'):
            out=app.render_q(st,rid)
        m=re.search(r'style="([^"]*)"',out)
        print(qid,'|',m.group(1) if m else out[:60])
print()
print('进程检查:')
