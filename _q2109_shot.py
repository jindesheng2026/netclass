# -*- coding: utf-8 -*-
import asyncio, pathlib
from playwright.async_api import async_playwright

HTML = pathlib.Path(r"E:\jin\netclass\data\export\_q2109_preview.html").resolve().as_uri()
OUT = r"E:\jin\netclass\data\export\题干卷名与上标丢失_两题修复_20261214.png"

async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        pg = await br.new_page(viewport={"width": 928, "height": 1200}, device_scale_factor=2)
        await pg.goto(HTML)
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=OUT, full_page=True)
        print("图 →", OUT)
        await br.close()

asyncio.run(main())
