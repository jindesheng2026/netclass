# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
out = r"E:\jin\netclass\data\export\_build_spec.png"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t")
    pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]")
    pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/practice/build?grade=初中&subject=数学")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=out, full_page=True)
    print("ok", out)
    b.close()
