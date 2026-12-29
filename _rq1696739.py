# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    r=c.execute('select stem from questions where id=1696739').fetchone()
with app.app.test_request_context('/'):
    out=app.render_q(r[0],733551)
print(out)
print('--- 图属性 ---')
print('wmf size',app._img_size(733551,'p733551_005.png'),'px',app._img_px(733551,'p733551_005.png'),'kind',app._img_kind(733551,'p733551_005.png'))
print('ink',app._img_ink(733551,'p733551_005.png'))
print('formula?',app._wmf_is_formula(733551,'p733551_005.png'))
