# -*- coding: utf-8 -*-
"""截逐题对照检查台"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import app as A
from flask.sessions import SecureCookieSessionInterface
s = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'data', 'export')
PAGES = [('/qc/inspect?rid=19098', 'd26_inspect_btn.png'),
         ('/qc/inspect/rules', 'd26_rules.png')]
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1440, 'height': 1100})
    ctx.add_cookies([{'name': 'session', 'value': s, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for url, name in PAGES:
        pg.goto('http://127.0.0.1:8000' + url, wait_until='networkidle', timeout=60000)
        pg.wait_for_timeout(1200)
        fp = os.path.join(OUT, name)
        pg.screenshot(path=fp, full_page=False)
        print(name, os.path.getsize(fp))
    b.close()
