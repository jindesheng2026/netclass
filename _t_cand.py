# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.execute('PRAGMA busy_timeout=300000')
for rid in (737572, 737941):
    r = c.execute("select count(*), sum(case when coalesce(images,'')<>'' then 1 else 0 end), "
                  "sum(case when instr(stem,'√')>0 then 1 else 0 end) "
                  "from questions where resource_id=?", (rid,)).fetchone()
    print(rid, r)
row = c.execute("select id,seq,images,stem from questions where id=1943475").fetchone()
print(row)
