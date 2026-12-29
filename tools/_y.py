import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=180);c.text_factory=str
n1=c.execute("select count(*) from questions where stem like '%°%'").fetchone()[0]
n2=c.execute("select count(*) from questions where pickable=0 and stem like '%°%'").fetchone()[0]
n3=c.execute("select count(*) from questions where pickable=0").fetchone()[0]
print("题干含°：%d 题，其中池外 %d 题；池外总数 %d"%(n1,n2,n3))
