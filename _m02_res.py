# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print([r[1] for r in c.execute("PRAGMA table_info(resources)")])
r = c.execute("select * from resources where id=733156").fetchone()
print(r)
print()
# 同卷同题前后题
for row in c.execute("select id,seq,substr(stem,1,60),qtype from questions where resource_id=733156 order by seq").fetchall():
    print(row)
