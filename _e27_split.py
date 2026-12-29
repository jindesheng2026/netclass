# -*- coding: utf-8 -*-
import sqlite3, json, glob, re
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
f = sorted(glob.glob(r"E:\jin\netclass\data\export\题干被解析占用_*.json"))[-1]
o = json.load(open(f, encoding="utf-8"))
ids = [x[0] for x in o["dead"]]
rows = con.execute("select q.id, r.name, r.path from questions q join resources r on r.id=q.resource_id where q.id in (%s)" % ",".join(map(str, ids))).fetchall()
ANS = re.compile(r"(答案|解析|详解|教师版)")
ans = [r for r in rows if ANS.search((r[1] or "") + (r[2] or ""))]
real = [r for r in rows if not ANS.search((r[1] or "") + (r[2] or ""))]
print("源是答案/解析文件（无真题干，只能出池）", len(ans))
print("源是真题卷（可尝试重抽）", len(real))
for r in real[:10]:
    print("  ", r[0], (r[1] or "")[:50])
