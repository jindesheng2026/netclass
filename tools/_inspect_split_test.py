# -*- coding: utf-8 -*-
"""端到端验证「题干里的 A–D 拆成选项」按钮"""
import sys, os
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import app as A
from flask.sessions import SecureCookieSessionInterface
s = SecureCookieSessionInterface().get_signing_serializer(A.app).dumps({'uid': 2, '_fresh': True})
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'data', 'export')
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
    ctx.add_cookies([{'name': 'session', 'value': s, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:8000/qc/inspect?rid=19098', wait_until='networkidle', timeout=60000)
    btn = pg.locator('button:has-text("题干里的 A–D 拆成选项")').first
    btn.click()
    pg.wait_for_timeout(600)
    f = pg.locator('form').first
    stem = f.locator('textarea[name=stem]').input_value()
    opts = [f.locator('input[name=opt_%s]' % c).input_value() for c in 'abcd']
    print('题干 ->', repr(stem[:80]))
    print('选项 ->', opts)
    print('提示 ->', pg.locator('span[id^=hint]').first.inner_text())
    pg.screenshot(path=os.path.join(OUT, 'd26_split.png'), clip={'x': 0, 'y': 240, 'width': 1440, 'height': 520})
    # 跨页：点「重新精确定位」
    pg.locator('button:has-text("重新精确定位")').first.click()
    pg.wait_for_timeout(1500)
    print('more 子图数 ->', pg.locator('div[id^=more] img').count())
    b.close()
