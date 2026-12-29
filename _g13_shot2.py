# -*- coding: utf-8 -*-
"""用 test_client 造 session cookie 再截图"""
import os
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
cookie_val = None
for h, v in c.cookie_jar if False else []:
    pass
resp = c.get('/teacher')
for k, v in c._cookies.items() if hasattr(c, '_cookies') else []:
    pass

# 直接从 flask 的 session interface 取签名 cookie
from flask import session
with app.app.test_request_context('/'):
    session['uid'] = 2
    sc = app.app.session_interface.get_signing_serializer(app.app)
    cookie_val = sc.dumps(dict(session))
print('cookie len', len(cookie_val))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1080, 'height': 1300})
    b2 = ctx.add_cookies([{'name': 'session', 'value': cookie_val, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for qid in (1700868, 1752126):
        pg.goto('http://127.0.0.1:8000/q/%d' % qid)
        pg.wait_for_timeout(500)
        out = r'E:\jin\netclass\data\export\_d440_shot_%d.png' % qid
        pg.screenshot(path=out)
        print('saved', out, pg.title())
    b.close()
