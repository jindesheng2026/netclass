# -*- coding: utf-8 -*-
"""#1294143 图片太大 前后对照：before 用旧档 280px 模拟"""
import sys, re, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db

QID = 1294143
BIG5 = ['p27747_085.png', 'p27747_086.png', 'p27747_087.png', 'p27747_088.png', 'p27747_090.png']
OUT = r'E:\jin\netclass\data\export\_big_preview.html'

DOC = """<html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei";font-size:16px;line-height:1.95;background:#fff;margin:0;padding:14px 22px;width:880px}
h2{margin:8px 0 4px;font-size:17px}
.t{font-weight:600;font-size:14px;margin-top:16px}
.before .t{color:#c33}.after .t{color:#0b6}
.box{border:1px solid #e3e5e8;border-radius:6px;padding:10px 14px;background:#fff}
img{vertical-align:middle;max-width:100%}
</style></head><body>__BODY__</body></html>"""

def old_render(html):
    """把 5 张公式图的档位换回旧的 min(18em,280px)"""
    for fn in BIG5:
        html = re.sub(r'<img class="q-img [a-z]+" src="/media/%d/%s" style="[^"]*">' % (27747, fn),
                      '<img class="q-img fig" src="/media/27747/%s" style="max-height:min(18em,280px);max-width:100%%;width:auto">' % fn,
                      html)
    return html

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        r = c.execute('select resource_id,seq,stem from questions where id=?', (QID,)).fetchone()
        new = str(app.render_q(r[2] or '', r[0], opt=False))
        old = old_render(new)
        body = []
        body.append('<h2>#%d <span style="font-size:12px;color:#999">seq%s 共 11 张图</span></h2>' % (QID, r[1]))
        body.append('<div class="before"><div class="t">修复前（5 张一行公式被当整幅插图给 280px）</div><div class="box">%s</div></div>' % old)
        body.append('<div class="after"><div class="t">修复后（同 5 张按行内公式 2.2em，配图仍是 220px）</div><div class="box">%s</div></div>' % new)
        html = DOC.replace('__BODY__', ''.join(body))
        html = html.replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(html)
print('→', OUT)

from playwright.sync_api import sync_playwright
PNG = r'E:\jin\netclass\data\export\图片太大_1294143_修复前后_20261214.png'
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(600)
    pg.screenshot(path=PNG, full_page=True)
    br.close()
print('截图 →', PNG)
