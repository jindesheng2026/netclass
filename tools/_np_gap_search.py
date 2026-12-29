# -*- coding: utf-8 -*-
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
    pg.goto(BASE + "/q?kw=季老的文字平")
    pg.wait_for_load_state("networkidle")
    print("待补答案标记数", pg.content().count("待补答案"))
    pg.screenshot(path=os.path.join(OUT, "_np_gap_search.png"), full_page=False)
    b.close()
