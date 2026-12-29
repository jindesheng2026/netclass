# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/challenge?grade=初中&subject=数学"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(out, "_final_page.png"), full_page=True)
    print("压轴页:", pg.inner_text(".section-title")[:60].replace("\n", " "))
    opts = pg.eval_on_selector_all("select[name=topic] option", "els => els.slice(0,5).map(e=>e.textContent.trim())")
    for o in opts:
        print("   ", o)
    b.close()
print("done")
