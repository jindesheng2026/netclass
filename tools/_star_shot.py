# -*- coding: utf-8 -*-
"""星级筛选的页面效果截图 + 预览页星级标签验证。"""
import sys, os, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8000"
out = r"E:\jin\netclass\data\export"

# 先用 test_client 造一张「只出压轴」的卷，拿 did
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845
r = c.post('/practice/build', data={'grade': '初中', 'subject': '化学', 'layout': 'exam',
                                    'choice': '10', 'fill': '0', 'calc': '0', 'solve': '4',
                                    'ptype': 'whole', 'only_final': '1'}, follow_redirects=False)
did = int(r.headers['Location'].rstrip('/').split('/')[-1])
print('压轴草稿 did =', did)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")

    pg.goto(B + "/practice/build?grade=初中&subject=化学"); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    # 勾上四星、五星、只出压轴，看选中态
    pg.check("input[name=stars][value='4']")
    pg.check("input[name=stars][value='5']")
    pg.check("input[name=only_final]")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(out, "_star_pick.png"), full_page=True)
    print('组卷页星级块文本:', pg.inner_text(".starwrap")[:120].replace("\n", " | "))

    pg.goto(B + "/practice/draft/%d" % did); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(out, "_star_preview.png"), full_page=True)
    badges = pg.eval_on_selector_all(".q-top", "els => els.slice(0,4).map(e => e.innerText.replace(/\\n/g,' '))")
    for t in badges:
        print('  ', t[:110])
    b.close()

A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
print('done')
