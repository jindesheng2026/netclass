# -*- coding: utf-8 -*-
import sys, os, re, base64, html
sys.path.insert(0, r'E:\jin\netclass')
import app, db

MEDIA = r'E:\jin\netclass\data\media'
HTMLF = r'E:\jin\netclass\data\export\_q7e_preview.html'
PNG = r'E:\jin\netclass\data\export\解析错误7题_修复前后_20261214.png'

IDS = [(1274362, u'分式整体丢失'), (2123908, u'下标搬行尾'), (2127308, u'上标全丢+页眉黏连'),
       (2127613, u'选项黏下题残片'), (2138433, u'∠与字母全丢+吞下题'), (2147018, u'∠⊥°散落行尾'),
       (2257184, u'答案抽成另一题')]


def inline(h):
    def rep(m):
        p = m.group(1)
        rel = p.replace('/media/', '').replace('/', os.sep)
        fp = os.path.join(MEDIA, rel)
        if not os.path.isfile(fp):
            return m.group(0)
        with open(fp, 'rb') as f:
            b = base64.b64encode(f.read()).decode()
        ext = os.path.splitext(fp)[1].lower().lstrip('.')
        ext = 'jpeg' if ext in ('jpg', 'jpeg') else ext
        return 'src="data:image/%s;base64,%s"' % (ext, b)
    return re.sub(r'src="(/media/[^"]+)"', rep, h)


blk = []
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid, tag in IDS:
            a = c.execute('select id,resource_id,stem,answer,analysis from questions where id=?', (qid,)).fetchone()
            b = c.execute('select stem,answer,analysis from _q7err3_bak where id=?', (qid,)).fetchone()
            rid = a[1]

            def wrap(stem, ans, anl):
                parts = []
                parts.append(u'<div class="f"><b>题干</b>%s</div>' % inline(app.render_q(stem or '', rid, opt=False)))
                parts.append(u'<div class="f"><b>答案</b>%s</div>' % inline(app.render_q((ans or '')[:160], rid, opt=False)))
                parts.append(u'<div class="f"><b>解析</b>%s</div>' % inline(app.render_q((anl or '')[:420], rid, opt=False)))
                return u''.join(parts)

            old = wrap(b[0], b[1], b[2]) if b else u'<div class="none">—</div>'
            new = wrap(a[2], a[3], a[4])
            blk.append(u'''
<div class="case">
  <div class="hdr">#{0} <span class="tag">{1}</span></div>
  <div class="cols">
    <div class="col"><div class="lab bad">修复前</div><div class="body">{2}</div></div>
    <div class="col"><div class="lab good">修复后</div><div class="body">{3}</div></div>
  </div>
</div>''' .format(qid, html.escape(tag), old, new))

DOC = u'''<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;padding:16px;background:#f5f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:13.5px;color:#222;width:1400px}
h1{font-size:19px;margin:0 0 12px}
.case{background:#fff;border:1px solid #dcdfe4;border-radius:8px;margin-bottom:13px;overflow:hidden}
.hdr{padding:7px 13px;background:#f0f2f5;border-bottom:1px solid #e3e6ea;font-weight:600;font-size:14px}
.tag{font-weight:400;color:#888;font-size:12px;margin-left:6px}
.cols{display:flex}
.col{flex:1;padding:10px 14px;border-right:1px dashed #e0e3e7;min-width:0}
.col:last-child{border-right:none}
.lab{font-size:11.5px;font-weight:700;margin-bottom:6px;display:inline-block;padding:1px 7px;border-radius:3px}
.bad{background:#ffecec;color:#c33}
.good{background:#e9f7ef;color:#18794e}
.body{line-height:1.6;word-break:break-word}
.f{margin-bottom:5px}
.f b{color:#2a5;font-size:11.5px;margin-right:4px;font-weight:600}
table.q-table{border-collapse:collapse;margin:4px 0}
table.q-table td,table.q-table th{border:1px solid #999;padding:3px 8px;font-size:12.5px}
img{max-width:100%}
.none{color:#aaa}
</style></head><body><h1>解析错误 7 题 · 回原卷核对后重建</h1>__BODY__</body></html>'''

with open(HTMLF, 'w', encoding='utf-8') as f:
    f.write(DOC.replace('__BODY__', ''.join(blk)))
print('页面已写', HTMLF, os.path.getsize(HTMLF))

from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 1432, 'height': 1200}, device_scale_factor=1.25)
    pg.goto('file:///' + HTMLF.replace('\\', '/'))
    pg.wait_for_timeout(700)
    pg.screenshot(path=PNG, full_page=True)
    br.close()
im = Image.open(PNG)
print('截图', im.size, os.path.getsize(PNG))
