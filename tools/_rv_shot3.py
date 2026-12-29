# -*- coding: utf-8 -*-
"""截图：补选项那条 / 空候选那条 / 下一批。"""
import os, sys
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A
from flask.sessions import SecureCookieSessionInterface
from playwright.sync_api import sync_playwright

val = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})
name = A.app.config.get('SESSION_COOKIE_NAME') or 'session'
OUT = r'E:\jin\netclass\data\export'
BASE = 'http://127.0.0.1:8000'

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1440, 'height': 1150})
    ctx.add_cookies([{'name': name, 'value': val, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()

    pg.goto(BASE + '/qc/review?code=R07', wait_until='domcontentloaded')
    pg.wait_for_timeout(14000)
    pg.screenshot(path=os.path.join(OUT, 'd24_r07_top.png'))

    def shot_card(qid, tag, extra=0):
        pg.evaluate("""(a) => { var c = document.getElementById('q' + a[0]);
            if (c) window.scrollTo(0, c.offsetTop - 90 + a[1]); }""", [str(qid), extra])
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(OUT, tag))

    shot_card(2089549, 'd24_r07_fill_%d.png' % 2089549, 380)
    shot_card(2089549, 'd24_r07_fill_btn.png', 700)
    shot_card(2089542, 'd24_r07_block_%d.png' % 2089542, 380)

    pg.goto(BASE + '/qc/review?code=R07&start=10', wait_until='domcontentloaded')
    pg.wait_for_timeout(12000)
    pg.screenshot(path=os.path.join(OUT, 'd24_r07_batch2.png'))
    b.close()
print('ok')
