# -*- coding: utf-8 -*-
import sys, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM users WHERE username='dl_probe_x'"); c.commit()
s = requests.Session()
s.post(B+"/register", data={"username":"dl_probe_x","password":"probe123456","name":"审核探针","grade":"八年级","role":"student"})
h = s.get(B+"/paper/738828").text
print("登录成功(含姓名):", "审核探针" in h)
def probe(tag, hh):
    print(tag, "| 下载按钮", "下载/打印原卷" in hh, "| 导出按钮", "导出 Word" in hh,
          "| 解析按钮", "重新解析" in hh, "| 提示", "账号审核" in hh)
probe("未审核", h)
print("未审核 GET下载:", s.get(B+"/download/738828", allow_redirects=False).status_code,
      "POST解析:", s.post(B+"/paper/738828/parse", allow_redirects=False).status_code)
c.execute("UPDATE users SET approved=1 WHERE username='dl_probe_x'"); c.commit()
h2 = s.get(B+"/paper/738828").text
probe("已开通", h2)
print("已开通 GET下载:", s.get(B+"/download/738828").status_code,
      "POST解析:", s.post(B+"/paper/738828/parse", allow_redirects=False).status_code)
c.execute("DELETE FROM users WHERE username='dl_probe_x'"); c.commit()
print("清理后用户数:", c.execute("SELECT COUNT(*) FROM users").fetchone()[0])
