# -*- coding: utf-8 -*-
"""#13577 补答案后效果截图：原告 + 答案段"""
import os, re, sys, sqlite3, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
stem, ana = con.execute("SELECT stem, analysis FROM questions WHERE id=13577").fetchone()
OUT = os.path.join(BASE, 'data', 'export')
CSS = """<style>body{font-family:"Microsoft YaHei",sans-serif;font-size:17px;line-height:1.9;padding:18px 26px;max-width:900px;margin:0 auto;color:#222}.q-img{vertical-align:middle}
h3{font-size:16px;color:#666;margin:18px 0 6px}</style>"""

with A.app.test_request_context():
    h1 = str(A.render_q(stem, '31777'))
    h2 = str(A.render_q(ana, '31777'))
body = '<h3>题干（已切干净：只剩第 1 题）</h3>' + h1 + '<h3>解答（原先混在题干末尾，现切出到解析）</h3>' + h2
for fn in ('31777',):
    pass
html = re.sub(r'src="/media/31777/([^"]+)"',
              lambda m: 'src="file:///E:/jin/netclass/data/media/31777/%s"' % m.group(1), body)
p = os.path.join(OUT, 'd9b_13577_ans.html')
open(p, 'w', encoding='utf-8').write('<html><head><meta charset="utf-8">%s</head><body>%s</body></html>' % (CSS, html))
print('html', p)
con.close()

async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 900, 'height': 1000}, device_scale_factor=2)
        await pg.goto('file:///E:/jin/netclass/data/export/d9b_13577_ans.html')
        await pg.wait_for_timeout(700)
        print('页高', await pg.evaluate("document.body.scrollHeight"))
        png = os.path.join(OUT, 'd9b_13577_ans.png')
        await pg.screenshot(path=png, full_page=True)
        print('shot', png)
        await br.close()

asyncio.run(shoot())
