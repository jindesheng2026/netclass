# -*- coding: utf-8 -*-
"""真实页面渲染：#990085 题页 + 卷 5909 卷面（走模板）"""
import os, re, sys, sqlite3, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
uid = con.execute("SELECT id FROM users ORDER BY id LIMIT 1").fetchone()[0]
OUT = os.path.join(BASE, 'data', 'export')
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = uid

for url, name in (('/q/990085', 'd9c_page_q.html'), ('/paper/5909', 'd9c_page_paper.html')):
    r = c.get(url)
    txt = r.get_data(as_text=True)
    # 换 file:// 方便离线渲染
    txt = re.sub(r'(?:src|href)="/media/(\d+)/([^"]+)"',
                 lambda m: 'src="file:///E:/jin/netclass/data/media/%s/%s"' % (m.group(1), m.group(2)), txt)
    txt = re.sub(r'url\(/media/(\d+)/([^)\"]+)', lambda m: 'url(file:///E:/jin/netclass/data/media/%s/%s' % (m.group(1), m.group(2)), txt)
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(txt)
    print(url, r.status_code, len(txt), name)
con.close()

async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for name, png in (('d9c_page_q.html', 'd9c_page_q.png'), ('d9c_page_paper.html', 'd9c_page_paper.png')):
            pg = await br.new_page(viewport={'width': 1180, 'height': 900}, device_scale_factor=1.6)
            await pg.goto('file:///E:/jin/netclass/data/export/' + name)
            await pg.wait_for_timeout(900)
            print(name, '页高', await pg.evaluate("document.body.scrollHeight"))
            await pg.screenshot(path=os.path.join(OUT, png), full_page=True)
            await pg.close()
        await br.close()

asyncio.run(shoot())
