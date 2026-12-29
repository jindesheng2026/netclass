import sys, os, re
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
from flask import session
with app.app.test_request_context("/"):
    session["uid"] = 2
    ck = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
import requests
h = requests.get("http://127.0.0.1:8000/q/1721028", cookies={"session": ck}).text
i = h.find("1721028")
print("len", len(h))
for kw in ["72", "∠CAF", "＝"]:
    idx = [m.start() for m in re.finditer(re.escape(kw), h)]
    print(kw, "count", len(idx), idx[:12])
seg = h[max(0, h.find("q-stem"))-200: h.find("q-stem")+2000]
print("----- stem area -----")
print(seg)
