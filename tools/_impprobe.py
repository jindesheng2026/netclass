# -*- coding: utf-8 -*-
import sys, requests, json
from playwright.sync_api import sync_playwright
qid = sys.argv[1]; pat = sys.argv[2]
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username": "web_t", "password": "zhycsz59"})
ck = s.cookies.get_dict()
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1900, "height": 900})
    ctx.add_cookies([{"name": k, "value": v, "domain": "127.0.0.1", "path": "/"} for k, v in ck.items()])
    pg = ctx.new_page(); pg.goto("http://127.0.0.1:8000/q/" + qid, wait_until="networkidle")
    info = pg.evaluate("""(pat) => Array.from(document.querySelectorAll('img')).filter(i=>i.src.includes(pat)).map(i=>{
        const cs=getComputedStyle(i), r=i.getBoundingClientRect();
        return {f:i.src.split('/').pop(), w:Math.round(r.width), h:Math.round(r.height),
                nat:[i.naturalWidth,i.naturalHeight], disp:cs.display, cssH:cs.height, maxH:cs.maxHeight,
                maxW:cs.maxWidth, cls:i.className, style:i.getAttribute('style')};
    })""", pat)
    print(json.dumps(info, ensure_ascii=False, indent=1))
    b.close()
