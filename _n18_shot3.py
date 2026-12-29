# -*- coding: utf-8 -*-
import os
import re
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app
from flask import session
from playwright.sync_api import sync_playwright

QS = [(1777654, '_d447_shot_1777654.png'), (1777692, '_d447_shot_1777692.png')]
for qid, _ in QS:
    r = app.db.q1("select resource_id,stem from questions where id=?", (qid,))
    rid = r['resource_id']
    print('== %d rid=%d' % (qid, rid))
    for fn in re.findall(r'【IMG:([^】]+)】', r['stem']):
        nm = app._media_name(fn)
        print('  %-18s px=%s box=%s' % (nm, app._img_px(rid, nm), app._wmf_size(rid, nm)))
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

