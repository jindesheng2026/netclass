# -*- coding: utf-8 -*-
"""出一张效果图：可疑题上的灰色「待复核」，点开后是报错小面板"""
import os, sys, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
import app as A
from playwright.sync_api import sync_playwright

DB = r'E:\jin\netclass\data\app.db'
EXP = r'E:\jin\netclass\data\export'
c = sqlite3.connect(DB)
tid = c.execute("SELECT id FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()[0]
qid = c.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag='stem_next_q' LIMIT 1").fetchone()[0]
rid = c.execute("SELECT resource_id FROM questions WHERE id=?", (qid,)).fetchone()[0]
c.close()

cl = A.app.test_client()
with cl.session_transaction() as s:
    s['uid'] = tid

# 卷面页：确认灰标也挂在题号旁
hp = cl.get('/paper/%d' % rid).data.decode('utf-8', 'ignore')
print('卷面页含灰标：', 'rq-tag' in hp)

hq = cl.get('/q/%d' % qid).data.decode('utf-8', 'ignore')
hq = hq.replace('<head>', '<head><base href="http://127.0.0.1:8000/">', 1)
fp = os.path.join(EXP, '_rq_demo.html')
open(fp, 'w', encoding='utf-8').write(hq)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1120, 'height': 900})
    pg.goto('file:///' + fp.replace('\\', '/'))
    pg.wait_for_timeout(1200)
    # 1) 灰标原样
    el = pg.query_selector('.rq-tag')
    box = el.bounding_box() if el else None
    print('灰标位置：', box)
    pg.screenshot(path=os.path.join(EXP, 'd22_rq_tag.png'),
                  clip={'x': 60, 'y': max(0, (box['y'] - 70)) if box else 60,
                        'width': 760, 'height': 200})
    # 2) 点开报错面板
    pg.evaluate("rqOpen(document.querySelector('.rq-tag'))")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(EXP, 'd22_rq_pop.png'))
    b.close()
print('出图完成')
