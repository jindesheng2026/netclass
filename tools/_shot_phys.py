# -*- coding: utf-8 -*-
import sys, re, sqlite3, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
S.post("http://127.0.0.1:8000/practice/build",
       data={"grade":"初中","subject":"物理","ptype":"whole","layout":"exam",
             "edition":"","term":"","unit":"1"})
r = S.get("http://127.0.0.1:8000/practice/build", params={"grade":"初中","subject":"物理"})
did = re.findall(r"/practice/draft/(\d+)", r.text)[0]
print("草稿", did)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 940})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/practice/build?grade=%E5%88%9D%E4%B8%AD&subject=%E7%89%A9%E7%90%86")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=r"E:\jin\netclass\data\export\_spec_phys_build.png", full_page=True)
    pg.goto("http://127.0.0.1:8000/practice/draft/%s" % did); pg.wait_for_load_state("networkidle")
    pg.locator("text=第 10 题").first.scroll_into_view_if_needed()
    pg.wait_for_timeout(600)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_spec_phys_preview.png")
    b.close()
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("delete from paper_drafts where id=?", (int(did),)); c.commit()
print("清理", did, "剩", c.execute("select id from paper_drafts").fetchall())
