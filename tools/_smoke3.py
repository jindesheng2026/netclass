import requests, sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for u in ["/practice/build", "/drill", "/challenge"]:
    print(u, s.get("http://127.0.0.1:8000"+u).status_code)
import pick_rules
c = sqlite3.connect(r"data\app.db")
where = " and ".join(pick_rules.QUERY_WHERE)
n = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where " + where +
              " and trim(r.subject)='数学' and r.grade like '%八%' and q.qtype='choice'").fetchone()[0]
print("数学 八年级 选择题 可抽:", n)
