# -*- coding: utf-8 -*-
"""扫两类：
A) 题干里等号两侧为空（公式整段被切图/丢失）：`解分式方程： ＝ ．`
B) answer 抄了题干（answer 以 stem 开头）
"""
import os, re, sqlite3, collections, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

RE_EMPTY_EQ = re.compile(r"[：:]\s*(＝|=)\s*(?:[．。]|$)|^\s*(＝|=)\s*[．。]?$")
A, B = [], []
for q in c.execute("SELECT q.id, q.resource_id, q.qtype, q.stem, q.answer, r.subject FROM resources r JOIN questions q ON q.resource_id=r.id"):
    s = (q["stem"] or "").strip()
    a = (q["answer"] or "").strip()
    if s and RE_EMPTY_EQ.search(s):
        A.append({"qid": q["id"], "rid": q["resource_id"], "subj": q["subject"], "qtype": q["qtype"], "stem": s[:60]})
    if s and a and len(s) >= 8 and a.startswith(s[:min(len(s), 30)]) and a != s:
        B.append({"qid": q["id"], "rid": q["resource_id"], "subj": q["subject"], "stem": s[:40], "answer": a[:60]})

print("A 等号两侧为空（公式整段丢）:", len(A), "题 |", len({x['rid'] for x in A}), "卷")
print("  科目", collections.Counter(x["subj"] for x in A).most_common(6))
print("  题型", collections.Counter(x["qtype"] for x in A).most_common(6))
for x in A[:12]:
    print("   q" + str(x["qid"]) + " 卷" + str(x["rid"]) + " " + str(x["subj"]) + "/" + str(x["qtype"]) + " | " + x["stem"].replace("\n", " / "))
print()
print("B 答案以题干开头（答案抄题干）:", len(B), "题 |", len({x['rid'] for x in B}), "卷")
print("  科目", collections.Counter(x["subj"] for x in B).most_common(6))
for x in B[:12]:
    print("   q" + str(x["qid"]) + " 卷" + str(x["rid"]) + " | stem=" + x["stem"].replace("\n", " / ") + " || ans=" + x["answer"].replace("\n", " / "))
json.dump({"A": A, "B": B}, open(r"data\_eqempty_scan.json", "w", encoding="utf-8"), ensure_ascii=False)
