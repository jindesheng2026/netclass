# -*- coding: utf-8 -*-
"""截图：R07 检查页里「补回选项」那条的修正块，证明补选项预览已上线。"""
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
    pg.wait_for_timeout(12000)
    pg.screenshot(path=os.path.join(OUT, 'd24_r07_top.png'))

    # 第 9 条 #2089542 是「补回选项」的题，直接滚到这个卡片
    el = pg.query_selector('#q2089542')
    if el:
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT, 'd24_r07_fillopts.png'))
    pg.screenshot(path=os.path.join(OUT, 'd24_r07_fillopts_full.png'), full_page=False)

    # 卡片下部的修正块
    pg.evaluate("""() => { var c = document.getElementById('q2089542');
        if (c) window.scrollTo(0, c.offsetTop + c.offsetHeight - 620); }""")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(OUT, 'd24_r07_fillopts_btn.png'))

    pg.goto(BASE + '/qc/review?code=R07&start=20', wait_until='domcontentloaded')
    pg.wait_for_timeout(9000)
    pg.screenshot(path=os.path.join(OUT, 'd24_r07_next.png'))
    b.close()
print('shots done')
