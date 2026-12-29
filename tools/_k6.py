import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=180);c.text_factory=str
rows=c.execute("""select r.id,r.name,r.edition,q.kp,count(*) 
 from questions q join resources r on r.id=q.resource_id
 where q.kp like '% > %' group by r.id order by random() limit 30""").fetchall()
for i,(rid,nm,ed,kp,n) in enumerate(rows,1):
    print("%2d 卷%-6s %-42s|%s| %s"%(i,rid,(nm or "?")[:40],(ed or "")[:4],kp))
