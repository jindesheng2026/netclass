# -*- coding: utf-8 -*-
"""量图片实际渲染尺寸，确认 max-height 是否生效"""
import asyncio

async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 900, 'height': 600}, device_scale_factor=2)
        for qid in (477, 502):
            await pg.goto('file:///E:/jin/netclass/data/export/d9a_edge_%s.html' % qid)
            await pg.wait_for_timeout(500)
            data = await pg.evaluate("""() => {
              const r = [];
              document.querySelectorAll('img').forEach(i => {
                const b = i.getBoundingClientRect();
                r.push([i.src.split('/').pop(), Math.round(b.width), Math.round(b.height),
                        i.style.maxHeight, i.naturalWidth, i.naturalHeight]);
              });
              return r;
            }""")
            print('qid', qid, 'body font-size', await pg.evaluate("getComputedStyle(document.body).fontSize"))
            for row in data:
                print('   ', row)
        await br.close()

asyncio.run(main())
