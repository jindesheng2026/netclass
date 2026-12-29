import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1360,"height":860})
    pg.goto("http://127.0.0.1:8000/login"); pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59"); pg.click("button[type=submit]")
    pg.wait_for_load_state(); pg.goto("http://127.0.0.1:8000/teacher"); pg.wait_for_timeout(400)
    cards = pg.locator(".stat").all_inner_texts()
    print("统计卡：")
    for c in cards: print("   ", c.replace("\n"," "))
    pg.screenshot(path=r"data\export\_teacher_stats.png", clip={"x":0,"y":60,"width":1360,"height":420})
    b.close()
c = sqlite3.connect(r"data\app.db")
print("库里无答案题:", c.execute("select count(*) from questions where coalesce(has_answer,0)=0").fetchone()[0])
