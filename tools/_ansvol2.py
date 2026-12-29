# -*- coding: utf-8 -*-
import sqlite3, csv, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案型题干_20261205.csv", encoding="utf-8-sig")))
rids = sorted(set(int(r["卷id"]) for r in rows))
print("涉及卷", len(rids))
bad = []
for rid in rids:
    nm, tot, ans = c.execute("select name, question_count, answer_count from resources where id=?", (rid,)).fetchone()
    miss = c.execute("select count(*) from questions where resource_id=? and stem like '%题干缺失%'", (rid,)).fetchone()[0]
    pick = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
    rate = miss / tot if tot else 0
    print("  rid%-6s 题%-3s 缺题干%-3s(%.0f%%) 可出%-3s %s" % (rid, tot, miss, rate*100, pick, nm[:38]))
    if rate >= 0.5: bad.append(rid)
print("\n整卷废（缺题干≥50%）:", len(bad), bad)
