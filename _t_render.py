# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with app.app.test_request_context('/'):
    print('RENDER opt:', app.render_q(u'x₁＝0，x₂＝﹣2', 16811, opt=True))
with db.db() as c:
    r=c.execute('select stem,options from questions where id=1255674').fetchone()
    print('DBOPT:', r[1])
