# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright

HTML = r'E:\jin\netclass\data\export\_qchart_preview2.html'
PNG = r'E:\jin\netclass\data\export\图表错误_两题修复前后_20261214.png'

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1400, 'height': 1200}, device_scale_factor=1.45)
    pg.goto('file:///' + HTML.replace('\\', '/'))
    pg.wait_for_timeout(600)
    pg.screenshot(path=PNG, full_page=True)
    b.close()

from PIL import Image
im = Image.open(PNG)
print('尺寸', im.size, '字节', os.path.getsize(PNG))
