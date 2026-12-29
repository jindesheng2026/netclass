# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
have = set(r[0] for r in c.execute("select distinct rid from golden_base"))
cur = set(r[0] for r in c.execute("select distinct resource_id from questions where pickable=1"))
diff = cur - have
print('可抽卷不在基线：', len(diff), list(diff)[:6])
for rid in list(diff)[:2]:
    r = c.execute("select id,sub,seq,pickable from questions where resource_id=? order by seq limit 3", (rid,)).fetchall()
    print(rid, c.execute("select count(*) from questions where resource_id=?", (rid,)).fetchone(), r)
missing = have - cur
print('基线卷当前无可抽题：', len(missing))
