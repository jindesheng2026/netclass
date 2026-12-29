import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); 
r=c.execute("select name from sqlite_master where type='table' and name like '%setting%'").fetchall(); print(r)
