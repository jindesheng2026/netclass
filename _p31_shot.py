import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
from flask import session
from playwright.sync_api import sync_playwright
with app.app.test_request_context("/"):
    session["uid"] = 2
    ck = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1080, "height": 900})
    ctx.add_cookies([{"name": "session", "value": ck, "domain": "127.0.0.1", "path": "/"}])
    for qid, tag in ((1873613, "_p31_trim"), (2081753, "_p32_bad")):
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:8000/q/{qid}")
        pg.wait_for_timeout(400)
        pg.screenshot(path=rf"E:\jin\netclass\data\export\{tag}.png", full_page=True)
        print(tag, "saved")
        pg.close()
    b.close()
