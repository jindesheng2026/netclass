# -*- coding: utf-8 -*-
"""归一化重算一致率（去空白/换行/全角空格）"""
import csv, re
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案反查_回填明细.csv", encoding="utf-8-sig")))


def n(s):
    return re.sub(r"[\s\u3000\xa0]+", "", s or "")


same = sum(1 for r in rows if n(r["答案卷给出的答案"]) == n(r["库里现有答案"]))
print("总", len(rows), "| 归一化一致", same, "%.1f%%" % (100.0 * same / len(rows)),
      "| 仍不同", len(rows) - same)
diff = [r for r in rows if n(r["答案卷给出的答案"]) != n(r["库里现有答案"])]
import random
random.seed(2)
for r in random.sample(diff, min(8, len(diff))):
    print("\n%s | 题干 %s" % (r["试卷rid"], (r["题干"] or "")[:56]))
    print("  卷:", (r["答案卷给出的答案"] or "")[:56])
    print("  库:", (r["库里现有答案"] or "")[:56])
