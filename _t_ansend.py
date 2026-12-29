# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
import csv
csv.field_size_limit(1<<30)
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\解析末尾残缺_20261214.csv',encoding='utf-8-sig')))
ids=[int(r[0]) for r in rows[1:]]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1040438, 915585, 21798):
        r=c.execute("select q.id,q.resource_id,q.analysis,q.answer,q.analysis from questions q where id=?",[qid]).fetchone()
        with app.app.test_request_context('/'):
            h=app.render_q(r[2][-120:], r[1], opt=False)
        print('#%d rid%d 末120渲染:'%(r[0],r[1]))
        print('  ', str(h)[-400:].replace(chr(10),' '))
        print()
