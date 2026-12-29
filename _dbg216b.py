# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st,rid=c.execute("select stem,resource_id from questions where id=?",[2169382]).fetchone()
for i,l in enumerate(st.split('\n')):
    print(i, repr(l[:200]), '|count',l.count('|'))
with app.app.test_request_context('/'):
    out=app.render_q(st,rid)
print()
print('table:', '<table' in out)
print(out[:600])
