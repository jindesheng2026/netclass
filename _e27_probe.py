# -*- coding: utf-8 -*-
import sqlite3, re
DB = r"E:\jin\netclass\data\app.db"
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")
con = sqlite3.connect(DB)
rows = con.execute("select id,qtype,stem,coalesce(answer,''),coalesce(analysis,'') from questions").fetchall()
hit = []
for qid, t, st, a, an in rows:
    if not st:
        continue
    m = MK.search(st)
    if m:
        hit.append((qid, t, st, a, an, m.start(), m.group(0)))
buckets = {"head<30%": 0, "30-70%": 0, "tail>70%": 0}
for x in hit:
    r = x[5] / max(1, len(x[2]))
    buckets["head<30%" if r < 0.3 else ("30-70%" if r < 0.7 else "tail>70%")] += 1
print(buckets)
print("标记种类", {k: sum(1 for x in hit if x[6] == k) for k in {x[6] for x in hit}})
for x in [y for y in hit if y[5] / max(1, len(y[2])) < 0.3][:6]:
    print("---- HEAD", x[0], x[6], "ans=", repr(x[3][:20]))
    print("  STEM:", repr(x[2][:140]))
