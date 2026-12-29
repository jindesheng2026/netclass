# -*- coding: utf-8 -*-
import sys, os
from playwright.sync_api import sync_playwright

OUT = r"E:\jin\netclass\data\export"
URL = "file:///" + os.path.join(OUT, "_q44_preview.html").replace("\\", "/")
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 980, "height": 1400}, device_scale_factor=1.6)
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(2000)
    info = pg.evaluate("""() => Array.from(document.images).map(i => ({src: i.src.slice(-40), w: i.naturalWidth, h: i.naturalHeight}))""")
    print("图片加载情况:")
    for x in info:
        print("  ", x)
    b.close()
