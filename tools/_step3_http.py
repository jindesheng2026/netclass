# -*- coding: utf-8 -*-
import requests, sqlite3
s = requests.Session()
r = s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
print("login", r.status_code)
for u in ("/", "/teacher", "/teacher/review"):
    try:
        x = s.get("http://127.0.0.1:8000"+u, timeout=20)
        print(u, x.status_code, len(x.text))
    except Exception as e:
        print(u, "ERR", e)
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rid = con.execute("select resource_id from questions where id=1700439").fetchone()[0]
x = s.get("http://127.0.0.1:8000/teacher/paper/%d" % rid, timeout=30)
print("/teacher/paper/%d" % rid, x.status_code, "答：小强家到他奶奶家的距离是240千米" in x.text)
con.close()
