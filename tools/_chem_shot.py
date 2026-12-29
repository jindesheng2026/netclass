# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
OUT = r"E:\jin\netclass\data\export"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1600})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    # 组卷页（化学）
    pg.goto("http://127.0.0.1:8000/practice/build?grade=%E5%88%9D%E4%B8%AD&subject=%E5%8C%96%E5%AD%A6")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=OUT + r"\_chem_spec_build.png", full_page=True)
    # 草稿预览
    pg.goto("http://127.0.0.1:8000/practice/draft/689")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=OUT + r"\_chem_spec_preview.png", full_page=True)
    b.close()
print("ok")
