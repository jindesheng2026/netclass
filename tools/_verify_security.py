# -*- coding: utf-8 -*-
import requests
s = requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for u in ["/media/17227/..%2F..%2Fconfig.py", "/media/17227/..%2F..%2Fdata%2Fapp.db", "/media/17227/%2E%2E%2Fconfig.py"]:
    r = s.get("http://127.0.0.1:8000"+u, timeout=15, allow_redirects=False)
    print("%-40s %s len=%s" % (u, r.status_code, len(r.content)))
# 抽 3 道 17227 的题看渲染里图片 URL
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in [1172812, 1172793, 1172799]:
    row = c.execute("select images from questions where id=?", (qid,)).fetchone()
    print(qid, row[0][:110] if row else None)
