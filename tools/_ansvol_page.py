# -*- coding: utf-8 -*-
"""页面复核：登录后取 notpaper 卷详情页、资料库搜「答案」、教辅 tab，看状态码与关键字。"""
import sys, requests, re
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
s = requests.Session()
r = s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, timeout=20, allow_redirects=True)
print("login:", r.status_code)
for path, kw in [("/paper/24761", ["非试卷"]), ("/paper/56000", ["非试卷"]),
                 ("/library?kw=答案", None), ("/aids", None)]:
    r = s.get(B + path, timeout=30)
    hit = ""
    if kw:
        hit = " ".join("%s=%s" % (k, k in r.text) for k in kw)
    print(path, r.status_code, hit, "len", len(r.text))
