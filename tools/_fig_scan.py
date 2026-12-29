# -*- coding: utf-8 -*-
"""「如图悬空」普查（只读）：提到图却没有图标记

判据：stem / answer / analysis 里出现「如图」「如下图」「见下图」「如图所示」「下图」，而三字段
     合计不含任何 【IMG:…】（或只含未闭合的 【IMG:）。
分级：
 A 题干末尾就断在「如图：」—— 大概率整块图被丢（可救）
 B 句中提图、后文有说明 —— 只是没配图（部分能靠上下文读懂）
"""
import os, re, json, csv, sqlite3, collections
os.chdir(r"E:\jin\netclass")
WORD = re.compile(r"如图|如下图|见下图|如图所示|下图所示|见图|如图中|右图|左图")
IMGOK = re.compile(r"【IMG:[^】]*】")
IMGBAD = re.compile(r"【IMG[:：]\s*")   # 没闭合的

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rs = {}
for r in c.execute("SELECT id, name, path, subject, stage, grade FROM resources"):
    rs[r["id"]] = r

A, B = [], []
for q in c.execute(
    "SELECT id, resource_id, seq, qtype, stem, answer, analysis, txt_bad FROM questions "
    "WHERE (stem LIKE '%如图%' OR stem LIKE '%下图%' OR answer LIKE '%如图%' OR answer LIKE '%下图%' "
    "OR analysis LIKE '%如图%' OR analysis LIKE '%下图%')"
):
    blob = (q["stem"] or "") + (q["answer"] or "") + (q["analysis"] or "")
    if not WORD.search(blob):
        continue
    nimg = len(IMGOK.findall(blob))
    if nimg:
        continue                      # 有图，不算悬空
    rec = {"id": q["id"], "rid": q["resource_id"], "seq": q["seq"],
           "卷名": (rs[q["resource_id"]]["name"] if q["resource_id"] in rs else "")[:60],
           "学科": rs[q["resource_id"]]["subject"] if q["resource_id"] in rs else "",
           "年级": rs[q["resource_id"]]["grade"] if q["resource_id"] in rs else "",
           "stem": (q["stem"] or "").replace("\n", " "),
           "answer": (q["answer"] or "").replace("\n", " "),
           "bad_mark": "有" if IMGBAD.search(blob) else ""}
    tail = re.sub(r"\s+", "", q["stem"] or "")[-14:]
    if re.search(r"如图$|如图[：:]$|如下图?[：:]?$|见图$", tail):
        A.append(rec)
    else:
        B.append(rec)

print("如图悬空合计 %d 题 / %d 卷" % (len(A) + len(B), len({x['rid'] for x in A + B})))
print("  A 题干断在「如图」尾 %d 题 / %d 卷" % (len(A), len({x['rid'] for x in A})))
print("  B 句中提图无配图 %d 题 / %d 卷" % (len(B), len({x['rid'] for x in B})))
print("  标记未闭合 %d 题" % sum(1 for x in A + B if x["bad_mark"]))
cols = ["id", "rid", "seq", "卷名", "学科", "年级", "stem", "answer", "bad_mark"]
for name, arr in (("A", A), ("B", B)):
    p = r"data\export\如图悬空_%s.csv" % name
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for x in arr:
            w.writerow({k: x[k] for k in cols})
    print("  ->", p)
print("\n【A 抽样 8】")
for x in A[:8]:
    print(" #%s 卷%s seq=%s [%s/%s]\n   题:%s" % (x["id"], x["rid"], x["seq"], x["学科"], x["年级"], x["stem"][:90]))
