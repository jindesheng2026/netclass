# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/teacher"); pg.wait_for_load_state("networkidle")
    pg.screenshot(path=r"E:\jin\netclass\data\export\_sys_check_teacher.png")
    pg.goto("http://127.0.0.1:8000/history"); pg.wait_for_load_state("networkidle")
    pg.screenshot(path=r"E:\jin\netclass\data\export\_sys_check_history.png")
    b.close()
print("ok")
