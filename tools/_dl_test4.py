# -*- coding: utf-8 -*-
import sys, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM users WHERE username='dl_probe_y'"); c.commit()
s = requests.Session()
s.post(B+"/register", data={"username":"dl_probe_y","password":"probe123456","name":"审核探针2","grade":"八年级","role":"student"})
def probe(tag):
    h = s.get(B+"/paper/738828").text
    print(tag, "下载按钮", "下载/打印原卷" in h, "| 导出学生版", "导出 Word · 学生版" in h,
          "| 导出答案版", "导出 Word · 答案版" in h, "| 提示", "开通后就能用" in h)
probe("未审核")
c.execute("UPDATE users SET approved=1 WHERE username='dl_probe_y'"); c.commit()
probe("已开通")
c.execute("DELETE FROM users WHERE username='dl_probe_y'"); c.commit()
print("用户数:", c.execute("SELECT COUNT(*) FROM users").fetchone()[0])
