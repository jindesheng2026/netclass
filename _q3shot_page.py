# -*- coding: utf-8 -*-
import sys, os, json, html
sys.path.insert(0, r'E:\jin\netclass')
import db, app

BASE = 'http://127.0.0.1:8000'

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        after = {}
        for qid in (2122268, 2103216, 2108527):
            r = c.execute('select id,resource_id,stem,options,answer,analysis from questions where id=?', (qid,)).fetchone()
            after[qid] = r
        before = {}
        for qid in (2122268, 2103216, 2108527):
            r = c.execute('select id,resource_id,stem,options,answer,analysis from _q3small_bak where id=?', (qid,)).fetchone()
            before[qid] = r

    def card(tag, r, tone):
        qid, rid, stem, options, ans, anl = r
        body = app.render_q(stem, rid, opt=False).replace('"/media/', '"%s/media/' % BASE)
        opts = json.loads(options or '[]')
        if opts:
            lis = ''
            for i, o in enumerate(opts):
                t = app.render_q(o, rid, opt=True).replace('"/media/', '"%s/media/' % BASE)
                lis += '<div class="opt"><b>%s．</b> %s</div>' % ('ABCD'[i], t)
        else:
            lis = '<div class="opt muted">（选项并入题干图片）</div>'
        anl_html = app.render_q(anl or '', rid, opt=False).replace('"/media/', '"%s/media/' % BASE)
        return ('<div class="card %s"><div class="hd"><span class="tag">%s</span> #%d　rid %d　答案 %s</div>'
                '<div class="stem">%s</div><div class="opts">%s</div>'
                '<div class="anl"><span class="lab">解析</span>%s</div></div>'
                % (tone, tag, qid, rid, ans, body, lis, anl_html))

    rows = ''
    for qid in (2122268, 2103216, 2108527):
        rows += '<div class="pair">'
        rows += card('修复前', before[qid], 'bad')
        rows += card('修复后', after[qid], 'good')
        rows += '</div>'

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<style>
body{margin:0;padding:18px 22px;background:#f7f8fa;font-family:"Microsoft YaHei",sans-serif;font-size:16px;line-height:1.9;color:#222;width:880px}
h1{font-size:19px;margin:0 0 12px}
.pair{display:block;margin-bottom:16px;background:#fff;border-radius:8px;padding:12px 14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.card{margin:8px 0;padding:10px 12px;border-left:4px solid #ccc}
.card.bad{border-left-color:#e05;background:#fff7f7}
.card.good{border-left-color:#2a8;background:#f6fffb}
.hd{font-size:12px;color:#666;margin-bottom:6px}
.tag{display:inline-block;padding:1px 7px;border-radius:3px;color:#fff;margin-right:6px;font-size:12px}
.bad .tag{background:#e05}.good .tag{background:#2a8}
.stem{margin:4px 0 8px}
.opts .opt{margin:2px 0 2px 6px}
.muted{color:#999;font-size:13px}
.anl{margin-top:8px;padding-top:6px;border-top:1px dashed #ddd;font-size:14px;color:#444}
.lab{color:#888;font-size:12px;margin-right:6px}
img{vertical-align:middle}
</style></head><body><h1>「图太小」三题 · 修复前后对照（render_q 实测）</h1>__ROWS__</body></html>"""

out = r'E:\jin\netclass\data\export\_q3small_preview.html'
with open(out, 'w', encoding='utf-8') as f:
    f.write(PAGE.replace('__ROWS__', rows))
print('written', out)

from playwright.sync_api import sync_playwright
png = r'E:\jin\netclass\data\export\图太小_三题修复前后_20261214.png'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 940, 'height': 900}, device_scale_factor=1.45)
    pg.goto('file:///' + out.replace('\\', '/'))
    pg.wait_for_timeout(1200)
    pg.screenshot(path=png, full_page=True)
    b.close()
print('screenshot', png, os.path.getsize(png))
