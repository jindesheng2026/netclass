# -*- coding: utf-8 -*-
import asyncio, pathlib
from playwright.async_api import async_playwright

HTML = pathlib.Path(r"E:\jin\netclass\data\export\_q2109_preview.html").resolve().as_uri()
OUT = r"E:\jin\netclass\data\export\题干卷名与上标丢失_两题修复_%d_20261214.png"

async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        pg = await br.new_page(viewport={"width": 928, "height": 1200}, device_scale_factor=1.6)
        await pg.goto(HTML)
        await pg.wait_for_timeout(900)
        cards = await pg.query_selector_all(".card")
        for i, c in enumerate(cards, 1):
            await c.screenshot(path=OUT % i)
            print("卡%d → %s" % (i, OUT % i))
        await br.close()

asyncio.run(main())
