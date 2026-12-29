# -*- coding: utf-8 -*-
r"""shot1112.py —— 截 /paper/1112 实际渲染图"""
from playwright.sync_api import sync_playwright
import os

OUT = r'E:\jin\netclass\data\export'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1180, 'height': 1500}, device_scale_factor=1.5)
    pg.goto('http://127.0.0.1:8000/login', wait_until='domcontentloaded')
    pg.fill('input[name="username"]', 'web_t')
    pg.fill('input[name="password"]', 'zhycsz59')
    pg.press('input[name="password"]', 'Enter')
    pg.wait_for_load_state('networkidle')
    print('登录后 URL:', pg.url)
    pg.goto('http://127.0.0.1:8000/paper/1112', wait_until='networkidle')
    pg.wait_for_timeout(1800)
    h = pg.evaluate('document.body.scrollHeight')
    print('页面高度:', h)
    # 分两段截，避免超长图糊
    pg.screenshot(path=os.path.join(OUT, '_paper1112_top.png'),
                  clip={'x': 0, 'y': 0, 'width': 1180, 'height': min(1500, h)})
    print('-> _paper1112_top.png')
    if h > 1500:
        pg.evaluate('window.scrollTo(0, 1150)')
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, '_paper1112_mid.png'),
                      clip={'x': 0, 'y': 0, 'width': 1180, 'height': min(1500, h - 1150)})
        print('-> _paper1112_mid.png')
    b.close()
