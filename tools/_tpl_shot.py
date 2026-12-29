# -*- coding: utf-8 -*-
"""截图：我的卷型列表 + 底部保存按钮；点开一个卷型看预填。"""
import sys, os, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
A.db.execute("DELETE FROM paper_templates WHERE user_id=845")
mk = [
    {'grade': '初中', 'subject': '化学', 'layout': 'exam', 'choice': '10', 'fill': '0',
     'calc': '0', 'solve': '4', 'mix': '721', 'tpl_name': '初三化学 · 单元测 7:2:1'},
    {'grade': '初中', 'subject': '数学', 'layout': 'exam', 'choice': '8', 'fill': '4',
     'calc': '0', 'solve': '4', 'mix': '532', 'stars': ['4', '5'], 'tpl_name': '初三数学 · 拔高卷'},
]
for d in mk:
    c.post('/practice/template/save', data=d)
rows = A.db.qall('SELECT * FROM paper_templates WHERE user_id=845 ORDER BY id')
print('卷型数:', len(rows), [r['name'] for r in rows])

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/practice/build"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    top = pg.locator("div.card").first
    top.screenshot(path=os.path.join(out, "_tpl_list.png"))
    print('列表:', pg.inner_text("text=我的卷型（点一下").replace("\n", " ")[:120])
    print('按钮:', pg.locator("button:has-text('存成我的卷型')").count())
    pg.goto(B + "/practice/build?tpl=%d" % rows[1]['id']); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    pg.locator("div.card").first.screenshot(path=os.path.join(out, "_tpl_prefill.png"))
    print('预填 mixing:', pg.locator("input[name='mix'][value='532']").is_checked(),
          '| 星级45:', pg.locator("input[name='stars'][value='4']").is_checked(),
          pg.locator("input[name='stars'][value='5']").is_checked(),
          '| choice:', pg.locator("input[name='choice']").input_value())
    b.close()
print("done")
