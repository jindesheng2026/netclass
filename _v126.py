# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select resource_id,stem,answer from questions where id=1262099").fetchone()
    rid,st,an=r
    with app.app.test_request_context('/'):
        out=app.render_q(st,rid)
    m=re.search(r'<table[^>]*>.*?</table>', out, re.S)
    print('--- #1262099 表格 HTML ---')
    print(m.group(0) if m else 'NO TABLE')
    print()
    print('--- #1262099 题干纯文本尾部 ---')
    print(st[-400:])
