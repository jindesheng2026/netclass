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
    ctx = b.new_context(viewport={"width": 1080, "height": 1200})
    ctx.add_cookies([{"name": "session", "value": ck, "domain": "127.0.0.1", "path": "/"}])
    for qid, out in ((1252759, r"E:\jin\netclass\data\export\_r12_after.png"),
                     (1252737, r"E:\jin\netclass\data\export\_r13_dup_after.png")):
        pg = ctx.new_page()
        pg.goto("http://127.0.0.1:8000/q/%d" % qid)
        pg.wait_for_timeout(400)
        pg.screenshot(path=out, full_page=True)
        print("saved", out)
        pg.close()
    b.close()
