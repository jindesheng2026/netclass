import requests, asyncio
from playwright.async_api import async_playwright
s=requests.Session()
s.post("http://127.0.0.1:8000/login",data={"username":"web_t","password":"zhycsz59"})
ck=[{"name":k,"value":v,"domain":"127.0.0.1","path":"/" } for k,v in s.cookies.get_dict().items()]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={"width":1100,"height":1600})
        await ctx.add_cookies(ck)
        pg=await ctx.new_page()
        await pg.goto("http://127.0.0.1:8000/q/1235314", wait_until="networkidle")
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        await pg.wait_for_timeout(1500)
        n=await pg.evaluate("document.querySelectorAll('details').length")
        print("details",n)
        await pg.screenshot(path=r"E:\jin\netclass\data\export\_q1235314_full2.png", full_page=True)
        await b.close()
asyncio.run(main())
print("ok")
