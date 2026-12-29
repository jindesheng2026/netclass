import sys
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1360,"height":900})
    pg.goto("http://127.0.0.1:8000/login"); pg.fill("input[name=username]","web_t"); pg.fill("input[name=password]","zhycscz59")
    b.close()
