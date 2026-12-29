# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for rid in (735208, 39846, 733856, 53131):
    r = c.execute("select path, ext, name from resources where id=?", (rid,)).fetchone()
    print(rid, r[1], r[0])
    qs = c.execute("select id, seq, substr(stem,1,60) from questions where resource_id=? order by seq limit 4", (rid,)).fetchall()
    for q in qs: print("   ", q)
