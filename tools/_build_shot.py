# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/practice/build?grade=九年级&subject=化学"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(600)
    # 默认态
    pg.screenshot(path=os.path.join(out, "_build_default.png"), full_page=True)
    print("默认截图 ok | 提示:", pg.inner_text("#sumHint")[:80])
    # 改数字
    pg.fill("input[name=choice]", "8"); pg.fill("input[name=solve]", "3")
    pg.dispatch_event("input[name=solve]", "input")
    pg.wait_for_timeout(300)
    print("自定义提示:", pg.inner_text("#sumHint")[:100])
    print("选择题标题:", pg.inner_text(".qhd[data-k=choice]"))
    ro = pg.eval_on_selector("input[name=choice]", "el => el.readOnly")
    print("choice readOnly =", ro)
    pg.screenshot(path=os.path.join(out, "_build_custom.png"), full_page=True)
    b.close()
print("done")
