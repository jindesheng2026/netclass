import requests, sqlite3
s = requests.Session()
print("login", s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20).status_code)
for u in ("/", "/teacher", "/teacher/review", "/paper/733674"):
    x = s.get("http://127.0.0.1:8000"+u, timeout=30)
    print(u, x.status_code, len(x.text))
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("teacher 页题数显示：", "1,144,173" in s.get("http://127.0.0.1:8000/teacher", timeout=30).text)
con.close()
