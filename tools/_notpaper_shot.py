# -*- coding: utf-8 -*-
"""截图：资料库不再出现答题卡 + 答题卡卷详情页提示"""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = r"E:\jin\netclass\data\export"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    pg.goto(BASE + "/login")
    pg.fill('input[name="username"]', "web_t")
    pg.fill('input[name="password"]', "zhycsz59")
    pg.click('button[type="submit"]')
    pg.wait_for_load_state("networkidle")
    pg.goto(BASE + "/library?q=答题卡")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=os.path.join(OUT, "_np_lib.png"), full_page=True)
    pg.goto(BASE + "/paper/1930")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=os.path.join(OUT, "_np_paper.png"), full_page=False)
    b.close()
print("ok")
