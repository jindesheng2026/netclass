# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    r=c.execute("select stem from questions where id=1739468").fetchone()
with app.app.test_request_context('/'):
    h=app.render_q(r[0], 735437)
print('渲染片段:',h[:320])
print()
srcline=None
for i,s in enumerate(open(r'E:\jin\netclass\app.py',encoding='utf-8').read().split('\n'),1):
    if 'sub' in s and ('_' in s) and ('script' in s or 'sup' in s):
        print(i, s[:160])
