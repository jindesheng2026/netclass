# -*- coding: utf-8 -*-
"""截图单题渲染：python shot_q.py <qid> <out.png>"""
import sys, requests
from playwright.sync_api import sync_playwright

qid = sys.argv[1]
out = sys.argv[2]
BASE = 'http://127.0.0.1:8000'
s = requests.Session()
r = s.post(BASE + '/login', data={'username': 'web_t', 'password': 'zhycsz59'}, allow_redirects=True)
print('login', r.status_code)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-proxy-server', '--no-sandbox'])
    ctx = b.new_context(viewport={'width': 980, 'height': 1400}, device_scale_factor=2)
    for c in s.cookies:
        ctx.add_cookies([{'name': c.name, 'value': c.value, 'domain': '127.0.0.1', 'path': '/'}])
    pg = ctx.new_page()
    pg.goto('%s/q/%s' % (BASE, qid), wait_until='load', timeout=60000)
    pg.wait_for_timeout(1500)
    el = pg.evaluate_handle(
        "() => { const s = document.querySelector('.q-stem');"
        " return s ? (s.closest('.card') || s.parentElement) : null; }")
    node = el.as_element() if el else None
    if node:
        node.screenshot(path=out)
    else:
        pg.screenshot(path=out, full_page=True)
    print('->', out)
    b.close()
