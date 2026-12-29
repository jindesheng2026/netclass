import requests, sqlite3
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("818923 是否误判:", con.execute("select txt_bad from questions where id=818923").fetchone()[0])
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for u in ("/","/teacher","/paper/735734"):
    print(u, s.get("http://127.0.0.1:8000"+u, timeout=30).status_code)
