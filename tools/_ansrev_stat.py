# -*- coding: utf-8 -*-
"""统计 _ansrev_detail.jsonl 的命中分布"""
import json, collections
rows = [json.loads(l) for l in open(r"E:\jin\netclass\data\_ansrev_detail.jsonl", encoding="utf-8")]
print("记录", len(rows))
h = [r["hit"] for r in rows]
print("命中0", sum(1 for x in h if x == 0), "| 1-2", sum(1 for x in h if 1 <= x <= 2),
      "| 3-9", sum(1 for x in h if 3 <= x <= 9), "| 10+", sum(1 for x in h if x >= 10))
print("take", sum(1 for r in rows if r["take"]), "| 总命中", sum(h))
print("rate 分布", collections.Counter(round(r["rate"], 1) for r in rows).most_common(8))
top = sorted(rows, key=lambda r: -r["hit"])[:8]
for r in top:
    print("  命中%-4d %-8s %-34s -> %-34s" % (r["hit"], r["std"], r["ans_name"][:34], r["std_name"][:34]))
