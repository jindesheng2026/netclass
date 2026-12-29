import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
cur.execute("update questions set qtype='choice' where resource_id=738486 and seq between 1 and 8")
cur.execute("update questions set qtype='fill' where resource_id=738486 and seq between 9 and 18")
cur.execute("update questions set qtype='solve' where resource_id=738486 and seq between 19 and 25")
c.commit()
print([r for r in cur.execute("select qtype,count(*) from questions where resource_id=738486 group by qtype")])
