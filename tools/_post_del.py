import sqlite3, requests, os
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("孤儿题(卷已删):", con.execute("select count(*) from questions q left join resources r on q.resource_id=r.id where r.id is null").fetchone()[0])
print("空卷:", con.execute("select count(*) from resources where question_count=0").fetchone()[0])
ids=[r[0] for r in con.execute("select id from resources limit 1")]
media=set(os.listdir(r"E:\jin\netclass\data\media"))
dbids=set(str(r[0]) for r in con.execute("select id from resources"))
print("媒体目录:", len(media), "孤儿媒体:", len(media-dbids))
print("#1932615 在库:", con.execute("select count(*) from questions where id=1932615").fetchone()[0])
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for u in ("/","/teacher","/paper/735734","/paper/735459","/q/1932615"):
    print(u, s.get("http://127.0.0.1:8000"+u, timeout=30).status_code)
