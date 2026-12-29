# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={'width':760,'height':480}, device_scale_factor=2)
    pg.goto(r'file:///E:/jin/netclass/data/export/_sub_preview.html')
    pg.wait_for_timeout(400)
    pg.screenshot(path=r'E:\jin\netclass\data\export\下标sub渲染_20261214.png')
    b.close()
print('shot ok')
