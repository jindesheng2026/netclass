# -*- coding: utf-8 -*-
"""§165 截图：逐卡出图"""
import sys, os, re, asyncio
sys.path.insert(0, r"E:\jin\netclass")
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
        pg = await b.new_page(viewport={"width": 980, "height": 1200}, device_scale_factor=1.6)
        await pg.goto("file:///" + TMP.replace("\\", "/"))
        await pg.wait_for_timeout(1200)
        cards = await pg.query_selector_all(".card")
        print("卡片数:", len(cards))
        for i, c in enumerate(cards, 1):
            fn = os.path.join(OUT, "_q187_card%d.png" % i)
            await c.screenshot(path=fn)
            print("→", fn)
        await b.close()


asyncio.run(main())
