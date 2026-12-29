# -*- coding: utf-8 -*-
"""#990085/88/90/93 选项现状渲染截图（与库内 options 一致）"""
import os, re, sys, json, sqlite3, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
OUT = os.path.join(BASE, 'data', 'export')
CSS = """<style>body{font-family:"Microsoft YaHei",sans-serif;font-size:17px;line-height:1.9;padding:18px 26px;max-width:940px;margin:0 auto;color:#222}
.q-img{vertical-align:middle}.opt-line{margin:2px 0}
h3{font-size:16px;color:#666;margin:20px 0 6px;border-top:1px solid #ddd;padding-top:10px}
.tag{background:#fee2e2;color:#a51b12;font-size:12px;padding:1px 6px;border-radius:4px}</style>"""

parts = []
with A.app.test_request_context():
    for qid in (990085, 990088, 990090, 990093):
        r = con.execute("SELECT stem, options, qtype FROM questions WHERE id=?", (qid,)).fetchone()
        stem, opts = r[0], json.loads(r[1] or '[]')
        h = '<h3>#%d　%s</h3><div>%s</div><div style="margin-top:8px">' % (qid, r[2], A.render_q(stem, '5909'))
        for i, o in enumerate(opts):
            h += '<div class="opt-line"><b>%s.</b> %s</div>' % ('ABCDEFGH'[i], A.render_q(o, '5909', True))
        # 原始 JSON 对照
        h += '</div><div style="margin-top:6px;font-size:12px;color:#888">库内 options：%s</div>' % (
            '<br>'.join('[%d] %s' % (i, o) for i, o in enumerate(opts)))
        parts.append(h)
html = ''.join(parts)
html = re.sub(r'src="/media/5909/([^"]+)"', lambda m: 'src="file:///E:/jin/netclass/data/media/5909/%s"' % m.group(1), html)
p = os.path.join(OUT, 'd9c_opt.html')
open(p, 'w', encoding='utf-8').write('<html><head><meta charset="utf-8">%s</head><body>%s</body></html>' % (CSS, html))
print('html', p)
con.close()

async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 940, 'height': 1000}, device_scale_factor=2)
        await pg.goto('file:///E:/jin/netclass/data/export/d9c_opt.html')
        await pg.wait_for_timeout(800)
        print('页高', await pg.evaluate("document.body.scrollHeight"))
        png = os.path.join(OUT, 'd9c_opt.png')
        await pg.screenshot(path=png, full_page=True)
        print('shot', png)
        await br.close()

asyncio.run(shoot())
