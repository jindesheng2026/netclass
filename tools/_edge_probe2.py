# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.get("http://127.0.0.1:8000/history?uid=846").text
rates = re.findall(r'(\d+\.\d)%', r)
print("学员846薄弱知识点百分比样本:", rates[:12])
# 过期卷保存接口
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
eid = c.execute("select id from exams where status='expired' and user_id=846 limit 1").fetchone()
if eid:
    eid = eid[0]
    r2 = S.post("http://127.0.0.1:8000/api/exam/%d/save" % eid, json={"answers":{}})
    print("过期卷 save:", r2.status_code, r2.text[:120])
    r3 = S.get("http://127.0.0.1:8000/exam/%d" % eid, allow_redirects=False)
    print("过期卷 exam 入口:", r3.status_code, r3.headers.get("Location"))
