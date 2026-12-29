import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("select id,resource_id,seq,answer,images from _q44_bak order by id limit 12").fetchall()
for r in rows: print(tuple(r))
