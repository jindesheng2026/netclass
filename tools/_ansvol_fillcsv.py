# -*- coding: utf-8 -*-
"""导出本轮回填明细 CSV。"""
import json, csv, glob
import sys
sys.stdout.reconfigure(encoding="utf-8")
p = sorted(glob.glob(r"E:\jin\netclass\data\backup\答案卷回填_*.json"))[-1]
d = json.load(open(p, encoding="utf-8"))
out = r"E:\jin\netclass\data\export\答案卷回填_明细.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["qid", "std_rid", "seq", "answer", "ans_rid", "stem_head"])
    for x in d:
        w.writerow([x["qid"], x["rid"], x["seq"], x["answer"], x["src_rid"],
                    (x["stem"] or "").replace("\n", " ")])
print("写出", out, len(d))
