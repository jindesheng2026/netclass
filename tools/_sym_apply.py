# -*- coding: utf-8 -*-
"""落地：£→≤（数学+物理，样本 8/8 正确）；¹→≠（仅数学，物理有分数拆行残留会误伤）
用法：python _sym_apply.py [--write]
"""
import os, sys, json, datetime, collections, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

plan = []
for x in d["changes"]:
    r = c.execute("SELECT subject FROM resources WHERE id=?", (x["rid"],)).fetchone()
    s = r["subject"] if r else "?"
    if x["ch"] == "£":
        plan.append(x)
        if s != "数学":
            x["_note"] = "物理"
    elif x["ch"] == "¹" and s == "数学":
        plan.append(x)
    else:
        pass  # 物理 ¹ 跳过
skip_phy = [x for x in d["changes"] if x["ch"] == "¹" and (c.execute("SELECT subject FROM resources WHERE id=?", (x["rid"],)).fetchone() or ["?"])[0] != "数学"]
print("落地 卷×字符", len(plan), collections.Counter(x["ch"] for x in plan), "涉及卷", len({x['rid'] for x in plan}))
print("跳过（物理 ¹ 分数残留风险）", len(skip_phy), "卷", len({x['rid'] for x in skip_phy}))

rows = []
for x in plan:
    rid, ch, to = x["rid"], x["ch"], x["to"]
    for q in c.execute("SELECT id, stem, answer, analysis FROM questions WHERE resource_id=?", (rid,)):
        for fld in ("stem", "answer", "analysis"):
            v = q[fld]
            if v and ch in v:
                rows.append({"qid": q["id"], "rid": rid, "field": fld, "old": v, "new": v.replace(ch, to), "ch": ch})
print("待写 字段", len(rows), "题", len({r['qid'] for r in rows}), "字符", sum(r["old"].count(r["ch"]) for r in rows))

if WRITE and rows:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = r"data\backup\符号修正_%s.json" % ts
    json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for r in rows:
            c.execute("UPDATE questions SET %s=? WHERE id=?" % r["field"], (r["new"], r["qid"]))
    print("写库完成，备份", path)
    print("按字符", dict(collections.Counter(r["ch"] for r in rows)))
