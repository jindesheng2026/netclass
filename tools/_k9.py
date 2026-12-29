import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=300);c.text_factory=str
n=c.execute("update questions set kp='' where kp like '% > %' or (kp like '第%章%' and kp not like '% > %')").rowcount
c.commit(); print("回滚",n,"；剩余",c.execute("select count(*) from questions where coalesce(kp,'')<>''").fetchone()[0])
