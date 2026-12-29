# -*- coding: utf-8 -*-
"""analysis_mixed 清尾 dry：从「题型X」起截断 analysis，保留本题讲解前段。不写库。"""
import sqlite3, csv, os, re, collections

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect(r"file:%s\data\app.db?mode=ro" % ROOT, uri=True)
TM = re.compile(r"题型\s*[一二三四五六七八九十]+")
SRC = re.compile(r"（\s*20\d{2}\s*[·.]")

rows = [r for r in csv.DictReader(open(os.path.join(EXP, "outside_bucket_20261217_1439.csv"), encoding="utf-8-sig"))
        if r["bucket"] == "FIX" and r["flag"] == "analysis_mixed"]

ok, reject = [], []
for r in rows:
    d = con.execute("SELECT analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d: continue
    a = d[0] or ""
    m = TM.search(a)
    if not m:
        reject.append((r["qid"], "无题型标记")); continue
    head = a[:m.start()].strip()
    reasons = []
    if len(head) < 15: reasons.append("前段过短")
    if TM.search(head): reasons.append("前段仍含题型标记")
    if len(SRC.findall(head)) > 1: reasons.append("前段含多个题源")
    if reasons:
        reject.append((r["qid"], ";".join(reasons)))
    else:
        ok.append((r["qid"], r["rid"], len(head), len(a) - len(head)))

print("analysis_mixed 可清尾", len(ok), " 剔除", len(reject))
print("前段长度分布", collections.Counter(
    "≥200" if h[2] >= 200 else ("80-199" if h[2] >= 80 else "<80") for h in ok))
if reject:
    print("剔除原因", collections.Counter(x[1] for x in reject))

with open(os.path.join(EXP, "fix_mixed_dry.csv"), "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp); w.writerow(["qid", "rid", "head_len", "tail_len"]); w.writerow and [w.writerow(x) for x in ok]
with open(os.path.join(EXP, "fix_mixed_reject.csv"), "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp); w.writerow(["qid", "reason"]); [w.writerow(x) for x in reject]

# 抽 8 条打印截断后前段
import random
random.seed(9)
for qid, rid, hl, tl in random.sample(ok, 8):
    a = con.execute("SELECT analysis FROM questions WHERE id=?", (qid,)).fetchone()[0]
    head = a[:TM.search(a).start()].strip()
    print("--", qid, "前段", hl)
    print("   ", head[-70:].replace("\n", " "))
