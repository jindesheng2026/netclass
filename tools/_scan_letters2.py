# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NL = chr(10)
rows = c.execute("select id,resource_id,stem from questions where pickable=1 and stem like ?", ("%" + NL + "、" + NL + "%",)).fetchall()
dun = [(q, r, s) for q, r, s in rows]
# 单字母独占一行
pat = re.compile(r"(?:^|\n)[A-H][ \t]*(?=\n|$)")
rows2 = c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like ? or stem like ?)",
                  ("%" + NL + "A" + NL + "%", "%" + NL + "B" + NL + "%")).fetchall()
let = [(q, r, s) for q, r, s in rows2 if pat.search(s or "")]
print("独立顿号行:", len(dun), "涉及卷", len({r for _, r, _ in dun}))
print("单字母独占行:", len(let), "涉及卷", len({r for _, r, _ in let}))
alls = {}
for q, r, s in dun + let: alls.setdefault(r, set()).add(q)
print("合计去重题", sum(len(v) for v in alls.values()), "涉及卷", len(alls))
# 按卷看是不是整卷性（同卷多题）
top = sorted(alls.items(), key=lambda kv: -len(kv[1]))[:10]
print("每卷命中题数 Top10:", [(r, len(v)) for r, v in top])
# 抽样看形态
print("\n--- 抽样 3 题 ---")
for q, r, s in (dun[:2] + let[:1]):
    print("qid", q, "rid", r)
    print(repr((s or "")[:220]))
