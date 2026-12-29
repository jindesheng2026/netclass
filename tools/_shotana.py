import requests, asyncio
from playwright.async_api import async_playwright
s=requests.Session()
s.post("http://127.0.0.1:8000/login",data={"username":"web_t","password":"zhycsz59"})
ck=[{"name":k,"value":v,"domain":"127.0.0.1","path":"/" } for k,v in s.cookies.get_dict().items()]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={"width":1100,"height":900})
        await ctx.add_cookies(ck)
        pg=await ctx.new_page()
        await pg.goto("http://127.0.0.1:8000/q/1235314", wait_until="networkidle")
        for sel in ["summary","text=答案与解析",".card >> text=答案与解析"]:
            try:
                el=pg.locator(sel).last
                if await el.count():
                    await el.click(); break
            except Exception: pass
        await pg.wait_for_timeout(1500)
        el=pg.locator("text=答案与解析")
        if await el.count():
            await el.last.click()
        await pg.wait_for_timeout(1500)
        # 截解析所在的卡片
        cards=pg.locator(".card")
        n=await cards.count()
        target=None
        for i in range(n):
            t=await cards.nth(i).inner_text()
            if "故选" in t or "故选" in t or "16+4" in t or "分析" in t:
                target=cards.nth(i); break
        if target is None: target=cards.nth(n-1)
        await target.screenshot(path=r"E:\jin\netclass\data\export\_q1235314_ana.png")
        await b.close()
asyncio.run(main())
print("ok")
