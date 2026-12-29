import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=300);c.text_factory=str
print("--- 卷16175 修正验证")
for r in c.execute("select distinct q.kp,r.name from questions q join resources r on r.id=q.resource_id where r.id=16175"): print(r)
print("--- 再抽20卷")
for i,(rid,nm,ed,kp) in enumerate(c.execute("""select r.id,r.name,r.edition,min(q.kp) from questions q join resources r on r.id=q.resource_id
 where q.kp like '% > %' or (q.kp like '第%章%' and q.kp not like '% > %') group by r.id order by random() limit 20""").fetchall(),1):
    print("%2d 卷%-6s %-38s|%s| %s"%(i,rid,(nm or "?")[:36],(ed or "")[:4],kp))
