# -*- coding: utf-8 -*-
"""D441 验收：截图 + Golden + 基线"""
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import golden
from playwright.sync_api import sync_playwright
import app
from flask import session

with app.app.test_request_context('/'):
    session['uid'] = 2
    cookie = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1080, 'height': 1000})
    ctx.add_cookies([{'name': 'session', 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:8000/q/1919616')
    pg.wait_for_timeout(500)
    pg.click('text=答案与解析')
    pg.wait_for_timeout(400)
    out = r'E:\jin\netclass\data\export\_d441_shot_1919616.png'
    pg.screenshot(path=out)
    print('saved', out)
    b.close()

golden.check_truth()
golden.check_base()
