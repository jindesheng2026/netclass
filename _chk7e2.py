# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db
import _q7e_fix as F

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rid1 = c.execute('select resource_id from questions where id=1274362').fetchone()[0]
        rid2 = c.execute('select resource_id from questions where id=2127308').fetchone()[0]
        print('== 1274362 stem html ==')
        print(app.render_q(F.NEW[1274362]['stem'], rid1, opt=False))
        print('\n== 2127308 片段 html ==')
        h = app.render_q(F.NEW[2127308]['stem'], rid2, opt=False)
        i = h.find(u'①')
        print(h[i - 120:i + 200])
        print('\n== 单独测 ^(m) ==')
        print(app.render_q(u'2^(m)·2^(n)·2^(p)', rid2, opt=False))
        print(app.render_q(u'x^(2)+y^(3)', rid2, opt=False))
