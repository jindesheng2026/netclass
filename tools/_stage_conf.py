# -*- coding: utf-8 -*-
"""盘点 stage/grade/目录 三者不一致的资源"""
import os, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
conf = collections.Counter()
rows = []
for r in c.execute("SELECT id, name, path, stage, grade, subject FROM resources"):
    st, g, p = (r["stage"] or ""), (r["grade"] or ""), (r["path"] or "")
    gs = "小学" if g in ("一年级","二年级","三年级","四年级","五年级","六年级") else (
         "初中" if g in ("七年级","八年级","九年级") else ("高中" if g in ("高一","高二","高三") else ""))
    d = "高中" if "高中" in p else ("初中" if "初中" in p else ("小学" if "小学" in p else ""))
    if gs and st and gs != st:
        conf["stage≠grade学段: %s/%s" % (st, g)] += 1
    if d and gs and d != gs:
        conf["目录≠grade学段: 目录%s grade%s" % (d, gs)] += 1
        if len(rows) < 3000:
            rows.append({"rid": r["id"], "name": r["name"], "grade": g, "stage": st, "dir": d, "path": p})
print("总卷", c.execute("select count(*) from resources").fetchone()[0])
for k, v in conf.most_common(20):
    print("  %-40s %d" % (k, v))
import json
json.dump(rows, open(r"data\_stage_conf.json", "w", encoding="utf-8"), ensure_ascii=False)
print("目录≠grade 明细", len(rows), "-> data\\_stage_conf.json")
for x in rows[:10]:
    print("  #%d %s | grade=%s dir=%s" % (x["rid"], x["name"][:50], x["grade"], x["dir"]))
