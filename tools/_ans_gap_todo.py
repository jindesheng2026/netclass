# -*- coding: utf-8 -*-
"""从扫描结果取 strong/weak 卷，减掉已回填过的，输出 whitelist"""
import csv, sys, os
sys.stdout.reconfigure(encoding="utf-8")
E = r"E:\jin\netclass\data\export"
sc = list(csv.DictReader(open(E + r"\答案漏抓_扫描.csv", encoding="utf-8-sig")))
done = set()
p = E + r"\答案回填_明细.csv"
if os.path.exists(p):
    for r in csv.DictReader(open(p, encoding="utf-8-sig")):
        done.add(int(r["rid"]))
cand = [r for r in sc if r["verdict"] in ("strong", "weak")]
todo = [r["rid"] for r in cand if int(r["rid"]) not in done]
done_in = [r["rid"] for r in cand if int(r["rid"]) in done]
print("有答案段的卷:", len(cand), "已跑:", len(done_in), "待跑:", len(todo))
out = os.path.join(E, "答案漏抓_待回填_rids.txt")
open(out, "w", encoding="utf-8").write("\n".join(todo))
print("写出:", out)
import collections
print("待跑按科目:", collections.Counter(r["subject"] for r in cand if int(r["rid"]) not in done).most_common())
