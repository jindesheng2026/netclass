import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1400,"height":1000})
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:8000/login"); pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycsz59"); pg.click("button[type=submit]")
    pg.wait_for_load_state(); pg.goto("http://127.0.0.1:8000/teacher"); pg.wait_for_timeout(500)
    print("统计卡:", [c.replace("\n"," ") for c in pg.locator(".stat").all_inner_texts()])
    card = pg.locator("div.card", has_text="题库建设").first
    card.screenshot(path=r"data\export\_build_card2.png")
    print("JS 错误:", errs)
    b.close()
