# -*- coding: utf-8 -*-
"""截图：讲义卷 734015 重解析后的卷详情页 + 单题预览。"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
os.chdir(ROOT)
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
OUT = os.path.join(ROOT, "data", "export")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t")
    pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]")
    pg.wait_for_load_state("networkidle")
    pg.goto(B + "/paper/734015")
    pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(600)
    txt = pg.inner_text("body")
    for line in txt.split("\n")[:18]:
        if line.strip():
            print("|", line.strip()[:90])
    pg.screenshot(path=os.path.join(OUT, "_ev_paper.png"), full_page=False)
    b.close()
print("截图 ->", os.path.join(OUT, "_ev_paper.png"))
