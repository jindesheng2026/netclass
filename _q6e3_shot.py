# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HTML = r"E:\jin\netclass\data\export\_q6e3_preview.html"
html = open(HTML, encoding="utf-8").read()
html = html.replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')
HTML2 = r"E:\jin\netclass\data\export\_q6e3_preview2.html"
open(HTML2, "w", encoding="utf-8").write(html)
OUT = r"E:\jin\netclass\data\export"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 940, "height": 1200}, device_scale_factor=1.6)
    pg.goto("file:///" + HTML2.replace("\\", "/"))
    pg.wait_for_timeout(1200)
    cards = pg.query_selector_all(".card")
    print("卡数:", len(cards))
    for i, c in enumerate(cards):
        fn = os.path.join(OUT, "_q6e3_card%d.png" % (i + 1))
        c.screenshot(path=fn)
        print("→", fn)
    b.close()
