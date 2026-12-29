import sqlite3, requests
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("孤儿题:", con.execute("select count(*) from questions q left join resources r on q.resource_id=r.id where r.id is null").fetchone()[0])
print("空卷:", con.execute("select count(*) from resources where question_count=0").fetchone()[0])
print("txt_bad 残留:", con.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
for r in con.execute("""select r.subject, count(*) n, sum(q.pickable) p from questions q join resources r
     on q.resource_id=r.id group by r.subject order by n desc limit 6"""):
    print("  %s 总%d 可组卷%d" % (r[0], r[1], r[2]))
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for u in ("/","/teacher","/paper/735734","/paper/735459","/q/1932615"):
    print(u, s.get("http://127.0.0.1:8000"+u, timeout=30).status_code)
