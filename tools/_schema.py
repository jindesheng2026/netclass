import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print(c.execute("select sql from sqlite_master where name='pool_block'").fetchone()[0])
