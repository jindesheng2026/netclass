# -*- coding: utf-8 -*-
"""验答案卷：44505 的候选排序；19098 的题改用同源副本 11701 取答案"""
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
    ctx = b.new_context(viewport={'width': 1500, 'height': 1150})
    ctx.add_cookies([{'name': name, 'value': cookie, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    for qid in (25, 42):
        d = pg.request.get('http://127.0.0.1:8000/qc/inspect/keysheets?qid=%d' % qid).json()
        print('#%s ok=%s why=%s' % (qid, d.get('ok'), d.get('why')))
        for s in (d.get('list') or [])[:3]:
            print('   ', s['rid'], s['name'][:44], '|', s['why'])
    for qid, sheet in ((2089538, 11701), (2089547, 11701), (2089543, 11701)):
        d = pg.request.get('http://127.0.0.1:8000/qc/inspect/findans?qid=%d&sheet=%d' % (qid, sheet)).json()
        print('#%s ← 11701:' % qid, d)
    # 界面按钮
    pg.goto('http://127.0.0.1:8000/qc/inspect?rid=44505&start=0', wait_until='load', timeout=60000)
    try:
        pg.click('[onclick="findAns(25)"]', timeout=8000)
        pg.wait_for_timeout(5000)
        print('界面提示:', pg.inner_text('#ansq25'))
        pg.screenshot(path=os.path.join(ROOT, 'data', 'export', 'd28_findans.png'), clip={'x': 150, 'y': 250, 'width': 720, 'height': 400})
    except Exception as e:
        print('界面点不到（这屏没有 #25）:', str(e)[:60])
    b.close()
