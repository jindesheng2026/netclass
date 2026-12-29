# -*- coding: utf-8 -*-
"""代表卷渲染截图：733897(专题13 二次函数压轴) / 16978 / 734072"""
import os, re, sys, sqlite3, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

DB = os.path.join(BASE, 'data', 'app.db')
con = sqlite3.connect(DB)
cur = con.cursor()
OUT = os.path.join(BASE, 'data', 'export')

TARGETS = [(733897, 1709742), (734072, 1718746), (16978, 1258163)]
CSS = """<style>
body{font-family:"Microsoft YaHei",sans-serif;font-size:17px;line-height:1.9;padding:18px 26px;max-width:900px;margin:0 auto;color:#222}
.q-img{vertical-align:middle}
p{margin:6px 0}
</style>"""

with A.app.test_request_context():
    for rid, qid in TARGETS:
        stem = cur.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
        html = str(A.render_q(stem, str(rid)))
        html = re.sub(r'src="/media/%s/([^"]+)"' % rid,
                      lambda m: 'src="file:///E:/jin/netclass/data/media/%s/%s"' % (rid, m.group(1)), html)
        fn = os.path.join(OUT, 'd9a_repr_%s.html' % rid)
        with open(fn, 'w', encoding='utf-8') as f:
            f.write('<html><head><meta charset="utf-8">%s</head><body>%s</body></html>' % (CSS, html))
        print('html', fn, len(html))
con.close()

async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 900, 'height': 1200}, device_scale_factor=2)
        for rid, _ in TARGETS:
            fn = 'file:///E:/jin/netclass/data/export/d9a_repr_%s.html' % rid
            await pg.goto(fn)
            await pg.wait_for_timeout(600)
            h = await pg.evaluate("document.body.scrollHeight")
            png = os.path.join(OUT, 'd9a_repr_%s.png' % rid)
            await pg.screenshot(path=png, full_page=True)
            print('shot', rid, '页高', h, png)
        await br.close()

asyncio.run(shoot())
