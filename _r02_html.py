import sys, os, re
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app, requests
from flask import session
with app.app.test_request_context("/"):
    session["uid"] = 2
    ck = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
s = requests.Session(); s.cookies.set("session", ck, domain="127.0.0.1")
h = s.get("http://127.0.0.1:8000/q/1252759", timeout=30).text
print("len", len(h))
# 表格相关
for m in re.finditer(r"<table[^>]*>.*?</table>", h, re.S):
    print("TABLE:", m.group(0)[:400])
imgs = re.findall(r"<img[^>]*p16611_2(?:1[4-9]|2[0-9]|3[0-9]|4[0-9])\.png[^>]*>", h)
print("img count in html:", len(imgs))
for x in imgs[:8]:
    print(x[:200])
open(r"E:\jin\netclass\data\export\_r02_q.html", "w", encoding="utf-8").write(h)
