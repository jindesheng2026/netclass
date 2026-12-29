import sys, requests, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for u in ["/teacher", "/teacher/review", "/teacher/users"]:
    r = s.get("http://127.0.0.1:8000" + u)
    print(u, r.status_code, len(r.text))
c = sqlite3.connect(r"data\app.db")
print("ingest_pending 状态:", c.execute("select status,count(*) from ingest_pending group by status").fetchall())
