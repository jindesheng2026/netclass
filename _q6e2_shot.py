# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\export\_q6e2_preview.html'
BASE = r'E:\jin\netclass\data\export\解析错误6题_修复3_%d_20261214.png'

with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(700)
    cards = pg.query_selector_all('.card')
    print('卡片', len(cards))
    for i in range(0, 6, 3):
        grp = cards[i:i + 3]
        y0 = grp[0].bounding_box()['y'] - 8
        y1 = grp[-1].bounding_box()['y'] + grp[-1].bounding_box()['height'] + 8
        pg.screenshot(path=BASE % (i // 3 + 1), clip={'x': 0, 'y': y0, 'width': 928, 'height': y1 - y0}, full_page=True)
        print(BASE % (i // 3 + 1), int(y1 - y0))
    br.close()
