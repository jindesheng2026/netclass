import sys, os, re
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app, requests
from flask import session
with app.app.test_request_context("/"):
    session["uid"] = 2
    ck = app.app.session_interface.get_signing_serializer(app.app).dumps(dict(session))
s = requests.Session(); s.cookies.set("session", ck, domain="127.0.0.1")
h = s.get("http://127.0.0.1:8000/q/1895507", timeout=30).text
for m in re.finditer(r"<img[^>]*p734535[^>]*>", h):
    print(m.group(0)[:300])
