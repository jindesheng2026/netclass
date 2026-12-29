# -*- coding: utf-8 -*-
"""残题救援演示：#2089543 库里题干是选项堆，重解能否救回；界面点按钮截图"""
import os, sys, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
os.environ['FLASK_ENV'] = 'production'
import app as A
from flask.sessions import SecureCookieSessionInterface
from playwright.sync_api import sync_playwright

cookie = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})
name = A.app.config.get('SESSION_COOKIE_NAME', 'session')

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1500, 'height': 1150})
    ctx.add_cookies([{'name': name, 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for qid in (2089543, 2089555, 2089553):
        r = pg.request.get('http://127.0.0.1:8000/qc/inspect/reparse?qid=%d' % qid)
        d = r.json()
        print('#%s ok=%s score=%s note=%s' % (qid, d.get('ok'), d.get('score'), d.get('note')))
        if d.get('ok'):
            print('   stem:', (d.get('stem') or '')[:60])
            print('   opts:', [x[:14] for x in (d.get('options') or [])])
    pg.goto('http://127.0.0.1:8000/qc/inspect?rid=19098&start=4', wait_until='load', timeout=60000)
    pg.click('[onclick="reparseOne(2089543)"]')
    pg.wait_for_timeout(6000)
    print('hint:', pg.inner_text('#hint2089543'))
    pg.screenshot(path=os.path.join(ROOT, 'data', 'export', 'd27_rescue.png'), clip={'x': 150, 'y': 230, 'width': 1160, 'height': 430})
    b.close()
