# -*- coding: utf-8 -*-
import sqlite3, sys, os, re, requests
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
from flask import session
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
print("全库:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("pickable:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("opts_bad:", c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
c.close()
with app.app.test_request_context("/"):
    session["uid"]=2
    ck=app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
s=requests.Session(); s.cookies.set("session",ck,domain="127.0.0.1")
for qid in (990, 2856, 9896, 129000):
    h=s.get("http://127.0.0.1:8000/q/%d"%qid,timeout=20).text
    nt=h.count("q-table")
    print(qid, "table块:", nt, "| 残留|: ", h.count(" | "))
