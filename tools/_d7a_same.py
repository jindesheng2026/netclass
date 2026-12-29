# -*- coding: utf-8 -*-
"""判定「库内同名」到底是同一卷还是同名异卷：看差异题的题干相似度分布"""
import csv, statistics, sys, collections

D = r"data\export\D7A_差异明细_20261209_150213.csv"
M = r"data\export\D7A_七上数学_20261209_150213.csv"

rows = list(csv.DictReader(open(D, encoding="utf-8-sig")))
by = collections.defaultdict(list)
typeby = collections.defaultdict(collections.Counter)
for r in rows:
    by[r["卷名"]].append(r)
    typeby[r["卷名"]][r["差异类型"]] += 1

res = {}
for name, rs in by.items():
    sims = [float(r["题干相似度"]) for r in rs if r["题干相似度"]]
    nstem = typeby[name]["题干不同"]
    med = statistics.median(sims) if sims else None
    same = "同名异卷" if (nstem and med is not None and med < 0.50) else ("同卷差异" if nstem or len(rs) else "零差异")
    res[name] = (len(rs), nstem, med, same)

main = list(csv.DictReader(open(M, encoding="utf-8-sig")))
print("有差异的卷:", len(res))
print("\n== 分类 ==")
for k, v in collections.Counter(x[3] for x in res.values()).most_common():
    print("  %-8s %d" % (k, v))

print("\n== 同名异卷（题干完全不同，取前12）==")
for name, v in sorted(res.items(), key=lambda x: -x[1][0]):
    if v[3] == "同名异卷":
        print("  %-46s 差异%-4d 题干不同%-3d 中位相似度 %s" % (name[:44], v[0], v[1], round(v[2], 2) if v[2] else "-"))
