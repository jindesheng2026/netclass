# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
H = r"E:\jin\netclass\data\export\_q6e3_cmp.html"
html = open(H, encoding="utf-8").read().replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')
H2 = r"E:\jin\netclass\data\export\_q6e3_cmp2.html"
open(H2, "w", encoding="utf-8").write(html)
OUT = r"E:\jin\netclass\data\export"
GROUPS = [("解析错误六题_修复前后_1_20261214.png", 0, 4),
          ("解析错误六题_修复前后_2_20261214.png", 4, 12)]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 940, "height": 1200}, device_scale_factor=1.6)
    pg.goto("file:///" + H2.replace("\\", "/"))
    pg.wait_for_timeout(1500)
    cards = pg.query_selector_all(".card")
    print("卡数:", len(cards))
    for fn, s, e in GROUPS:
        box = []
        for i in range(s, e):
            bb = cards[i].bounding_box()
            box.append(bb)
        x0 = min(b["x"] for b in box); x1 = max(b["x"] + b["width"] for b in box)
        y0 = min(b["y"] for b in box); y1 = max(b["y"] + b["height"] for b in box)
        h = y1 - y0
        print(fn, "高度", int(h))
        # 分段截
        out = os.path.join(OUT, fn)
        part = 1
        y = y0
        while y < y1:
            chunk = min(3400, y1 - y)
            pg.screenshot(path=out if part == 1 else out.replace(".png", "_p%d.png" % part),
                          clip={"x": x0, "y": y, "width": x1 - x0, "height": chunk}, full_page=True)
            print("  →", out if part == 1 else out.replace(".png", "_p%d.png" % part), "y", int(y))
            y += chunk; part += 1
    b.close()
