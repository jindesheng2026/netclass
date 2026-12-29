# -*- coding: utf-8 -*-
import sys, os, re, requests
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
from flask import session
with app.app.test_request_context("/"):
    session["uid"]=2
    ck=app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
s=requests.Session(); s.cookies.set("session",ck,domain="127.0.0.1")
for qid in (9896, 990):
    h=s.get("http://127.0.0.1:8000/q/%d"%qid,timeout=20).text
    print("="*10, qid)
    for m in re.finditer(r"<table[^>]*>.*?</table>", h, re.S):
        print(m.group(0)[:300])
