import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=300);c.text_factory=str
n=c.execute("update questions set kp='' where kp like '% > %'").rowcount
c.commit()
print("回滚",n,"条；剩余带kp",c.execute("select count(*) from questions where coalesce(kp,'')<>''").fetchone()[0])
