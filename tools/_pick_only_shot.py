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
    pg.goto(B + "/practice/build?grade=初中&subject=化学"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    print("残留草稿条:", pg.query_selector_all("[data-draft-row]").__len__())
    pg.check("input[name=stars][value='4']")
    pg.check("input[name=stars][value='5']")
    pg.check("input[name=only_final]")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(out, "_star_pick.png"), full_page=True)
    b.close()
print("done")
