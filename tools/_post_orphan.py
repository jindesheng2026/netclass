import os, requests, sqlite3
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
dbids=set(str(r[0]) for r in con.execute("select id from resources"))
dirs=set(e.name for e in os.scandir(r"E:\jin\netclass\data\media") if e.is_dir())
print("媒体目录数 == 卷数:", len(dirs)==len(dbids), len(dirs), len(dbids))
print("差集:", len(dirs-dbids), len(dbids-dirs))
p=r"E:\jin\netclass\data\media\735459\p735459_009.png"
print("示例图存在:", os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0)
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for u in ("/","/teacher","/paper/735459","/q/1740362","/media/735459/p735459_009.png"):
    print(u, s.get("http://127.0.0.1:8000"+u, timeout=30).status_code)
