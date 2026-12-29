# -*- coding: utf-8 -*-
"""第2条核对截图：搜题列表 + 卷详情 灰色「待补答案」"""
import sys, os, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
BASE = "http://127.0.0.1:8000"
OUT = r"E:\jin\netclass\data\export"

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rid, name, qn, an = c.execute("""SELECT id,name,question_count,answer_count FROM resources
   WHERE parse_status='parsed' AND question_count BETWEEN 15 AND 40 AND answer_count>0
     AND answer_count < question_count*0.7 AND dup_of IS NULL AND COALESCE(internal_only,0)=0
   ORDER BY question_count DESC LIMIT 1""").fetchone()
print("示例卷", rid, name[:40], qn, an)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(BASE + "/login")
    pg.fill('input[name="username"]', "web_t")
    pg.fill('input[name="password"]', "zhycsz59")
    pg.click('button[type="submit"]')
    try:
        pg.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    if "/login" in pg.url:
        pg.goto(BASE + "/login")
        pg.fill('input[name="username"]', "web_t")
        pg.fill('input[name="password"]', "zhycsz59")
        pg.press('input[name="password"]', "Enter")
        try:
            pg.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
    print("登录后:", pg.url)
    pg.goto(BASE + "/search?kw=" + "光合作用")
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=os.path.join(OUT, "_gaps_search.png"), full_page=False)
    pg.goto(BASE + "/paper/%d" % rid)
    pg.wait_for_load_state("networkidle")
    pg.screenshot(path=os.path.join(OUT, "_gaps_paper.png"), full_page=False)
    b.close()
print("ok")
