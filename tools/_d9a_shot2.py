import asyncio, sys
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 900, 'height': 1200}, device_scale_factor=2)
        await pg.goto('file:///E:/jin/netclass/data/export/d9a_13577_local.html')
        await pg.wait_for_timeout(1200)
        h = await pg.evaluate('document.body.scrollHeight')
        await pg.set_viewport_size({'width': 900, 'height': min(h + 20, 6000)})
        await pg.screenshot(path=r'E:\jin\netclass\data\export\d9a_13577_local.png', full_page=True)
        print('页高', h)
        await b.close()
asyncio.run(main())
