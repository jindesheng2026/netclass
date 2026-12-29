import asyncio
from playwright.async_api import async_playwright
B='http://127.0.0.1:8000'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch()
        pg=await br.new_page(viewport={'width':1280,'height':1150})
        await pg.goto(B+'/login'); await pg.fill('input[name=username]','teacher'); await pg.fill('input[name=password]','teacher123')
        await pg.click('button[type=submit]'); await pg.wait_for_timeout(1000)
        await pg.goto(B+'/teacher/codes'); await pg.wait_for_timeout(800)
        await pg.screenshot(path='data/export/_UI_发码页2.png', full_page=True)
        await br.close()
asyncio.run(main())
