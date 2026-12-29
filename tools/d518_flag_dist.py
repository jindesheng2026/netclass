# -*- coding: utf-8 -*-
import sqlite3, collections
con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row

# 在池题 id 集合
pool = {r[0] for r in con.execute("SELECT id FROM questions WHERE pickable=1")}
print("在池", len(pool))

# flags 分布（只统计在池）
rows = con.execute("SELECT qid,flag,sev,active,source FROM quality_flags").fetchall()
stat = collections.defaultdict(lambda: collections.Counter())
for x in rows:
    if x["qid"] not in pool:
        continue
    active = x["active"]
    stat[x["flag"]][(x["sev"], active)] += 1

print("--- 在池 quality_flags 按 flag / sev / active ---")
for flag, c in sorted(stat.items(), key=lambda kv: -sum(kv[1].values())):
    total = sum(c.values())
    parts = ", ".join("sev%s act%s=%s" % (sev, act, n) for (sev, act), n in sorted(c.items()))
    print("  %-22s 总%s  [%s]" % (flag, total, parts))

# 题级：一个在池题挂了几条 active 标
active_by_q = collections.defaultdict(list)
for x in rows:
    if x["qid"] in pool and x["active"] == 1:
        active_by_q[x["qid"]].append((x["flag"], x["sev"]))
print("--- 挂 active=1 标的在池题数:", len(active_by_q))
con.close()
