# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

OUT = r'E:\jin\netclass\data\export\_q7m_preview.html'
PNG = r'E:\jin\netclass\data\export\解析混为题干_三题_修复_20261214.png'

DOC = """<html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei";font-size:15px;line-height:1.9;background:#fff;margin:0;padding:12px 20px;width:880px}
.card{margin-bottom:14px;border:1px solid #e3e5e8;border-radius:7px;overflow:hidden}
.hd{background:#f7f8fa;padding:6px 12px;font-size:13px;color:#666}
.lbl{font-size:12px;color:#999;margin:8px 12px 0}
.before .v{background:#fff5f5;border-left:3px solid #f3b0b0;margin:2px 12px;padding:4px 9px;font-size:14px;line-height:1.8}
.after .v{background:#f3fbf5;border-left:3px solid #98d6a8;margin:2px 12px;padding:4px 9px;font-size:14px;line-height:1.8}
.opt{padding-left:18px}
.ans{color:#c33;margin-top:5px}
.ana{color:#666;font-size:13px;border-top:1px dashed #e0e0e0;margin-top:7px;padding-top:5px}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
.q-table{border-collapse:collapse}.q-table td{border:1px solid #bbb;padding:3px 8px}
</style></head><body>__BODY__</body></html>"""

parts = []
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')

        # 核对
        print('残留 选项含思路点拨:', c.execute("select count(*) from questions where pickable=1 and options like '%思路点拨%'").fetchone()[0])
        print('备份 _q7mc_bak:', c.execute('select count(*) from _q7mc_bak').fetchone()[0])
        print('备份 _q7mf_bak:', c.execute('select count(*) from _q7mf_bak').fetchone()[0])

        for i, qid in enumerate((1955499, 2116556, 1784928), 1):
            b = c.execute('select resource_id,seq,stem,options,answer,analysis from _q7mf_bak where id=?', (qid,)).fetchone()
            n = c.execute('select q.resource_id,q.seq,q.stem,q.options,q.answer,q.analysis,q.pickable,r.name from questions q join resources r on r.id=q.resource_id where q.id=?', (qid,)).fetchone()
            parts.append('<div class="card"><div class="hd">%d / 3 &nbsp; #%d &nbsp; seq%s &nbsp; %s</div>' % (i, qid, n[1], n[7][:36]))
            for tag, cls, row in ((u'修复前', 'before', b), (u'修复后' + ('' if n[6] else u'（出池）'), 'after', n)):
                rid = row[0]
                st = str(app.render_q(row[2] or '', rid, opt=False))
                try:
                    lst = json.loads(row[3] or '[]')
                except Exception:
                    lst = []
                op = ''
                if lst:
                    op = '<div class="opt">' + ''.join('<div>%s</div>' % str(app.render_q(x, rid, opt=True)) for x in lst) + '</div>'
                anl = str(app.render_q(row[5] or '', rid)) if row[5] else u'<span style="color:#bbb">（空）</span>'
                parts.append('<div class="%s"><div class="lbl">%s</div><div class="v">%s</div>%s'
                             '<div class="v ans">答案：%s</div><div class="v ana">%s</div></div>'
                             % (cls, tag, st, op, (row[4] or '').replace('\n', '；')[:80] or '（空）', anl))
            parts.append('</div>')
    body = ''.join(parts).replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(DOC.replace('__BODY__', body))

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(700)
    cards = pg.query_selector_all('.card')
    y0 = cards[0].bounding_box()['y'] - 8
    last = cards[-1].bounding_box()
    y1 = last['y'] + last['height'] + 8
    pg.screenshot(path=PNG, clip={'x': 0, 'y': y0, 'width': 928, 'height': y1 - y0}, full_page=True)
    br.close()
print('图 →', PNG)
