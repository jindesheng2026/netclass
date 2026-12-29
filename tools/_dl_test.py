# -*- coding: utf-8 -*-
import sys, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
def sess(u, p):
    s = requests.Session(); s.post(B+"/login", data={"username":u,"password":p}); return s
# 1 老师
t = sess("web_t","zhycsz59")
r = t.get(B+"/download/738828"); print("老师下载:", r.status_code, len(r.content)//1024, "KB")
# 2 已审核学员
s1 = sess("huanghaoran","123456")
r = s1.get(B+"/download/738828"); print("已审核学员下载:", r.status_code, len(r.content)//1024, "KB")
# 3 新建未审核账号
reg = requests.Session()
reg.post(B+"/register", data={"username":"dl_probe_1206","password":"probe123456","name":"下载探针","grade":"八年级","role":"student"})
print("未审核 /paper:", reg.get(B+"/paper/738828").status_code,
      "| /download:", reg.get(B+"/download/738828", allow_redirects=False).status_code,
      "| 跟随:", reg.get(B+"/download/738828", allow_redirects=True).status_code,
      "| 提示出现:", "账号审核" in reg.get(B+"/download/738828", allow_redirects=True).text)
print("未审核 导出Word:", reg.post(B+"/export/paper/738828?answers=0", allow_redirects=False).status_code)
# 4 清理探针
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM users WHERE username='dl_probe_1206'"); c.commit()
print("探针已删，剩余用户:", c.execute("SELECT COUNT(*) FROM users").fetchone()[0])
