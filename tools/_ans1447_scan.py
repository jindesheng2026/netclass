# -*- coding: utf-8 -*-
"""1,447 条待补答案：按卷聚合，看格式分布"""
import sys, os, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
c.row_factory = sqlite3.Row

rows = [dict(r) for r in c.execute("""
    select qm.id qid, qm.resource_id rid, r.ext, r.name, r.path
    from questions qm join resources r on qm.resource_id=r.id
    where qm.cond_reason='答案误抓题干，已清空待补'""")]
print("待补", len(rows), "题")
vols = {}
for r in rows:
    v = vols.setdefault(r["rid"], {"ext": r["ext"], "n": 0, "path": r["path"], "name": r["name"]})
    v["n"] += 1
print("涉及", len(vols), "卷")
from collections import Counter
print(Counter(v["ext"] for v in vols.values()))
print("\n题量 Top15:")
for rid, v in sorted(vols.items(), key=lambda x: -x[1]["n"])[:15]:
    print("  #%-7d %-4s %2d题  %s" % (rid, v["ext"], v["n"], v["name"][:60]))
print("\n.doc 卷前 10:")
for rid, v in [(k, x) for k, x in vols.items() if x["ext"] == ".doc"][:10]:
    print("  #%-7d %2d题  %s" % (rid, v["n"], v["path"][-70:]))
# 导出
import csv
with open(r"data/export/待补答案_1447_清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["resource_id", "ext", "卷内待补题数", "卷名", "路径"])
    for rid, v in sorted(vols.items(), key=lambda x: (x[1]["ext"], -x[1]["n"])):
        w.writerow([rid, v["ext"], v["n"], v["name"], v["path"]])
print("\n清单 ->", r"data/export/待补答案_1447_清单.csv")
