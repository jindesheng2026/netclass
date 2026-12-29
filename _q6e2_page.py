# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [1946009, 1873596, 1850643, 2153349, 2133733, 2132140]
OUT = r'E:\jin\netclass\data\export\_q6e2_preview.html'
PNG = r'E:\jin\netclass\data\export\解析错误6题_修复3_20261214.png'

DOC = """<html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei";font-size:15px;line-height:1.9;background:#fff;margin:0;padding:12px 20px;width:880px}
.card{margin-bottom:16px;border:1px solid #e3e5e8;border-radius:7px;overflow:hidden}
.hd{background:#f7f8fa;padding:6px 12px;font-size:13px;color:#666}
.lbl{font-size:12px;color:#999;margin:8px 12px 0}
.before .v{background:#fff5f5;border-left:3px solid #f3b0b0;margin:2px 12px;padding:4px 9px;font-size:14px;line-height:1.8}
.after .v{background:#f3fbf5;border-left:3px solid #98d6a8;margin:2px 12px;padding:4px 9px;font-size:14px;line-height:1.8}
.opt{padding-left:20px}
.ans{color:#c33;margin-top:6px}
.ana{color:#666;font-size:13px;border-top:1px dashed #e0e0e0;margin-top:8px;padding-top:6px}
.q-table{border-collapse:collapse;margin:6px 0}.q-table td{border:1px solid #bbb;padding:3px 8px}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
</style></head><body>__BODY__</body></html>"""

parts = []
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for i, qid in enumerate(IDS, 1):
            b = c.execute('select resource_id,seq,stem,options,answer,analysis from _q6err4_bak where id=?', (qid,)).fetchone()
            n = c.execute('select resource_id,seq,stem,options,answer,analysis,name from questions q join resources r on r.id=q.resource_id where q.id=?', (qid,)).fetchone()
            parts.append('<div class="card"><div class="hd">%d / 6 &nbsp; #%d &nbsp; seq%s &nbsp; %s</div>'
                         % (i, qid, n[1], n[6][:38]))
            for tag, cls, row in ((u'修复前', 'before', b), (u'修复后', 'after', n)):
                rid = row[0]
                st = str(app.render_q(row[2] or '', rid, opt=False))
                ops = row[3] or '[]'
                try:
                    lst = json.loads(ops)
                except Exception:
                    lst = []
                op = ''
                if lst:
                    op = '<div class="opt">' + ''.join(
                        '<div>%s</div>' % str(app.render_q(x, rid, opt=True)) for x in lst) + '</div>'
                anl = str(app.render_q(row[5] or '', rid)) if row[5] else u'<span style="color:#bbb">（空）</span>'
                parts.append('<div class="%s"><div class="lbl">%s</div><div class="v">%s</div>%s'
                             '<div class="v ans">答案：%s</div>'
                             '<div class="v ana">%s</div></div>'
                             % (cls, tag, st, op, (row[4] or '').replace('\n', '；') or '（空）', anl))
            parts.append('</div>')
    body = ''.join(parts).replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')

    # 核对
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        ch = c.execute("select count(*) from _q6err4_bak a join questions q on q.id=a.id where q.stem!=a.stem or q.options!=a.options or q.analysis!=a.analysis or q.answer!=a.answer").fetchone()[0]
        print('字段有变的题:', ch)
        print('池量:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(DOC.replace('__BODY__', body))

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(700)
    pg.screenshot(path=PNG, full_page=True)
    br.close()
print('图 →', PNG)
