# -*- coding: utf-8 -*-
"""D211 验收截图：737454 卷详情（135 题）+ 资料库搜「答题卡」0 张 + 搜「答案」"""
import sys
from playwright.sync_api import sync_playwright
BASE = "http://127.0.0.1:8000"
OUT = r"E:\jin\netclass\data\export"

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 1100})
    pg.goto(BASE + "/login")
    pg.fill('input[name="username"]', "web_t")
    pg.fill('input[name="password"]', "zhycsz59")
    pg.click('button[type="submit"]')
    try:
        pg.wait_for_load_state("networkidle", timeout=20000)
    except Exception:
        pass
    if "/login" in pg.url:
        pg.fill('input[name="password"]', "zhycsz59")
        pg.keyboard.press("Enter")
        try:
            pg.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            pass
    pg.goto(BASE + "/paper/737454")
    try:
        pg.wait_for_load_state("networkidle", timeout=30000)
    except Exception:
        pass
    pg.screenshot(path=OUT + r"\_under_paper.png", full_page=False)
    pg.goto(BASE + "/library?q=答题卡")
    try:
        pg.wait_for_load_state("networkidle", timeout=20000)
    except Exception:
        pass
    pg.screenshot(path=OUT + r"\_under_lib.png", full_page=False)
    print("ok", pg.url)
    b.close()
