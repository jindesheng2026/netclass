import asyncio, sys
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 900, 'height': 1200}, device_scale_factor=2)
        await pg.goto('file:///E:/jin/netclass/data/export/d9a_13577_render.html')
        await pg.wait_for_timeout(1500)
        h = await pg.evaluate('document.body.scrollHeight')
        print('页高', h)
        await pg.set_viewport_size({'width': 900, 'height': min(h + 20, 4000)})
        await pg.screenshot(path=r'E:\jin\netclass\data\export\d9a_13577_render.png', full_page=True)
        await b.close()
asyncio.run(main())
