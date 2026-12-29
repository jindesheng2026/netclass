# -*- coding: utf-8 -*-
"""按卷×字符复核：plan 内的 (卷,字符) 在库里必须 0 残留；并核对累积替换"""
import os, glob, json, collections, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
d = json.load(open(r"data\_sym_fix.json", encoding="utf-8"))
plan = collections.defaultdict(dict)
for x in d["changes"]:
    s = (c.execute("SELECT subject FROM resources WHERE id=?", (x["rid"],)).fetchone() or ["?"])[0]
    if x["ch"] == "£":
        plan[x["rid"]][x["ch"]] = x["to"]
    elif x["ch"] == "¹" and s == "数学":
        plan[x["rid"]][x["ch"]] = x["to"]

left = []
for rid, m in plan.items():
    for ch in m:
        n = 0
        for q in c.execute("SELECT stem, answer, analysis FROM questions WHERE resource_id=?", (rid,)):
            n += (q["stem"] or "").count(ch) + (q["answer"] or "").count(ch) + (q["analysis"] or "").count(ch)
        if n:
            left.append((rid, ch, n))
print("plan 卷×字符", sum(len(m) for m in plan.values()), " 仍有残留:", len(left), left[:10])

# 累积核对：101927 备份里第一条 old 为原始值
rows = json.load(open(r"data\backup\符号修正_20261208_101927.json", encoding="utf-8"))
first = {}
for r in rows:
    first.setdefault((r["qid"], r["field"]), r)
bad = 0
for (qid, fld), r in first.items():
    exp = r["old"]
    for ch, to in plan[r["rid"]].items():
        exp = exp.replace(ch, to)
    v = c.execute("SELECT %s FROM questions WHERE id=?" % fld, (qid,)).fetchone()[0]
    if v != exp:
        bad += 1
        if bad <= 3:
            print("不一致 q%d %s" % (qid, fld))
print("累积核对", len(first), "个字段，不一致", bad)

# 残留 £ 归属
subj = collections.Counter()
for q in c.execute("""SELECT q.stem, r.subject, r.id FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.stem LIKE '%£%'"""):
    subj[q["subject"]] += q["stem"].count("£")
print("残留 £ 按科目(题干):", dict(subj))
