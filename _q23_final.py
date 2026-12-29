import sqlite3, sys, os, re, requests
sys.path.insert(0,r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
from flask import session
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900)
r=c.execute("SELECT options,analysis,images,answer,opts_bad,pickable FROM questions WHERE id=1895507").fetchone()
print("options:",r[0]); print("images:",r[2]); print("answer:",r[3],"opts_bad:",r[4],"pickable:",r[5])
print("analysis末尾:",repr(r[1][-40:]))
print("images引用残留 p46_1/p47_2:", "p46_1" in r[0]+r[1]+r[2], "p47_2" in r[0]+r[1]+r[2])
c.close()
with app.app.test_request_context("/"):
    session["uid"]=2
    ck=app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
s=requests.Session(); s.cookies.set("session",ck,domain="127.0.0.1")
h=s.get("http://127.0.0.1:8000/q/1895507",timeout=20).text
print("页面图:", re.findall(r"p734535[^\"】]*", h))
