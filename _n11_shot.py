# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app
from flask import session
from playwright.sync_api import sync_playwright

QS = [(1696682, '_d447_shot_1696682.png'), (1258189, '_d447_shot_1258189.png'),
      (2180985, '_d447_shot_2180985.png'), (1707820, '_d447_shot_1707820.png')]
with app.app.test_request_context('/'):
    session['uid'] = 2
    cookie = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1080, 'height': 900})
    ctx.add_cookies([{'name': 'session', 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for qid, name in QS:
        pg.goto('http://127.0.0.1:8000/q/%d' % qid)
        pg.wait_for_timeout(500)
        pg.screenshot(path=r'E:\jin\netclass\data\export\%s' % name, full_page=True)
        print('saved', name)
    b.close()
