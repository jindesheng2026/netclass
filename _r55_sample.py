# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass")
rows=list(csv.reader(open(r"data\export\答案重复与残文_台账_20261216.csv",encoding="utf-8-sig")))[1:]
from collections import Counter
print(Counter(r[4] for r in rows))
A=[r for r in rows if r[4].startswith("A")]
B=[r for r in rows if r[4].startswith("B")]
print("\n--- A 答案重复 前15 ---")
for r in A[:15]:
    print(f"#{r[0]} [{r[2]}] 答案:{r[7]}")
print("\n--- B 残文混入 前15 ---")
for r in B[:15]:
    print(f"#{r[0]} [{r[2]}] {r[5]} 题干:{r[6]} || 答案:{r[7]}")
