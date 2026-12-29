# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1050})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/practice/build?grade=初中&subject=化学"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    # 先勾星级+压轴，再点配比，验证互斥把星级清掉
    pg.check("input[name=stars][value='5']")
    pg.check("input[name=only_final]")
    pg.click("input[name=mix][value='721']")
    pg.wait_for_timeout(300)
    stars_on = pg.eval_on_selector_all("input[name=stars]", "els => els.filter(e=>e.checked).length")
    fin_on = pg.eval_on_selector("input[name=only_final]", "e => e.checked")
    print("点配比后 星级勾选=%d 压轴=%s" % (stars_on, fin_on))
    pg.screenshot(path=os.path.join(out, "_mix_pick.png"), full_page=True)
    # 反向：勾星级应把配比打回「不限」
    pg.check("input[name=stars][value='4']")
    pg.wait_for_timeout(200)
    mix_on = pg.eval_on_selector("input[name=mix]:checked", "e => e.value")
    print("点星级后 配比=%r" % mix_on)
    b.close()
print("done")
