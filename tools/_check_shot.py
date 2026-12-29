# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
r = c.post('/practice/build', data={'grade': '初中', 'subject': '化学', 'layout': 'exam',
                                    'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4',
                                    'ptype': 'whole', 'mix': '721'}, follow_redirects=False)
did = int(r.headers['Location'].rstrip('/').split('/')[-1])

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 720})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/practice/draft/%d" % did); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(out, "_preview_check.png"))
    print("体检:", pg.inner_text(".card:nth-of-type(2)")[:260].replace("\n", " | "))
    b.close()
A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
print("done")
