# -*- coding: utf-8 -*-
"""截图：用老师会话直接进 /qc 与 /qc/review（绕登录页，避免密码/验证码干扰）。"""
import os, sys
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
import app as A
from flask.sessions import SecureCookieSessionInterface
from playwright.sync_api import sync_playwright

si = SecureCookieSessionInterface()
ser = si.get_signing_serializer(A.app)
val = ser.dumps({'uid': 2, '_fresh': True})
name = A.app.config.get('SESSION_COOKIE_NAME') or 'session'
print('cookie', name, len(val))

OUT = r'E:\jin\netclass\data\export'
BASE = 'http://127.0.0.1:8000'

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1440, 'height': 1100})
    ctx.add_cookies([{'name': name, 'value': val, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()

    pg.goto(BASE + '/qc', wait_until='domcontentloaded')
    print('qc url', pg.url)
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'd23_qc_entry.png'))

    for code in ('R07', 'R02'):
        pg.goto(BASE + '/qc/review?code=' + code, wait_until='domcontentloaded')
        pg.wait_for_timeout(10000)
        pg.screenshot(path=os.path.join(OUT, 'd23_rq_%s.png' % code.lower()))
        pg.evaluate("window.scrollTo(0, 820)")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(OUT, 'd23_rq_%s_b.png' % code.lower()))
        print(code, 'ok', pg.title())
    b.close()
