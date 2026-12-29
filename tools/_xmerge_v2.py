# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.options, q.answer, q.analysis, r.name
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.parse_status in ('parsed','noanswer')""").fetchall()
print("全量题", len(rows), flush=True)
norm = lambda s: re.sub(r"\s+", "", s or "")
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
def strip_src(s):
    return SRC.sub("", s or "", count=1)
def real(t): return sum(1 for ch in t if ch.isalnum())
byrid = collections.defaultdict(list)
for r in rows: byrid[r[1]].append(r)
print("卷", len(byrid), flush=True)
out = []; kind = collections.Counter()
for rid, lst in byrid.items():
    lst.sort(key=lambda x: x[2] or 0)
    name = lst[0][7]
    for i in range(len(lst) - 1):
        a, b = lst[i], lst[i + 1]
        if (b[2] or 0) - (a[2] or 0) != 1: continue
        nb = norm(strip_src(b[3]))
        if real(nb[:24]) < 16: continue
        key = nb[:24]
        for slot, raw in (("题干", a[3]), ("选项", a[4]), ("答案", a[5]), ("解析", a[6])):
            t = norm(raw)
            pos = t.find(key)
            if pos >= 0 and pos >= len(t) * 0.45:   # 必须落在尾部
                kind[slot] += 1
                out.append([rid, name, a[0], b[0], a[2], b[2], slot, pos, len(t), t[max(0, pos-45):pos], key[:45]])
                break
print("命中", len(out), "对，卷", len(set(o[0] for o in out)), dict(kind), flush=True)
p = r"E:\jin\netclass\data\export\跨题合并_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷id","卷名","前题id","后题id","前seq","后seq","落点","切点","原长","切点前文","被吞内容"])
    w.writerows(out)
print("->", p, len(out), flush=True)
