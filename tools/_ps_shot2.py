# -*- coding: utf-8 -*-
import sys, re, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/practice/build?grade=初中&subject=数学")
    pg.wait_for_load_state("networkidle")
    pg.click("button[type=submit]")
    pg.wait_for_load_state("networkidle")
    print("url", pg.url)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_preview_spec.png", full_page=True)
    did = int(re.search(r'/practice/draft/(\d+)', pg.url).group(1))
    b.close()
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("delete from paper_drafts where id=?", (did,)); c.commit()
print("cleaned draft", did)
