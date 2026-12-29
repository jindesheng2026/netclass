# -*- coding: utf-8 -*-
import sqlite3, json, glob, re
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
f = sorted(glob.glob(r"E:\jin\netclass\data\export\题干被解析占用_*.json"))[-1]
o = json.load(open(f, encoding="utf-8"))
ids = [x[0] for x in o["dead"]]
print("dead", len(ids), f)
cnt = con.execute("select count(distinct resource_id) from questions where id in (%s)" % ",".join(map(str, ids))).fetchone()[0]
print("涉及卷", cnt)
rows = con.execute("select r.id, r.name, r.path, count(*) from questions q join resources r on r.id=q.resource_id where q.id in (%s) group by r.id order by 4 desc limit 12" % ",".join(map(str, ids))).fetchall()
for r in rows:
    print(r[3], r[0], (r[1] or "")[:40], "|", (r[2] or "")[-60:])
