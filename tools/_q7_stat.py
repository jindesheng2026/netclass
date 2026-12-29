# -*- coding: utf-8 -*-
import json, re, os, csv, sqlite3, collections
os.chdir(r"E:\jin\netclass")
data = json.load(open(r"data\backup\q7_20261208_130846_stem.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
B = data["B"]
noimg = [x for x in B if "【IMG:" not in x["new"]]
tux = [x for x in noimg if re.search("如图|如下图|下图|右图|上图|见图", x["new"])]
print("B 摘图后已无任何图的题", len(noimg), "| 其中题干提到如图/下图的", len(tux))
print("示例:", [(x["qid"], x["new"][:60]) for x in tux[:3]])
print("摘后不足 10 字跳过的", len(data["emptied"]))
for e in data["emptied"][:4]:
    print("  #%d %r" % (e["qid"], e["old"][:80]))

# 每卷抽 10 题样例清单
allx = []
for key in ("A", "B"):
    for x in data[key]:
        allx.append(x)
byrid = collections.defaultdict(list)
for x in allx:
    byrid[x["rid"]].append(x)
import random
random.seed(2026)
rows = []
for rid, lst in byrid.items():
    pick = lst if len(lst) <= 10 else random.sample(lst, 10)
    r = c.execute("SELECT name, subject FROM resources WHERE id=?", (rid,)).fetchone()
    for x in pick:
        rows.append({"rid": rid, "卷名": r["name"] if r else "", "学科": r["subject"] if r else "",
                     "类型": "A裁图" if ("h" in x and "old" not in x) else "B摘图",
                     "qid": x["qid"], "图": x.get("fn", "+".join(x.get("fns", []))),
                     "原": ("%dx%d" % (x["w"], x["h"]) if "w" in x else ""),
                     "裁后y": x.get("cut", "")})
p = r"data\export\题干图含答案_每卷抽10题_20261208.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["rid", "卷名", "学科", "类型", "qid", "图", "原", "裁后y"])
    w.writeheader(); w.writerows(rows)
print("每卷抽 10 题清单：%s（%d 行 / %d 卷）" % (p, len(rows), len(byrid)))
c.close()
