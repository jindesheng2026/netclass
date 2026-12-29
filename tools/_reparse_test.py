# -*- coding: utf-8 -*-
"""验「按原卷重解本题」：两个已知题能否重解成功、结果是否对、以及点按钮后表单是否被填"""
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
    for qid in (2089538, 2089547, 1198321):
        r = pg.request.get('http://127.0.0.1:8000/qc/inspect/reparse?qid=%d' % qid)
        try:
            d = r.json()
        except Exception:
            d = {'raw': r.text()[:80]}
        print('#%s -> %s' % (qid, r.status))
        print('  ok=%s score=%s why=%s' % (d.get('ok'), d.get('score'), d.get('why')))
        if d.get('ok'):
            print('  stem:', (d.get('stem') or '')[:56])
            print('  opts:', [x[:16] for x in (d.get('options') or [])])
            print('  ans:', d.get('answer'), '| ana:', (d.get('analysis') or '')[:30])
    # 界面点一次按钮，看填没填进去（2089538 本来就修好了，应提示"和库里一致"）
    pg.goto('http://127.0.0.1:8000/qc/inspect?rid=19098', wait_until='load', timeout=60000)
    pg.click('text=按原卷重解本题')
    pg.wait_for_timeout(4000)
    hint = pg.inner_text('#hint2089538')
    print('界面点按钮提示:', hint)
    pg.screenshot(path=os.path.join(ROOT, 'data', 'export', 'd27_reparse.png'), clip={'x': 150, 'y': 230, 'width': 1160, 'height': 320})
    b.close()
