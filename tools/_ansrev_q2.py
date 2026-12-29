# -*- coding: utf-8 -*-
"""回填质量统计：纯图片答案占比、'不同'成因抽样"""
import csv, re, random
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案反查_回填明细.csv", encoding="utf-8-sig")))
IMG = re.compile(r"^(【IMG:[^】]+】\s*)+$")
img = [r for r in rows if IMG.match((r["答案卷给出的答案"] or "").strip())]
print("总", len(rows), "| 一致", sum(1 for r in rows if r["是否一致"] == "一致"),
      "| 不同", sum(1 for r in rows if r["是否一致"] == "不同"))
print("纯图片答案", len(img))
diff = [r for r in rows if r["是否一致"] == "不同"]
random.seed(5)
for r in random.sample(diff, min(10, len(diff))):
    print("\n试卷", r["试卷rid"], r["试卷名"][:34])
    print("  题干", (r["题干"] or "")[:70])
    print("  答案卷:", (r["答案卷给出的答案"] or "")[:60])
    print("  库里  :", (r["库里现有答案"] or "")[:60])
