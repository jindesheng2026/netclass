import sys, re, requests, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
r = s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, allow_redirects=True)
print("login", r.status_code, r.url)
p = s.get("http://127.0.0.1:8000/teacher/users")
print("page", p.status_code, "含待确认", "待确认" in p.text)
# 找到 893 那一行的按钮
m = re.search(r'<input type="hidden" name="uid" value="893">.*?</form>', p.text, re.S)
print("893 表单:", re.sub(r'\s+',' ', m.group(0))[:300] if m else "未找到")
r2 = s.post("http://127.0.0.1:8000/teacher/users", data={"uid":"893","act":"ok"}, allow_redirects=True)
print("post ok ->", r2.status_code, r2.url, "已开通用" , "已开通这个账号" in r2.text)
c = sqlite3.connect(r"data\app.db")
print("db approved(893) =", c.execute("select approved from users where id=893").fetchone())
