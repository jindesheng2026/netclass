# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
ids = [r[0] for r in c.execute("select id from questions where resource_id=36864")]
print('卷36864 题', ids)
for t in ('_d445_bak', '_d445b_bak'):
    hits = c.execute("select id,field from %s where id in (select id from questions where resource_id=36864)" % t).fetchall()
    print(t, hits)
print(c.execute("select id,has_answer,pickable,is_final,length(answer) from questions where resource_id=36864").fetchall())
