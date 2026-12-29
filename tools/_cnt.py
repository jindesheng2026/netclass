# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = "select count(*), count(distinct resource_id) from questions where pickable=1 and stem like '%\\_p%\\_%.png%' escape '\\'"
print("池内 _p数字_ 图题:", c.execute(q).fetchone())
q2 = "select id,resource_id,stem from questions where pickable=1 and stem like '%\\_p%\\_%.png%' escape '\\' limit 5"
for r in c.execute(q2): print(r)
