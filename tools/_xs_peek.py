# -*- coding: utf-8 -*-
import sys, sqlite3, csv, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rows = list(csv.reader(open(r"E:\jin\netclass\data\export\跨科错配_候选_宽_20261206.csv", encoding="utf-8-sig")))[1:]
seen = {}
for rid, name, own, osub, qn, o, ov, ev, grade, path in rows:
    key = (name, own)
    if key in seen: continue
    seen[key] = (rid, name, own, osub, int(qn), int(o), int(ov), ev, grade)
print("去重后", len(seen), "份")
sup = [v for v in seen.values() if v[6] >= 0.5*max(v[4],1) or v[5] == 0]
print("其中『他科占比≥50% 或 本学科零命中』", len(sup), "份，逐份看题：\n")
for rid, name, own, osub, qn, o, ov, ev, grade in sorted(sup, key=lambda x: -x[6]):
    q = c.execute("SELECT stem FROM questions WHERE resource_id=? AND stem<>'' ORDER BY LENGTH(stem) DESC LIMIT 2", (int(rid),)).fetchall()
    txt = " / ".join((r["stem"] or "")[:80].replace("\n"," ") for r in q)
    print(f"[{rid}] 标{own}→{osub} 题{qn} 本{o} 他{ov} ({100*ov/max(qn,1):.0f}%) {grade} | {name[:34]}")
    print(f"    证据:{ev[:46]}")
    print(f"    题干:{txt[:150]}")
