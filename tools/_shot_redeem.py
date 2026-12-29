# -*- coding: utf-8 -*-
"""截 /redeem 卡密登录界面（1440×900，2 倍图，裁掉多余空白）"""
import os
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\export\卡密登录界面.png'
URL = 'http://127.0.0.1:8000/redeem'

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=2)
    pg.goto(URL, wait_until='networkidle', timeout=30000)
    pg.wait_for_timeout(600)
    card = pg.query_selector('.auth-card')
    if card:
        box = card.bounding_box()
        print('卡片区域', box)
        pad = 24
        pg.screenshot(path=OUT, clip={
            'x': max(0, box['x'] - pad), 'y': max(0, box['y'] - pad),
            'width': min(1440, box['width'] + pad * 2), 'height': min(900, box['height'] + pad * 2)})
    else:
        pg.screenshot(path=OUT)
    b.close()
from PIL import Image
im = Image.open(OUT)
print('保存', OUT, im.size, os.path.getsize(OUT) // 1024, 'KB')
