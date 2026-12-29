# -*- coding: utf-8 -*-
"""按卷统计一致率，判断不一致是「整卷错位」还是「抽取噪声」。只读。"""
import csv, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案卷抽取_核对.csv", encoding="utf-8-sig")))
by = collections.defaultdict(lambda: [0, 0, []])
for r in rows:
    k = (r["ans_rid"], r["std_rid"])
    by[k][0 if r["verdict"] == "same" else 1] += 1
    if r["verdict"] != "same":
        by[k][2].append(int(r["seq"]))
clean = perfect = 0
for k, (s, d, seqs) in by.items():
    perfect += 1
    if d:
        print("%-22s 一致%2d 不一致%2d 异号%s %s" % (("%s->%s" % k), s, d, seqs[:8], rows[0]["name"][:0]))
print("\n有可比对的卷对:", perfect, "| 全一致的卷:", sum(1 for v in by.values() if v[1] == 0),
      "| 含不一致的卷:", sum(1 for v in by.values() if v[1] > 0))
