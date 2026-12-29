# -*- coding: utf-8 -*-
import sys, re, sqlite3, requests
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (882766, 1306794, 1834491, 125495):
    r = c.execute("select sub, substr(replace(stem,char(10),' '),1,110) from questions where id=?", (qid,)).fetchone()
    print(qid, "|", r[0], "|", r[1])
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
e = S.get("http://127.0.0.1:8000/export/paper/680")
print("导出 Word:", e.status_code, len(e.content), "字节", e.headers.get("Content-Disposition","")[:60])
