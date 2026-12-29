# -*- coding: utf-8 -*-
import sys, sqlite3, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
e = S.post("http://127.0.0.1:8000/export/paper/680")
print("导出 Word:", e.status_code, len(e.content), "字节")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
k = c.execute("delete from paper_drafts where id=680 and user_id=845").rowcount
c.commit()
print("清理测试草稿:", k, "剩:", c.execute("select id from paper_drafts").fetchall())
