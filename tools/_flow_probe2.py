# -*- coding: utf-8 -*-
import sys, requests, sqlite3, re
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
uid = c.execute("select id from users where username='stu_probe_x1'").fetchone()[0]
eid = c.execute("select id from exams where user_id=? order by id desc", (uid,)).fetchone()[0]
c.execute("update users set approved=0 where id=?", (uid,)); c.commit()
s = requests.Session(); s.post(B + "/login", data={"username": "stu_probe_x1", "password": "probe123456"})
tests = [("paper", "/export/paper/738828", {}), ("drill", "/export/drill", {"grade": "八年级", "subject": "数学", "count": "3"}),
         ("challenge", "/export/challenge", {"grade": "八年级", "subject": "数学", "count": "3"}),
         ("exam", "/export/exam/%d" % eid, {})]
for name, u, d in tests:
    r = s.post(B + u, data=d, allow_redirects=True)
    print("未开通", name, r.status_code, "提示开通:", "开通" in r.text, "docx:", r.headers.get("Content-Type", "").startswith("application/vnd"))
c.execute("update users set approved=1 where id=?", (uid,)); c.commit()
s2 = requests.Session(); s2.post(B + "/login", data={"username": "stu_probe_x1", "password": "probe123456"})
for name, u, d in tests:
    r = s2.post(B + u, data=d, allow_redirects=True)
    print("已开通", name, r.status_code, "docx:", r.headers.get("Content-Type", "").startswith("application/vnd"), len(r.content))
# 学员导别人的卷子应 403
other = c.execute("select id from exams where user_id!=? and status='done' limit 1", (uid,)).fetchone()
if other:
    r = s2.post(B + "/export/exam/%d" % other[0])
    print("导别人卷", r.status_code)
print("过期卷访问", s2.get(B + "/exam/" + str(c.execute("select id from exams where status='expired' limit 1").fetchone()[0])).status_code)
