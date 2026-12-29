import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8000'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch()
        pg=await br.new_page(viewport={'width':1280,'height':900})
        await pg.goto(B+'/redeem'); await pg.wait_for_timeout(900)
        await pg.screenshot(path='data/export/_UI_输码页.png', full_page=True)
        pg2=await br.new_page(viewport={'width':1280,'height':1200})
        await pg2.goto(B+'/login'); await pg2.fill('input[name=username]','teacher'); await pg2.fill('input[name=password]','teacher123')
        await pg2.click('button[type=submit]'); await pg2.wait_for_timeout(1200)
        await pg2.goto(B+'/teacher/codes'); await pg2.wait_for_timeout(1000)
        await pg2.screenshot(path='data/export/_UI_发码页.png', full_page=True)
        await br.close()
asyncio.run(main())
