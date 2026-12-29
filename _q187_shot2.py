# -*- coding: utf-8 -*-
"""§165 截图：整页一张"""
import sys, os, asyncio
OUT = r"E:\jin\netclass\data\export"
SRC = os.path.join(OUT, "_q187_preview.html")
html = open(SRC, encoding="utf-8").read()
html = html.replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')
html = html.replace("src='/media/", "src='file:///E:/jin/netclass/data/media/")
TMP = os.path.join(OUT, "_q187_preview_fx.html")
open(TMP, "w", encoding="utf-8").write(html)

from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 980, "height": 2600}, device_scale_factor=1.35)
        await pg.goto("file:///" + TMP.replace("\\", "/"))
        await pg.wait_for_timeout(1400)
        fn = os.path.join(OUT, "题干混为题目_修复前后_20261214.png")
        await pg.screenshot(path=fn, full_page=True)
        print("→", fn)
        await b.close()


asyncio.run(main())
