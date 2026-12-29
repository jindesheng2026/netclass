# -*- coding: utf-8 -*-
"""边界题（6 图）渲染截图，判是否误伤"""
import os, re, sys, sqlite3, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
OUT = os.path.join(BASE, 'data', 'export')
Q = [(44505, 60), (40350, 477), (44502, 502)]
CSS = """<style>body{font-family:"Microsoft YaHei",sans-serif;font-size:17px;line-height:1.9;padding:18px 26px;max-width:900px;margin:0 auto;color:#222}.q-img{vertical-align:middle}img{background:#fff}</style>"""

for rid, qid in Q:
    for f in ('1', '0'):
        pass
    print('rid', rid, '卷公式标记', open(os.path.join(BASE, 'data', 'flag_formula', str(rid))).read(), end=' ')
    stem = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
    fns = A.IMG_RE.findall(stem)
    has_w = sum(1 for fn in fns if os.path.exists(os.path.join(BASE, 'data', 'media', str(rid),
                 os.path.splitext(A._media_name(fn))[0] + '.wmf')))
    print('图', len(fns), '带wmf', has_w)

with A.app.test_request_context():
    for rid, qid in Q:
        stem = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
        html = str(A.render_q(stem, str(rid)))
        html = re.sub(r'src="/media/%s/([^"]+)"' % rid,
                      lambda m: 'src="file:///E:/jin/netclass/data/media/%s/%s"' % (rid, m.group(1)), html)
        fn = os.path.join(OUT, 'd9a_edge_%s.html' % qid)
        open(fn, 'w', encoding='utf-8').write('<html><head><meta charset="utf-8">%s</head><body>%s</body></html>' % (CSS, html))
con.close()

async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 900, 'height': 400}, device_scale_factor=2)
        for rid, qid in Q:
            await pg.goto('file:///E:/jin/netclass/data/export/d9a_edge_%s.html' % qid)
            await pg.wait_for_timeout(400)
            png = os.path.join(OUT, 'd9a_edge_%s.png' % qid)
            await pg.screenshot(path=png, full_page=True)
            print('shot', qid, png)
        await br.close()

asyncio.run(shoot())
