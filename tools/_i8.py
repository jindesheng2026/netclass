import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); 
for r in c.execute("select seq,images,length(coalesce(analysis,'')) from questions where resource_id=738486 order by seq"): print(r)
