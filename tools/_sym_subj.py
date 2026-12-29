# -*- coding: utf-8 -*-
"""可修清单按科目拆；并统计 ³/¸/′/·/÷ 等在 Symbol 字体下的量"""
import os, json, collections, sqlite3
os.chdir(r"E:\jin\netclass")
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
subj = {}
for rid in {x["rid"] for x in d["changes"]}:
    r = c.execute("SELECT subject FROM resources WHERE id=?", (rid,)).fetchone()
    subj[rid] = r["subject"] if r else "?"
g = collections.Counter()
for x in d["changes"]:
    g[(subj[x["rid"]], x["ch"])] += 1
print("可修 卷×字符 按科目:")
for k, v in g.most_common():
    print("  ", k[0], k[1], v)
nons = [x["rid"] for x in d["changes"] if subj[x["rid"]] != "数学"]
print("\n非数学可修卷:", len(nons))
for rid in nons[:15]:
    r = c.execute("SELECT name FROM resources WHERE id=?", (rid,)).fetchone()
    print("  ", rid, subj[rid], r["name"][:40], [(x["ch"]) for x in d["changes"] if x["rid"] == rid])
