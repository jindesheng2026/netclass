# -*- coding: utf-8 -*-
"""手机视口（iPhone 13 / 390x844）截图关键页面，用于检查移动端适配"""
import os
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\mobile'
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:8000'
PAGES = [
    ('login',   '/login'),
    ('home',    '/home'),
    ('library', '/library'),
    ('build',   '/practice/build'),
    ('drill',   '/drill?grade=初中&subject=数学'),
    ('history', '/history'),
    ('mistakes','/mistakes'),
]

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True)
    opts = dict(p.devices['iPhone 13'])
    opts['device_scale_factor'] = 1   # 截图体积控制，便于查看
    ctx = b.new_context(**opts)
    pg = ctx.new_page()
    pg.goto(BASE + '/login')
    pg.fill('input[name=username]', 'teacher')
    pg.fill('input[name=password]', 'teacher123')
    pg.click('button[type=submit]')
    pg.wait_for_load_state('networkidle')
    print('登录后 URL:', pg.url)
    for name, path in PAGES:
        pg.goto(BASE + path)
        pg.wait_for_load_state('networkidle')
        fp = os.path.join(OUT, name + '.png')
        pg.screenshot(path=fp, full_page=True)
        w = pg.evaluate('document.documentElement.scrollWidth')
        print('%-9s %s  滚动宽=%s  视口宽=%s' % (name, path, w, pg.viewport_size['width']))
    b.close()
print('done ->', OUT)
