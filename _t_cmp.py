# -*- coding: utf-8 -*-
import sys, os, re, sqlite3, html as H
sys.path.insert(0, r'E:\jin\netclass')
import app as A

IMG = re.compile(u'【IMG:([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

CASES = [(9699, 58375), (12570, 59627), (12573, 59627)]
stems = {}
for qid, rid in CASES:
    r = conn.execute('select stem from questions where id=?', (qid,)).fetchone()
    stems[qid] = r[0] if r else u''

def build(stem, rid, mode):
    out, last = [], 0
    for m in IMG.finditer(stem):
        out.append(H.escape(stem[last:m.start()]).replace('\n', '<br>'))
        fn = m.group(1)
        name = A._media_name(fn)
        path = os.path.join(A.config.MEDIA_DIR, str(rid), name)
        if not os.path.exists(path):
            out.append('<span style="color:#b45309">〔缺图〕</span>')
        else:
            url = 'file:///' + path.replace('\\', '/')
            try:
                wmf = A._wmf_is_formula(rid, name)
            except Exception:
                wmf = False
            if wmf:
                sh = (A._img_size(rid, fn)[1] or 21)
                if mode == 'old':
                    em = min(2.6, max(0.8, sh / 16.0))
                else:
                    em = min(3.2, max(1.25, sh * 1.33 / 15.0))
                out.append('<img src="%s" style="max-height:%.2fem;width:auto;max-width:100%%;vertical-align:middle">' % (url, em))
            else:
                out.append('<img src="%s" style="max-height:2.2em;vertical-align:middle">' % url)
        last = m.end()
    out.append(H.escape(stem[last:]).replace('\n', '<br>'))
    return ''.join(out)

with A.app.test_request_context('/'):
    blocks = []
    for qid, rid in CASES:
        a = build(stems[qid], rid, 'old')
        b = build(stems[qid], rid, 'new')
        blocks.append((qid, rid, a, b))

page = u"""<!doctype html><html><head><meta charset="utf-8">
<style>
body{margin:0;background:#f1f5f9;font-family:"Microsoft YaHei",sans-serif}
.wrap{display:flex;gap:0}
.col{width:700px;padding:14px 18px;box-sizing:border-box}
.col.l{background:#fffaf5;border-right:2px solid #e2e8f0}
.col.r{background:#f7fbff}
.hd{font:600 13px/1.6 sans-serif;color:#64748b;padding:6px 0;border-bottom:1px dashed #cbd5e1;margin-bottom:10px}
.q{font:15px/1.95 "Microsoft YaHei",sans-serif;color:#1e293b;margin-bottom:18px}
.q b{color:#2563eb}
</style></head><body><div class="wrap">
<div class="col l"><div class="hd">改前（em = pt/16）：多图公式偏小</div>%s</div>
<div class="col r"><div class="hd">改后（em = pt×1.33/15，1.25~3.2em）：与正文字号对齐</div>%s</div>
</div></body></html>"""

la = []; lb = []
for qid, rid, a, b in blocks:
    la.append(u'<div class="q"><b>#%d 卷%d</b><br>%s</div>' % (qid, rid, a))
    lb.append(u'<div class="q"><b>#%d 卷%d</b><br>%s</div>' % (qid, rid, b))

f = r'E:\jin\netclass\data\export\_cmp.html'
open(f, 'w', encoding='utf-8').write(page % (''.join(la), ''.join(lb)))

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 1400, 'height': 900}, device_scale_factor=1.4)
    pg.goto('file:///' + f.replace('\\', '/'))
    pg.wait_for_timeout(1200)
    out = r'E:\jin\netclass\data\export\碎片图自适应_前后对照_20261212.png'
    pg.screenshot(path=out, full_page=True)
    print('saved', out, pg.evaluate('document.body.scrollHeight'))
    br.close()
