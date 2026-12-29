# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
OUT = r"E:\jin\netclass\data\export"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1500})
    pg.goto("http://127.0.0.1:8000/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto("http://127.0.0.1:8000/practice/build"); pg.wait_for_load_state("networkidle")
    print("默认科目:", pg.eval_on_selector("#subjectSel", "el=>el.value"), "结构:", pg.eval_on_selector("#layoutSel", "el=>el.value"))
    # 选化学，等自动刷新
    with pg.expect_navigation():
        pg.select_option("#subjectSel", "化学")
    pg.wait_for_load_state("networkidle")
    print("切换后科目:", pg.eval_on_selector("#subjectSel", "el=>el.value"))
    print("结构选项文本:", pg.eval_on_selector("#layoutSel", "el=>el.options[0].textContent"))
    print("解答题标题:", pg.eval_on_selector('.qhd[data-k=solve]', "el=>el.textContent"))
    print("底部提示:", pg.eval_on_selector('#sumHint', "el=>el.textContent"))
    pg.screenshot(path=OUT + r"\_chem_switch_build.png", full_page=True)
    b.close()
print("ok")
