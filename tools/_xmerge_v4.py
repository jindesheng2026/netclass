# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.options, q.answer, q.analysis, r.name
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.parse_status in ('parsed','noanswer')""").fetchall()
norm = lambda s: re.sub(r"\s+", "", s or "")
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
strip_src = lambda s: SRC.sub("", s or "", count=1)
real = lambda t: sum(1 for ch in t if ch.isalnum())
byrid = collections.defaultdict(list)
for r in rows: byrid[r[1]].append(r)
out = []
for rid, lst in byrid.items():
    lst.sort(key=lambda x: x[2] or 0)
    name = lst[0][7]
    for i in range(len(lst) - 1):
        a, b = lst[i], lst[i + 1]
        if (b[2] or 0) - (a[2] or 0) != 1: continue
        nb = norm(strip_src(b[3]))
        na = norm(a[3])
        if not nb or not na: continue
        best = 0
        for L in (30, 24, 18):
            k = nb[:L]
            if real(k) < L * 0.7: continue
            p = na.rfind(k)
            if p >= 0 and p >= len(na) * 0.5 and p < len(na):
                best = L; pos = p; break
        if best:
            out.append([rid, name, a[0], b[0], a[2], b[2], best, pos, len(na), na[max(0, pos-42):pos], nb[:42]])
print("多档命中", len(out), "对，卷", len(set(o[0] for o in out)), flush=True)
print("重叠长度分布", collections.Counter(o[5] for o in out), flush=True)
p = r"E:\jin\netclass\data\export\跨题合并_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷id","卷名","前题id","后题id","前seq","后seq","重叠字数","切点","题干长","切点前文","被吞内容"])
    w.writerows(out)
print("->", p, flush=True)
