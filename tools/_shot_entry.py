# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1280,"height":800})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state()
    pg.goto("http://127.0.0.1:8000/teacher"); pg.wait_for_load_state(); pg.wait_for_timeout(500)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_search_entry.png")
    pg.fill("input[name=kw]","欧姆定律"); pg.click("form[action*='search'] button[type=submit]")
    pg.wait_for_load_state(); pg.wait_for_timeout(1200)
    print("url:", pg.url, "| 命中:", pg.locator("text=命中").first.inner_text() if pg.locator("text=命中").count() else "无")
    pg.screenshot(path=r"E:\jin\netclass\data\export\_search_from_teacher.png")
    b.close()
