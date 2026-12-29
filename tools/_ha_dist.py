# -*- coding: utf-8 -*-
import sqlite3, json, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
roll = json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"]
roll = list(dict.fromkeys(roll))
print("错挂题", len(roll))
ph = ",".join("?"*len(roll))
rows = c.execute("select q.id, q.resource_id from questions q where q.id in (%s)" % ph, roll).fetchall()
byrid = collections.defaultdict(list)
for qid, rid in rows: byrid[rid].append(qid)
print("涉及卷", len(byrid))
# 每卷：候选数（本题集涉及该卷的候选）、错挂数、卷内总题数
stats = []
for rid, qs in byrid.items():
    tot = c.execute("select count(*) from questions where resource_id=? and pickable=1", (rid,)).fetchone()[0]
    stats.append((rid, len(qs), tot, len(qs)/tot if tot else 0))
hi = [s for s in stats if s[3] >= 1/3]
print("错挂占比>=1/3 的卷", len(hi), "涉及题", sum(s[1] for s in hi), "整卷题量", sum(s[2] for s in hi))
print("占比<1/3 的卷", len(stats)-len(hi), "错挂题", sum(s[1] for s in hi.__class__([])) if False else sum(s[1] for s in stats if s[3]<1/3))
print("分布样例(占比高):", [(s[0], s[1], s[2], round(s[3],2)) for s in sorted(hi, key=lambda x:-x[3])[:8]])
print("分布样例(占比低):", [(s[0], s[1], s[2], round(s[3],2)) for s in sorted([x for x in stats if x[3]<1/3], key=lambda x:-x[3])[:8]])
json.dump({str(k): v for k, v in byrid.items()}, open(r"E:\jin\netclass\data\export\_ha_byrid.json","w"), ensure_ascii=False)
