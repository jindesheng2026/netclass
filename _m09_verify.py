# -*- coding: utf-8 -*-
import os
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import golden
import app
from flask import session
from playwright.sync_api import sync_playwright

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for q in (1680999, 1679229):
    s, a = c.execute("select stem,analysis from questions where id=?", (q,)).fetchone()
    print('=' * 60, q)
    print(s.replace('\n', ' ⏎ '))
    print('ANAL:', a.replace('\n', ' ⏎ '))
    break

with app.app.test_request_context('/'):
    session['uid'] = 2
    cookie = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1080, 'height': 900})
    ctx.add_cookies([{'name': 'session', 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for qid in (1680999,):
        pg.goto('http://127.0.0.1:8000/q/%d' % qid)
        pg.wait_for_timeout(500)
        out = r'E:\jin\netclass\data\export\_d446_shot_%d.png' % qid
        pg.screenshot(path=out, full_page=True)
        print('saved', out)
    b.close()
golden.check_truth()
golden.check_base()
print('池量', c.execute("select count(*) from questions where pickable=1").fetchone()[0])
