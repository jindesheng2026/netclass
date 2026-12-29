# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-proxy-server'])
    pg = b.new_page()
    pg.on("requestfailed", lambda r: print("FAIL", r.url, r.failure))
    for url in ("http://localhost:8000/login", "http://127.0.0.1:8000/login"):
        try:
            r = pg.goto(url, wait_until="domcontentloaded", timeout=15000)
            print(url, "->", r.status if r else None)
        except Exception as e:
            print(url, "ERR", str(e)[:90])
    b.close()
