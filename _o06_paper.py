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
    pg = ctx.new_page()
    pg.goto("http://127.0.0.1:8000/paper/734287")
    pg.wait_for_timeout(800)
    h = pg.content()
    print("has 72:", h.count("72"), "has CAF:", h.count("CAF"))
    pg.screenshot(path=r"E:\jin\netclass\data\export\_o06_paper.png", full_page=True)
    print("saved")
    b.close()
