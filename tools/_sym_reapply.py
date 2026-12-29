# -*- coding: utf-8 -*-
"""补写：同一字段既含 ¹ 又含 £ 时，上一轮按预计算 new 逐条 UPDATE 会互相覆盖回旧值。
本脚本按「卷→可修字符集合」对当前库值做幂等累积替换，修掉被回退的 194 条。
用法：python _sym_reapply.py [--write]
"""
import os, sys, json, datetime, collections, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

plan = collections.defaultdict(dict)   # rid -> {ch: to}
for x in d["changes"]:
    s = (c.execute("SELECT subject FROM resources WHERE id=?", (x["rid"],)).fetchone() or ["?"])[0]
    if x["ch"] == "£":
        plan[x["rid"]][x["ch"]] = x["to"]
    elif x["ch"] == "¹" and s == "数学":
        plan[x["rid"]][x["ch"]] = x["to"]
print("卷数", len(plan))

rows = []
for rid, m in plan.items():
    for q in c.execute("SELECT id, stem, answer, analysis FROM questions WHERE resource_id=?", (rid,)):
        for fld in ("stem", "answer", "analysis"):
            v = q[fld]
            if not v:
                continue
            nv = v
            for ch, to in m.items():
                nv = nv.replace(ch, to)
            if nv != v:
                rows.append({"qid": q["id"], "rid": rid, "field": fld, "old": v, "new": nv})
print("需补写 字段", len(rows), "题", len({r['qid'] for r in rows}))
if WRITE and rows:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = r"data\backup\符号补写_%s.json" % ts
    json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for r in rows:
            c.execute("UPDATE questions SET %s=? WHERE id=?" % r["field"], (r["new"], r["qid"]))
    print("补写完成，备份", path)
    bad = 0
    for r in rows:
        v = c.execute("SELECT %s FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()[0]
        bad += (v != r["new"])
    print("复核", len(rows), "条，不一致", bad)
