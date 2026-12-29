# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/practice/build?grade=%E5%88%9D%E4%B8%AD&subject=%E6%95%B0%E5%AD%A6")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=r"E:\jin\netclass\data\export\_spec_2025_build.png", full_page=True)
    pg.goto("http://127.0.0.1:8000/practice/draft/677"); pg.wait_for_load_state("networkidle")
    pg.screenshot(path=r"E:\jin\netclass\data\export\_spec_2025_preview.png")
    b.close()
print("ok")
