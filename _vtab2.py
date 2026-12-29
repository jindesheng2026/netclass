# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1777822,1262099,1778954):
        r=c.execute("select resource_id,stem from questions where id=?",[qid]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(r[1],r[0])
        print('='*90); print('#%s'%qid)
        for m in re.finditer(r'<table[^>]*>.*?</table>', out, re.S):
            t=re.sub(r'<img[^>]*>','[图]',m.group(0))
            print(re.sub(r'</?tr>','\n',t)[:800])
        print('table 数:', len(re.findall(r'<table', out)))
