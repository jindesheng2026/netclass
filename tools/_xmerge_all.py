# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.options, q.answer, q.analysis, r.name
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.parse_status in ('parsed','noanswer')""").fetchall()
print("全量题", len(rows), flush=True)
norm = lambda s: re.sub(r"\s+", "", s or "")
def real(t): return sum(1 for ch in t if ch.isalnum())
byrid = collections.defaultdict(list)
for r in rows: byrid[r[1]].append(r)
print("卷", len(byrid), flush=True)
out = []; kindcnt = collections.Counter()
for rid, lst in byrid.items():
    lst.sort(key=lambda x: x[2] or 0)
    name = lst[0][7]
    for i in range(len(lst) - 1):
        a, b = lst[i], lst[i + 1]
        if (b[2] or 0) - (a[2] or 0) != 1: continue
        nb, na = norm(b[3]), norm(a[3])
        slot = None
        k22, k30 = nb[:22], nb[:30]
        if real(k22) >= 14 and k22 in na: slot = "题干吞下题开头"
        elif real(k22) >= 14 and k22 in norm(a[4]): slot = "选项吞下题开头"
        elif real(k22) >= 14 and k22 in norm(a[6]): slot = "解析吞下题开头"
        elif real(k30) >= 20 and k30 in norm((a[5] or "") + (a[6] or "")): slot = "答案区吞下题"
        if slot:
            kindcnt[slot] += 1
            out.append([rid, name, a[0], b[0], a[2], b[2], slot, na[-50:], nb[:50]])
print("命中", len(out), "对，卷", len(set(o[0] for o in out)), dict(kindcnt), flush=True)
p = r"E:\jin\netclass\data\export\跨题合并_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["卷id","卷名","前题id","后题id","前seq","后seq","类型","前题尾部","后题开头"])
    w.writerows(out)
print("->", p, len(out), flush=True)
