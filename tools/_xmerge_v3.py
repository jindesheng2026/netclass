# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.options, q.answer, q.analysis, r.name
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.parse_status in ('parsed','noanswer')""").fetchall()
print("全量题", len(rows), flush=True)
norm = lambda s: re.sub(r"\s+", "", s or "")
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
strip_src = lambda s: SRC.sub("", s or "", count=1)
real = lambda t: sum(1 for ch in t if ch.isalnum())
DONE = re.compile(r"（\s*）|\(\s*\)|_{2,}|【IMG:|．$|。$")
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
        na = norm(a[3]); pos = na.find(key)
        if pos < 0 or pos < len(na) * 0.35: continue
        head = a[3][:pos] if a[3] else ""
        if not DONE.search(head): continue          # 切点前必须已是完整题
        if re.match(r"^\s*(解|答|分析|解析|证明)\s*[:：]", head): continue
        kind["题干"] += 1
        out.append([rid, name, a[0], b[0], a[2], b[2], "题干", pos, len(na), head[-45:], key[:45]])
print("题干类命中", len(out), "对，卷", len(set(o[0] for o in out)), flush=True)
p = r"E:\jin\netclass\data\export\跨题合并_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷id","卷名","前题id","后题id","前seq","后seq","落点","切点","题干长","切点前文","被吞内容"])
    w.writerows(out)
print("->", p, flush=True)
