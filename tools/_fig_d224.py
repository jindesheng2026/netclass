# -*- coding: utf-8 -*-
"""「如图悬空」按 D224 原口径复核：答案/题干「以『如图：』结尾」却通篇无图标记"""
import os, re, csv, sqlite3
os.chdir(r"E:\jin\netclass")
IMGOK = re.compile(r"【IMG:[^】]*】")
TAIL = re.compile(r"如图[：:．.。]?\s*$")

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rs = {r["id"]: r for r in c.execute("SELECT id, name, path, subject, stage, grade FROM resources")}

rows = []
for q in c.execute("SELECT id, resource_id, seq, qtype, stem, answer, analysis FROM questions "
                   "WHERE answer LIKE '%如图%' OR stem LIKE '%如图%'"):
    a, s = q["answer"] or "", q["stem"] or ""
    blob = s + a + (q["analysis"] or "")
    if IMGOK.search(blob):
        continue
    where = ""
    if TAIL.search(a.strip()):
        where = "答案尾"
    elif TAIL.search(s.strip()):
        where = "题干尾"
    if not where:
        continue
    r = rs.get(q["resource_id"])
    rows.append({"题id": q["id"], "卷id": q["resource_id"], "seq": q["seq"], "题型": q["qtype"],
                 "悬空处": where, "学科": r["subject"] if r else "", "年级": r["grade"] if r else "",
                 "卷名": (r["name"] if r else "")[:56],
                 "题干": s.replace("\n", " ")[:96], "答案": a.replace("\n", " ")[:96]})

p = r"data\export\如图悬空_D224.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("D224 口径命中 %d 题 / %d 卷 -> %s" % (len(rows), len({x['卷id'] for x in rows}), p))
import collections
for k, v in collections.Counter(x["悬空处"] for x in rows).items():
    print("  ", k, v)
for x in rows[:10]:
    print(" #%s 卷%s seq=%s [%s] %s\n   答:%s" % (x["题id"], x["卷id"], x["seq"], x["悬空处"], x["题干"][:70], x["答案"][:70]))
