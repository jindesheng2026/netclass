# -*- coding: utf-8 -*-
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
os.environ['FLASK_ENV'] = 'production'
import app as A
from flask.sessions import SecureCookieSessionInterface
from playwright.sync_api import sync_playwright

ck = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={'width': 1500, 'height': 1150})
    c.add_cookies([{'name': 'session', 'value': ck, 'domain': '127.0.0.1', 'path': '/'}])
    pg = c.new_page()
    pg.goto('http://127.0.0.1:8000/qc/inspect?rid=44505&start=8', wait_until='load', timeout=60000)
    ids = pg.eval_on_selector_all('[id^=ansq]', 'els=>els.map(e=>e.id)')
    print('这屏的题:', ids)
    qid = int(ids[0].replace('ansq', ''))
    pg.click('[onclick="findAns(%d)"]' % qid, timeout=10000)
    pg.wait_for_timeout(6000)
    print('提示:', pg.inner_text('#ansq%d' % qid))
    pg.screenshot(path=os.path.join(ROOT, 'data', 'export', 'd28_findans.png'), clip={'x': 150, 'y': 250, 'width': 740, 'height': 520})
    b.close()
