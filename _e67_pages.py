# -*- coding: utf-8 -*-
"""D436 页面回归：/teacher /qc /qc/review"""
import os
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

c = web.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
for u in ('/teacher', '/qc', '/qc/review?code=R01'):
    r = c.get(u)
    body = r.get_data(as_text=True)
    print(u, r.status_code, len(body))
    for kw in (u'664', u'在池'):
        if kw in body:
            print('   含 %s' % kw)
            break
