# -*- coding: utf-8 -*-
"""修 render_q 返回 Markup 与普通 str 相加被转义的问题：一律用 list + ''.join"""
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

IDS = [1285118, 1293412, 1271458]
OUT = r'E:\jin\netclass\data\export\_code3_preview.html'

DOC = """<html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei";font-size:16px;line-height:1.9;background:#fff;margin:0;padding:14px 22px;width:900px}
h2{margin:22px 0 4px;font-size:17px}
.t{font-weight:600;color:#0b6;font-size:14px;margin-top:14px}
.box{border:1px solid #e3e5e8;border-radius:6px;padding:10px 14px;background:#fafbfc}
.small{color:#999;font-size:13px}
img{vertical-align:middle}
</style></head><body>__BODY__</body></html>"""

def S(x):
    return str(x)

def blk(title, stem, opt, ans, anl, rid):
    parts = []
    parts.append('<div class="t">%s</div><div class="box">' % title)
    parts.append(S(app.render_q(stem or '', rid, opt=False)))
    if opt and opt != '[]':
        parts.append('<div style="margin-top:8px">')
        try:
            for i, o in enumerate(json.loads(opt)):
                parts.append('<span style="display:inline-block;margin-right:16px">%s．%s</span>'
                             % ('ABCDEF'[i], S(app.render_q(o, rid, opt=True))))
        except Exception:
            parts.append(str(opt))
        parts.append('</div>')
    parts.append('<div style="margin-top:9px;color:#c33">答案：%s</div>' % (S(ans) if ans else '（空）'))
    if anl:
        parts.append('<div class="small" style="margin-top:7px;border-top:1px dashed #ddd;padding-top:6px">%s</div>'
                     % S(app.render_q(anl or '', rid)))
    parts.append('</div>')
    return ''.join(parts)

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        parts = []
        for qid in IDS:
            b = c.execute('select resource_id,seq,stem,options,answer,analysis from _qimg3_bak where id=?', (qid,)).fetchone()
            n = c.execute('select resource_id,seq,stem,options,answer,analysis from questions where id=?', (qid,)).fetchone()
            parts.append('<h2>#%d <span class="small" style="font-size:12px;color:#999">seq%s</span></h2>' % (qid, n[1]))
            parts.append(blk('修复前', b[2], b[3], b[4], b[5], b[0]))
            parts.append(blk('修复后', n[2], n[3], n[4], n[5], n[0]))
        body = ''.join(parts)
    body = body.replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(DOC.replace('__BODY__', body))
print('→', OUT)

from playwright.sync_api import sync_playwright
PNG = r'E:\jin\netclass\data\export\图和文字不匹配_三题修复前后_20261214.png'
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(700)
    pg.screenshot(path=PNG, full_page=True)
    br.close()
print('截图 →', PNG)
