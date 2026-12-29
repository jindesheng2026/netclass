# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db, app

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r = c.execute("select id,stem,options,analysis from questions where id=1784843").fetchone()
with app.app.test_request_context('/'):
    print('--- 题干渲染 ---')
    print(str(app.render_q(r[1], 737739, opt=False)))
    print('--- 选项渲染 ---')
    import json
    for i, o in enumerate(json.loads(r[2])):
        print('%s.png: %s' % ('ABCD'[i], str(app.render_q(o, 737739, opt=True))))
    print('--- 解析渲染 ---')
    print(str(app.render_q(r[3], 737739, opt=False)))
    for fn in ('p737739_053.png', 'p737739_055.png', 'p737739_056.png', 'p737739_057.png'):
        print(fn, 'px=', app._img_px(737739, fn), 'size=', app._img_size(737739, fn), 'ink=', app._img_ink(737739, fn))
