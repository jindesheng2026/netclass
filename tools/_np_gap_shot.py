# -*- coding: utf-8 -*-
"""截图：待补答案灰显（卷详情 + 搜题）"""
import sys, os, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = r"E:\jin\netclass\data\export"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rid = c.execute("""SELECT r.id FROM resources r JOIN questions q ON q.resource_id=r.id
  WHERE q.has_answer=0 AND r.parse_status='parsed' AND r.question_count>=8
  GROUP BY r.id HAVING SUM(q.has_answer)<2 LIMIT 1""").fetchone()[0]
kw = c.execute("""SELECT substr(stem,1,6) FROM questions WHERE has_answer=0 AND length(stem)>40
  AND qtype='solve' LIMIT 1""").fetchone()[0]
print("样本卷", rid, "搜题词", kw)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(BASE + "/login")
    pg.fill('input[name="username"]', "web_t")
    pg.fill('input[name="password"]', "zhycsz59")
    pg.click('button[type="submit"]')
    pg.wait_for_load_state("networkidle")
    pg.goto(BASE + "/paper/%d" % rid)
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=os.path.join(OUT, "_np_gap_paper.png"), full_page=False)
    el = pg.query_selector("xpath=//h2[contains(text(),'全部题号')]/ancestor::div[contains(@class,'card')][1]")
    if el:
        el.scroll_into_view_if_needed()
        el.screenshot(path=os.path.join(OUT, "_np_gap_ids.png"))
    pg.goto(BASE + "/library")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=os.path.join(OUT, "_np_gap_lib.png"), full_page=False)
    b.close()
print("ok")
