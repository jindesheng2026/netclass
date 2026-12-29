import sys, os, re
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app, requests
from flask import session
with app.app.test_request_context("/"):
    session["uid"] = 2
    ck = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
s = requests.Session(); s.cookies.set("session", ck, domain="127.0.0.1")
for url in ("/qc", "/teacher"):
    h = s.get("http://127.0.0.1:8000"+url, timeout=30).text
    nums = re.findall(r"[^0-9](\d{3,6})\s*(?:道|题|个)?", h)
    print(url, "len", len(h))
    for kw in ("选项坏","opts_bad","待补","池","坏题","质检"):
        i = h.find(kw)
        if i>=0:
            print("  ", kw, "->", re.sub(r"\s+"," ", h[i:i+60]))
