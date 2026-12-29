# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    r=c.execute("select stem,options,analysis from questions where id=1678587").fetchone()
with app.app.test_request_context('/'):
    h=app.render_q(r[2], 733102)
print('analysis 渲染长度',len(h))
print('缺图次数',h.count('缺图'))
print(h[:600])
