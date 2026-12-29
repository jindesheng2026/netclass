import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print(c.execute("select sql from sqlite_master where name='settings'").fetchone()[0])
for r in c.execute("select * from settings limit 30"): print(r)
