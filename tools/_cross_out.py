# -*- coding: utf-8 -*-
"""把 _cross_parse.json 的 A 类落成两张清单 CSV"""
import os, json, csv, sqlite3, collections
os.chdir(r"E:\jin\netclass")
J = json.load(open(r"data\_cross_parse.json", encoding="utf-8"))
A = J["A"]

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
nm = {}
for r in c.execute("SELECT id, name, path FROM resources"):
    nm[r["id"]] = (r["name"], r["path"])

cnt = collections.Counter(x["rid"] for x in A)
rows = []
for x in A:
    n_, p_ = nm.get(x["rid"], ("", ""))
    rows.append({
        "卷id": x["rid"], "卷名": n_ or "", "卷内命中题数": cnt[x["rid"]],
        "题id": x["id"], "seq": x["seq"], "解析开头题号": x["head_no"], "偏移": ("%+d" % x["delta"]),
        "题干摘要": (x["stem"] or "").replace("\n", " ")[:56],
        "解析摘要": (x["an"] or "").replace("\n", " ")[:72],
        "路径": p_ or "",
    })
rows.sort(key=lambda x: (-x["卷内命中题数"], x["卷id"], x["seq"]))

p1 = r"data\export\解析串题_逐题清单.csv"
with open(p1, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

multi = [r for r in rows if r["卷内命中题数"] >= 2]
p2 = r"data\export\解析串题_整卷错位卷.csv"
with open(p2, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(multi)

print("逐题清单 %d 条 -> %s" % (len(rows), p1))
print("整卷错位（≥2 题命中）%d 条 / %d 卷 -> %s" % (len(multi), len({r['卷id'] for r in multi}), p2))
print("单点命中 %d 卷" % (len([k for k, v in cnt.items() if v == 1])))
