# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import db, app

BASE = 'http://127.0.0.1:8000'
IDS = [2138581, 1843501]

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        after = {q: c.execute('select id,resource_id,stem,options,answer,analysis from questions where id=?', (q,)).fetchone() for q in IDS}
        before = {q: c.execute('select id,resource_id,stem,options,answer,analysis from _q2chart_bak where id=?', (q,)).fetchone() for q in IDS}

    def card(tag, r, tone):
        qid, rid, stem, options, ans, anl = r
        body = app.render_q(stem, rid, opt=False)
        return ('<div class="card %s"><div class="hd"><span class="tag">%s</span> #%d　rid %d　答案 %s</div>'
                '<div class="stem">%s</div></div>' % (tone, tag, qid, rid, ans, body))

    rows = ''
    for qid in IDS:
        rows += '<div class="pair">' + card('修复前', before[qid], 'bad') + card('修复后', after[qid], 'good') + '</div>'

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;padding:16px 20px;background:#f7f8fa;font-family:"Microsoft YaHei",sans-serif;font-size:16px;line-height:1.9;color:#222;width:860px}
h1{font-size:18px;margin:0 0 10px}
.pair{background:#fff;border-radius:8px;padding:10px 12px;margin-bottom:14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.card{margin:8px 0;padding:8px 12px;border-left:4px solid #ccc}
.card.bad{border-left-color:#e05;background:#fff7f7}
.card.good{border-left-color:#2a8;background:#f6fffb}
.hd{font-size:12px;color:#666;margin-bottom:4px}
.tag{display:inline-block;padding:1px 7px;border-radius:3px;color:#fff;margin-right:6px;font-size:12px}
.bad .tag{background:#e05}.good .tag{background:#2a8}
.stem{margin:2px 0}
table.q-table{border-collapse:collapse;margin:6px 0}
table.q-table th,table.q-table td{border:1px solid #999;padding:2px 10px;font-size:15px}
table.q-table th{background:#f0f2f5;font-weight:600}
img{vertical-align:middle}
</style></head><body><h1>「图表错误」两题 · 表格拍平修复前后（render_q 实测）</h1>__ROWS__</body></html>"""

out = r'E:\jin\netclass\data\export\_q2chart_preview.html'
with open(out, 'w', encoding='utf-8') as f:
    f.write(PAGE.replace('__ROWS__', rows))
print('written', out)

from playwright.sync_api import sync_playwright
png = r'E:\jin\netclass\data\export\图表错误_两题修复前后_20261214.png'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 920, 'height': 900}, device_scale_factor=1.45)
    pg.goto('file:///' + out.replace('\\', '/'))
    pg.wait_for_timeout(900)
    pg.screenshot(path=png, full_page=True)
    b.close()
print('screenshot', png, os.path.getsize(png))
