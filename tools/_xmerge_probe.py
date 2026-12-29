# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select id, resource_id, seq, stem, options, answer, analysis
                    from questions where pickable=1 and resource_id in
                    (select id from resources where parse_status='ok' order by id limit 5000)""").fetchall()
print("样本题", len(rows))
byrid = collections.defaultdict(list)
for r in rows: byrid[r[1]].append(r)
norm = lambda s: re.sub(r"\s+", "", s or "")
hit = []
for rid, lst in byrid.items():
    lst.sort(key=lambda x: x[2] or 0)
    for i in range(len(lst) - 1):
        a, b = lst[i], lst[i + 1]
        if (b[2] or 0) - (a[2] or 0) != 1: continue
        key = norm(b[3])[:18]
        if len(key) < 12: continue
        blob = norm(a[3]) + "||" + norm(a[4]) + "||" + norm(a[5]) + "||" + norm(a[6])
        if key in blob:
            where = "stem" if key in norm(a[3]) else ("opts" if key in norm(a[4]) else ("ans" if key in norm(a[5]) else "analysis"))
            hit.append((rid, a[0], b[0], a[2], b[2], where, norm(a[3])[-40:], norm(b[3])[:40]))
print("命中", len(hit), "对，卷数", len(set(h[0] for h in hit)))
print(collections.Counter(h[5] for h in hit))
for h in hit[:6]:
    print("\n rid %s  q%s(prev) -> q%s" % (h[0], h[1], h[2]), "落点:", h[5])
    print("  A 尾:", repr(h[6])); print("  B 头:", repr(h[7]))
