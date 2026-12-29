import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=300);c.text_factory=str
q="""select r.id,r.name,r.edition,q.kp,count(*) from questions q join resources r on r.id=q.resource_id
 where q.kp like '% > %' or (q.kp like '第%章%' and q.kp not like '%,%') group by r.id order by random() limit 30"""
for i,(rid,nm,ed,kp,n) in enumerate(c.execute(q).fetchall(),1):
    print("%2d 卷%-6s %-40s|%s| %s"%(i,rid,(nm or "?")[:38],(ed or "")[:4],kp))
print("---汇总")
print("章级卷",c.execute("select count(distinct resource_id) from questions where kp like '第%章%' and kp not like '% > %'").fetchone()[0])
print("节级卷",c.execute("select count(distinct resource_id) from questions where kp like '% > %'").fetchone()[0])
