# -*- coding: utf-8 -*-
import sys, csv
sys.stdout.reconfigure(encoding="utf-8")
rows = list(csv.reader(open(r"E:\jin\netclass\data\export\跨科错配_候选_宽_20261206.csv", encoding="utf-8-sig")))[1:]
seen = {}
for rid, name, own, osub, qn, o, ov, ev, grade, path in rows:
    key = (name, own)
    if key in seen: continue
    seen[key] = (rid, name, own, osub, int(qn), int(o), int(ov), ev, grade)
rest = [v for v in seen.values() if not (v[6] >= 0.5*max(v[4],1) or v[5] == 0)]
print("剩余", len(rest), "份（本学科词有命中，多数应是跨学科实践/情境题）：")
for rid, name, own, osub, qn, o, ov, ev, grade in sorted(rest, key=lambda x: -x[6]):
    print(f"[{rid}] 标{own}→{osub} 题{qn} 本{o} 他{ov} ({100*ov/max(qn,1):.0f}%) | {name[:44]} | {ev[:34]}")
