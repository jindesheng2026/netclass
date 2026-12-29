# -*- coding: utf-8 -*-
"""专项训练页截图：默认态 / 勾五星+压轴 / 练型带出。"""
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
A.db.execute("DELETE FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")
c.post('/drill/template/save', data={'grade': '初中', 'subject': '化学', 'topic': '',
                                     'count': '20', 'stars': ['4', '5'],
                                     'tpl_name': '初三化学 · 四五星 20 题'})
c.post('/drill/template/save', data={'grade': '初中', 'subject': '数学', 'topic': '',
                                     'count': '10', 'only_final': '1',
                                     'tpl_name': '初三数学 · 压轴专练 10 题'})
tid = A.db.q1("SELECT id FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%' ORDER BY id LIMIT 1")['id']
print('练型:', [r['name'] for r in A.db.qall("SELECT name FROM paper_templates WHERE user_id=845 AND config LIKE '%\"drill\"%'")])

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/drill"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    pg.locator("div.card").first.screenshot(path=os.path.join(out, "_drill_page.png"))
    print('学段选项:', pg.locator("select[name=grade] option").first.inner_text())
    print('星级 chips:', pg.locator("input[name=stars]").count(), '| 压轴框:', pg.locator("input[name=only_final]").count())
    # 勾五星 + 压轴，验证互斥
    pg.check("input[name='stars'][value='5']")
    pg.check("input[name=only_final]")
    print('勾压轴后五星自动取消:', not pg.is_checked("input[name='stars'][value='5']"))
    pg.check("input[name='stars'][value='4']")
    print('勾星级后压轴自动取消:', not pg.is_checked("input[name=only_final]"))
    pg.check("input[name='only_final']")
    pg.locator("div.card").first.screenshot(path=os.path.join(out, "_drill_pick.png"))
    # 练型带出
    pg.goto(B + "/drill?tpl=%d" % tid); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    pg.locator("div.card").first.screenshot(path=os.path.join(out, "_drill_tpl.png"))
    print('带出: 四星=%s 五星=%s 20题=%s' % (
        pg.is_checked("input[name='stars'][value='4']"),
        pg.is_checked("input[name='stars'][value='5']"),
        pg.locator("select[name=count]").input_value()))
    b.close()
print('done')
