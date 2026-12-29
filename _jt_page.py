# -*- coding: utf-8 -*-
"""§155 六题 before/after 对照页 + 截图"""
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db
from markupsafe import Markup
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\export'
IDS = [1849690, 2168652, 2140743, 1844010, 1844403, 177130]
BAKS = ['_qjt_bak', '_qjtb_bak']

DOC = u"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
body{margin:0;padding:22px 26px;background:#f4f5f7;font-family:"Microsoft YaHei",sans-serif;font-size:14px;color:#222}
.wrap{width:900px}
h1{font-size:17px;margin:0 0 14px}
.card{background:#fff;border-radius:8px;padding:14px 16px;margin:0 0 14px;box-shadow:0 1px 3px rgba(0,0,0,.09)}
.hd{font-size:13px;color:#666;margin:0 0 8px;border-bottom:1px solid #eee;padding-bottom:6px}
.lbl{display:inline-block;font-size:12px;padding:1px 7px;border-radius:4px;margin-right:8px}
.b{background:#fdeaea;color:#b42318}
.a{background:#e8f5ec;color:#0f7b35}
.row{display:flex;gap:14px}
.col{flex:1;min-width:0}
.q{line-height:1.75;white-space:pre-wrap;word-break:break-word}
.meta{font-size:12px;color:#888;margin-top:6px}
.q-table{border-collapse:collapse;margin:6px 0}
.q-table td,.q-table th{border:1px solid #bbb;padding:2px 8px;font-size:13px}
</style></head><body><div class="wrap">__BODY__</div></body></html>"""

def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def card(qid):
    with app.app.test_request_context('/'):
        now = None
        before = None
        with db.db() as c:
            c.execute('PRAGMA busy_timeout=900000')
            r = c.execute('select id,resource_id,seq,stem,options,answer,analysis,images,pickable from questions where id=?', (qid,)).fetchone()
            cols = None
            for b in BAKS:
                try:
                    bb = c.execute('select * from %s where id=?' % b, (qid,)).fetchone()
                    if bb:
                        bc = [d[0] for d in c.execute('select * from %s limit 0' % b).description]
                        before = dict(zip(bc, bb))
                        break
                except Exception:
                    continue
            if r is None:
                return ''
            now = dict(zip(['id', 'resource_id', 'seq', 'stem', 'options', 'answer', 'analysis', 'images', 'pickable'], tuple(r)))

    body = []
    body.append(u'<div class="card"><div class="hd">#%d　seq%s　pickable: %s' % (
        qid, now.get('seq'), now.get('pickable')))

    def blk(d, tag):
        if not d:
            return u'<div class="col"><span class="lbl %s">%s</span><div class="q">（无备份）</div></div>' % (tag, u'修复前' if tag == 'b' else u'修复后')
        h = []
        h.append(u'<div class="col"><span class="lbl %s">%s</span>' % (tag, u'修复前' if tag == 'b' else u'修复后'))
        rid = d.get('resource_id')
        try:
            stem_html = app.render_q(d.get('stem') or '', rid, opt=False)
        except Exception:
            stem_html = esc(d.get('stem'))
        stem_html = Markup(str(stem_html))
        h.append(Markup(u'<div class="q">') + stem_html + Markup(u'</div>'))
        ops = d.get('options') or '[]'
        try:
            o = json.loads(ops)
        except Exception:
            o = []
        if o:
            h.append(u'<div class="meta">选项：</div><div class="q">')
            for i, x in enumerate(o):
                try:
                    xh = Markup(str(app.render_q(x, rid, opt=True)))
                except Exception:
                    xh = Markup(esc(x))
                h.append(Markup(u'<div>%s．' % 'ABCDEFG'[i]) + xh + Markup(u'</div>'))
            h.append(u'</div>')
        h.append(u'<div class="meta">答案：%s</div>' % esc((d.get('answer') or '')[:40]))
        h.append(u'<div class="meta">解析：%s</div>' % esc((d.get('analysis') or '').replace('\n', ' ')[:150]))
        h.append(u'</div>')
        return u''.join(h)

    body.append(u'<div class="row">' + blk(before, 'b') + blk(now, 'a') + u'</div>')
    body.append(u'</div>')
    return u''.join(body)

html = u'<h1>§155 解题思路混入题干 —— 六题修复前后</h1>' + u''.join(card(i) for i in IDS)
fn_html = os.path.join(OUT, '_jt_preview.html')
open(fn_html, 'w', encoding='utf-8').write(DOC.replace('__BODY__', html))
print('html', fn_html, os.path.getsize(fn_html))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 952, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + fn_html.replace('\\', '/'))
    pg.wait_for_timeout(1200)
    out = os.path.join(OUT, '解题思路混入题干_六题修复前后_20261214.png')
    pg.screenshot(path=out, full_page=True)
    print('png', out)
    import PIL.Image as I
    print('尺寸', I.open(out).size)
    b.close()
