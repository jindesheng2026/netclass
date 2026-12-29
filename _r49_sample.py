# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass")
rows=list(csv.reader(open(r"data\export\答案错配候选_台账_20261216.csv",encoding="utf-8-sig")))[1:]
from collections import Counter
print("分桶:",Counter(r[3] for r in rows))
A=[r for r in rows if r[3].startswith("A")]
B=[r for r in rows if r[3].startswith("B")]
print("\n--- A 几何题干/经济答案 前15 ---")
for r in A[:15]:
    print(f"#{r[0]} [{r[2]}] 题干:{r[6]} || 答案:{r[7]}")
print("\n--- B 应用题干/几何答案 前10 ---")
for r in B[:10]:
    print(f"#{r[0]} [{r[2]}] 题干:{r[6]} || 答案:{r[7]}")
