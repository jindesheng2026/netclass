# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
hp=r'E:\jin\netclass\data\export\_tbl1964052.html'
out=r'E:\jin\netclass\data\export\图表解析_1964052_20261214.png'
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={'width':1500,'height':760},device_scale_factor=2)
    pg.goto('file:///'+hp.replace('\\','/'))
    pg.wait_for_timeout(500)
    pg.screenshot(path=out,full_page=True)
    b.close()
from PIL import Image
print(Image.open(out).size)
