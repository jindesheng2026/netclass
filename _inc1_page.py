# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import app, db

QID = 2089574
OUT = r'E:\jin\netclass\data\export\_inc1_preview.html'

DOC = """<html><head><meta charset="utf-8"><style>
body{font-family:"Microsoft YaHei";font-size:15px;line-height:1.95;background:#fff;margin:0;padding:14px 22px;width:880px}
.t{font-weight:600;font-size:14px;margin-top:14px}
.before .t{color:#c33}.after .t{color:#0b6}
.box{border:1px solid #e3e5e8;border-radius:6px;padding:10px 14px;background:#fff}
.anl{color:#666;font-size:13px;border-top:1px dashed #ddd;margin-top:8px;padding-top:6px}
</style></head><body>__BODY__</body></html>"""

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        b = c.execute('select resource_id,seq,stem,answer,analysis from _qinc1_bak where id=?', (QID,)).fetchone()
        n = c.execute('select resource_id,seq,stem,answer,analysis from questions where id=?', (QID,)).fetchone()
        parts = ['<h2 style="margin:6px 0 2px;font-size:17px">#%d <span style="font-size:12px;color:#999">seq%s · 原卷 p4 第 4 题</span></h2>' % (QID, n[1])]
        for tag, cls, row in (('修复前', 'before', b), ('修复后', 'after', n)):
            html = str(app.render_q(row[2] or '', row[0], opt=False))
            anl = str(app.render_q(row[4] or '', row[0])) if row[4] else '（原解析栏放的是题干后半段，已搬走；本题详解按原卷 p21–22 补写）'
            parts.append('<div class="%s"><div class="t">%s</div><div class="box">%s'
                         '<div style="margin-top:9px;color:#c33">答案：%s</div>'
                         '<div class="anl">%s</div></div></div>'
                         % (cls, tag, html, (row[3] or '').replace('\n', '；'), anl))
        body = ''.join(parts).replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')

    # 核对族A 落库
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        moved = c.execute("select count(*) from _qincA_bak a join questions q on q.id=a.id "
                          "where q.stem != a.stem and q.analysis=''").fetchone()[0]
        print('族A 已搬且 analysis 清空:', moved, '/ 备份', c.execute('select count(*) from _qincA_bak').fetchone()[0])
        print('抽查 #1280144 stem 长度:', len(c.execute('select stem from questions where id=1280144').fetchone()[0]))
        print('池量:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(DOC.replace('__BODY__', body))
print('→', OUT)

from playwright.sync_api import sync_playwright
PNG = r'E:\jin\netclass\data\export\题干不完整_2089574_修复前后_20261214.png'
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
    pg.goto('file:///' + OUT.replace('\\', '/'))
    pg.wait_for_timeout(600)
    pg.screenshot(path=PNG, full_page=True)
    br.close()
print('截图 →', PNG)
