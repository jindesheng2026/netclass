# -*- coding: utf-8 -*-
"""截一张带「压轴」标签的题卡，用于交付展示。"""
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
r = c.post('/practice/build', data={'grade': '初中', 'subject': '化学', 'layout': 'exam',
                                    'choice': '6', 'fill': '0', 'calc': '0', 'solve': '4',
                                    'ptype': 'whole', 'only_final': '1'}, follow_redirects=False)
did = int(r.headers['Location'].rstrip('/').split('/')[-1])
print('did', did)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto(B + "/login")
    pg.fill("input[name=username]", "web_t"); pg.fill("input[name=password]", "zhycsz59")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle")
    pg.goto(B + "/practice/draft/%d" % did); pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(500)
    # 第一张带「压轴」字样的题卡
    idx = pg.evaluate("""() => {
        const cards = [...document.querySelectorAll('.q-card')];
        return cards.findIndex(c => c.querySelector('.q-top') && c.querySelector('.q-top').innerText.includes('压轴'));
    }""")
    print('压轴题卡序号', idx)
    if idx >= 0:
        el = pg.query_selector_all('.q-card')[idx]
        el.screenshot(path=os.path.join(out, "_star_final_card.png"))
        print('题头:', el.query_selector('.q-top').inner_text().replace("\n", " ")[:90])
    b.close()
A.db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
print('done')
