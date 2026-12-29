# -*- coding: utf-8 -*-
import csv, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
E = r"E:\jin\netclass\data\export"

rows = list(csv.DictReader(open(E + r"\答案回填_明细.csv", encoding="utf-8-sig")))
print("回填明细:", len(rows), "卷")
filled = sum(int(r["filled"] or 0) for r in rows)
print("补回答案合计:", filled)
print("有补回的卷:", sum(1 for r in rows if int(r["filled"] or 0) > 0))
print("补不出(filled=0)的卷:", sum(1 for r in rows if not int(r["filled"] or 0)))
print("状态变化:", collections.Counter((r["status_before"], r["status_after"]) for r in rows))
print("按科目:")
by = collections.defaultdict(lambda: [0, 0, 0])
for r in rows:
    b = by[r["subject"] or "(空)"]
    b[0] += 1
    b[1] += int(r["filled"] or 0)
    if int(r["filled"] or 0):
        b[2] += 1
for k, v in sorted(by.items(), key=lambda x: -x[1][1]):
    print(f"  {k:5} 卷 {v[0]:5} 补回 {v[1]:6} 有补回的卷 {v[2]:4}")

sc = list(csv.DictReader(open(E + r"\答案漏抓_扫描.csv", encoding="utf-8-sig")))
print()
print("漏抓扫描:", len(sc), "卷")
print("verdict 分布:", collections.Counter(r["verdict"] for r in sc))
sub = collections.Counter()
for r in sc:
    if r["verdict"] in ("strong", "weak"):
        sub[r["subject"]] += 1
print("有答案段(strong+weak) 按科目:", sub.most_common())
