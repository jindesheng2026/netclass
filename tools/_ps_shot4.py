# -*- coding: utf-8 -*-
import sys, re, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/practice/build?grade=初中&subject=数学")
    pg.wait_for_load_state("networkidle")
    print("build page:", pg.url)
    btn = pg.query_selector("form.form-grid button[type=submit]") or pg.query_selector("button.primary")
    print("btn", btn.inner_text() if btn else None)
    btn.click()
    pg.wait_for_load_state("networkidle")
    time.sleep(2)
    print("after:", pg.url)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_preview_spec.png")
    m = re.search(r'/practice/draft/(\d+)', pg.url)
    b.close()
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
if m:
    c.execute("delete from paper_drafts where id=?", (int(m.group(1)),)); c.commit()
    print("cleaned", m.group(1))
