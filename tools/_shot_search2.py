# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1280,"height":920})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state()
    pg.goto("http://127.0.0.1:8000/search?kw=摩擦力&subject=物理&sub=作图")
    pg.wait_for_load_state(); pg.wait_for_timeout(600)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_search_phys2.png")
    pg.goto("http://127.0.0.1:8000/search?kw=欧姆定律&kind=choice")
    pg.wait_for_load_state(); pg.wait_for_timeout(600)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_search_ohm2.png")
    pg.goto("http://127.0.0.1:8000/search?kw=摩")
    pg.wait_for_load_state(); pg.wait_for_timeout(400)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_search_short2.png")
    pg.goto("http://127.0.0.1:8000/search?kw=不会有的词啊啊")
    pg.wait_for_load_state(); pg.wait_for_timeout(400)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_search_none.png")
    print("ok"); b.close()
