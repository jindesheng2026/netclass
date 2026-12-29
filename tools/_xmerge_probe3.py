# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rids = [r[0] for r in c.execute("select id from resources where parse_status='parsed' order by id limit 5000").fetchall()]
rows = c.execute("select id, resource_id, seq, stem, options, answer, analysis from questions where pickable=1 and resource_id in (%s)" % ",".join(map(str, rids))).fetchall()
byrid = collections.defaultdict(list)
for r in rows: byrid[r[1]].append(r)
norm = lambda s: re.sub(r"\s+", "", s or "")
def real(t): return sum(1 for ch in t if ch.isalnum() or ch in "，。、（）()：；")
hit = []
for rid, lst in byrid.items():
    lst.sort(key=lambda x: x[2] or 0)
    for i in range(len(lst) - 1):
        a, b = lst[i], lst[i + 1]
        if (b[2] or 0) - (a[2] or 0) != 1: continue
        nb = norm(b[3])
        if real(nb[:22]) < 14: continue
        key = nb[:22]
        na = norm(a[3])
        for slot, txt in (("stem", na), ("opts", norm(a[4])), ("ans", norm(a[5])), ("analysis", norm(a[6]))):
            if key in txt:
                hit.append((rid, a[0], b[0], a[2], b[2], slot, na[-45:], nb[:45]))
                break
print("样本", len(rows), "命中", len(hit), "对，卷", len(set(h[0] for h in hit)))
print(collections.Counter(h[5] for h in hit))
for h in hit[:8]:
    print("\n rid %s qid %s->%s seq%s->%s [%s]" % (h[0], h[1], h[2], h[3], h[4], h[5]))
    print("  A 尾:", repr(h[6])); print("  B 头:", repr(h[7]))
