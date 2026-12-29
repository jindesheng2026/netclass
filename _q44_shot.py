# -*- coding: utf-8 -*-
import sys, os
from playwright.sync_api import sync_playwright

OUT = r"E:\jin\netclass\data\export"
URL = "file:///" + os.path.join(OUT, "_q44_preview.html").replace("\\", "/")
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 980, "height": 1200}, device_scale_factor=1.6)
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1200)
    cards = pg.query_selector_all(".card")
    print("卡片数:", len(cards))
    outs = []
    for i, c in enumerate(cards[:3]):
        f = os.path.join(OUT, "_q44_card%d.png" % (i + 1))
        c.screenshot(path=f)
        outs.append(f)
        print(f, c.bounding_box())
    b.close()

# 合并
from PIL import Image
ims = [Image.open(f) for f in outs]
W = max(i.width for i in ims)
H = sum(i.height for i in ims) + 14 * (len(ims) - 1)
cv = Image.new("RGB", (W, H), "white")
y = 0
for im in ims:
    cv.paste(im, (0, y)); y += im.height + 14
f = os.path.join(OUT, "选项图堆题干_重排前后_20261214.png")
cv.save(f)
print("合并:", f, cv.size)
