# -*- coding: utf-8 -*-
"""截质检总览与题目检查页首屏，确认入口与页面状态"""
import os, sys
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
    ctx = b.new_context(viewport={'width': 1440, 'height': 1100})
    ctx.add_cookies([{'name': name, 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for url, shot, tag in [
        ('http://127.0.0.1:8000/qc', 'd25_qc_home.png', '质检总览'),
        ('http://127.0.0.1:8000/qc/review?code=R01', 'd25_qc_review_r01.png', '检查页 R01'),
        ('http://127.0.0.1:8000/qc/review?code=R07', 'd25_qc_review_r07.png', '检查页 R07'),
    ]:
        r = pg.goto(url, wait_until='load', timeout=40000)
        pg.wait_for_timeout(700)
        print('%s -> %s' % (tag, r.status))
        pg.screenshot(path=os.path.join(ROOT, 'data', 'export', shot))
    b.close()
print('ok')
