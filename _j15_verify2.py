# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import golden
import app
from flask import session
from playwright.sync_api import sync_playwright

with app.app.test_request_context('/'):
    session['uid'] = 2
    cookie = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1080, 'height': 520})
    ctx.add_cookies([{'name': 'session', 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:8000/q/714159')
    pg.wait_for_timeout(400)
    pg.screenshot(path=r'E:\jin\netclass\data\export\_d443_shot_714159.png')
    print('saved 714159')
    b.close()
golden.check_truth()
golden.check_base()
