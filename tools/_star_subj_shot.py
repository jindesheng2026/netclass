# -*- coding: utf-8 -*-
"""非数理化不参与星级：组卷页/专项页/预览页/压轴页 截图"""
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
r = c.post('/practice/build', data={'grade': '初中', 'subject': '语文', 'layout': 'exam',
                                   'ptype': 'whole', 'choice': '5', 'fill': '2',
                                   'calc': '0', 'solve': '3', 'stars': ['5'], 'only_final': '1'},
           follow_redirects=False)
did = int(r.headers['Location'].rstrip('/').split('/')[-1])
print('语文草稿 did =', did)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")

    pg.goto(B + "/practice/build?grade=初中&subject=语文"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(out, "_subj_build_cn.png"), full_page=True)
    print('组卷页语文:', pg.inner_text(".starwrap")[:150].replace("\n", " | "))

    pg.goto(B + "/practice/build?grade=初中&subject=数学"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    print('组卷页数学仍有星级块:', pg.query_selector("input[name=stars][value='5']") is not None)

    pg.goto(B + "/drill?grade=初中&subject=语文"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(out, "_subj_drill_cn.png"), full_page=True)

    pg.goto(B + "/challenge?grade=初中&subject=语文"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(out, "_subj_chal_cn.png"), full_page=True)

    pg.goto(B + "/practice/draft/%d" % did); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(out, "_subj_prev_cn.png"), full_page=True)
    tops = pg.eval_on_selector_all(".q-top", "els => els.slice(0,3).map(e => e.innerText.replace(/\\n/g,' '))")
    for t in tops:
        print('  题头:', t[:100])
    b.close()

A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
print('done')
