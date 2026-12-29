# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

QID = 2246981
OUT = r'E:\jin\netclass\data\export\_qimg_preview.html'
PNG = r'E:\jin\netclass\data\export\图片丢失_2246981_修复_20261214.png'

DOC = """<html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei";font-size:15px;line-height:1.9;background:#fff;margin:0;padding:12px 20px;width:880px}
.card{margin-bottom:12px;border:1px solid #e3e5e8;border-radius:7px;overflow:hidden}
.hd{background:#f7f8fa;padding:6px 12px;font-size:13px;color:#666}
.bt{font-size:12px;margin:8px 12px 0;padding:5px 9px;border-left:3px solid #ccc;background:#fafafa}
.bt b{color:#c33}.btx{font-size:12px;font-weight:600;color:#777;margin:6px 12px 0}
.before .v{background:#fff5f5;border-left:3px solid #f3b0b0;margin:2px 12px;padding:6px 9px}
.after .v{background:#f3fbf5;border-left:3px solid #98d6a8;margin:2px 12px;padding:6px 9px}
.ans{color:#c33;margin-top:4px;font-size:13px}
.ana{color:#666;font-size:13px;border-top:1px dashed #e0e0e0;margin-top:7px;padding-top:5px}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
.q-table{border-collapse:collapse}.q-table td{border:1px solid #bbb;padding:3px 8px}
</style></head><body>__BODY__</body></html>"""

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        b = c.execute('select resource_id,seq,stem,answer,analysis from _qimg15_bak where id=?', (QID,)).fetchone()
        n = c.execute('select q.resource_id,q.seq,q.stem,q.answer,q.analysis,r.name from questions q join resources r on r.id=q.resource_id where q.id=?', (QID,)).fetchone()
        parts = ['<div class="card"><div class="hd">#%d &nbsp; seq%s &nbsp; %s</div>' % (QID, n[1], n[5][:42])]
        for tag, cls, row in ((u'修复前', 'before', b), (u'修复后', 'after', n)):
            rid = row[0]
            st = str(app.render_q(row[2] or '', rid, opt=False))
            anl = str(app.render_q(row[4] or '', rid)) if row[4] else u'<span style="color:#bbb">（空）</span>'
            parts.append('<div class="%s"><div class="btx">%s</div><div class="v">%s'
                         '<div class="ans">答案：%s</div><div class="ana">%s</div></div></div>'
                         % (cls, tag, st, (row[3] or '').replace('\n', '；') or '（空）', anl))
        parts.append('</div>')
        body = ''.join(parts).replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')
        print('images:', c.execute('select images,has_answer from questions where id=?', (QID,)).fetchone()[0])
        print('池量:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(DOC.replace('__BODY__', body))

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(700)
    c0 = pg.query_selector('.card')
    bb = c0.bounding_box()
    pg.screenshot(path=PNG, clip={'x': 0, 'y': bb['y'] - 8, 'width': 928, 'height': bb['height'] + 16}, full_page=True)
    br.close()
print('图 →', PNG)
