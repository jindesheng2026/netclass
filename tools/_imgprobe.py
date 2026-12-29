# -*- coding: utf-8 -*-
import requests, json
from playwright.sync_api import sync_playwright
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username": "web_t", "password": "zhycsz59"})
cookies = s.cookies.get_dict()
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1900, "height": 900})
    ctx.add_cookies([{"name": k, "value": v, "domain": "127.0.0.1", "path": "/"} for k, v in cookies.items()])
    pg = ctx.new_page()
    pg.goto("http://127.0.0.1:8000/q/1239951", wait_until="networkidle")
    info = pg.evaluate("""() => Array.from(document.querySelectorAll('img')).filter(i=>i.src.includes('p8998_07')).map(i=>{
        const cs = getComputedStyle(i); const r = i.getBoundingClientRect();
        return {src:i.src.split('/').pop(), w:Math.round(r.width), h:Math.round(r.height),
                natW:i.naturalWidth, natH:i.naturalHeight,
                cssH:cs.height, maxH:cs.maxHeight, cls:i.className, style:i.getAttribute('style')};
    })""")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    b.close()
