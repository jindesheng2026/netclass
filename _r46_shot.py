# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
from flask import session
from playwright.sync_api import sync_playwright
with app.app.test_request_context("/"):
    session["uid"]=2
    ck=app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={"width":1080,"height":1500})
    ctx.add_cookies([{"name":"session","value":ck,"domain":"127.0.0.1","path":"/"}])
    pg=ctx.new_page()
    pg.goto("http://127.0.0.1:8000/q/1965198"); pg.wait_for_timeout(300)
    pg.click("text=答案与解析"); pg.wait_for_timeout(200)
    pg.screenshot(path=r"E:\jin\netclass\data\export\_r46_after.png",full_page=True)
    h=pg.content()
    print("mfrac:",h.count("mfrac")," 道具包:",h.count("道具包")," P(",h.count("P("))
    b.close()
