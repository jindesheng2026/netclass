# -*- coding: utf-8 -*-
"""D437 step13: 页面级验证 /q/1736492"""
import os
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

c = web.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
r = c.get('/q/1736492')
body = r.get_data(as_text=True)
print('HTTP', r.status_code, len(body))
print('含 360px:', 'width:360px' in body)
print('含旧 1.5em:', 'max-height:1.5em' in body)
for u in ('/teacher', '/qc', '/qc/review?code=R01'):
    rr = c.get(u)
    print(u, rr.status_code)
