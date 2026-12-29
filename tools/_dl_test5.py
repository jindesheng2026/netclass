# -*- coding: utf-8 -*-
import sys, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM users WHERE username='dl_probe_z'"); c.commit()
s = requests.Session()
s.post(B+"/register", data={"username":"dl_probe_z","password":"probe123456","name":"探针Z","grade":"八年级","role":"student"})
h = s.get(B+"/calc").text
print("学员 calc:", "下载需老师开通" in h, "| 下载按钮", ">下载<" in h)
c.execute("UPDATE users SET approved=1 WHERE username='dl_probe_z'"); c.commit()
h2 = s.get(B+"/calc").text
print("开通后 calc:", ">下载<" in h2)
c.execute("DELETE FROM users WHERE username='dl_probe_z'"); c.commit()
t = requests.Session(); t.post(B+"/login", data={"username":"web_t","password":"zhycsz59"})
print("老师 calc:", t.get(B+"/calc").status_code, "| aids:", t.get(B+"/teacher/aids").status_code if True else "")
print("用户数:", c.execute("SELECT COUNT(*) FROM users").fetchone()[0])
