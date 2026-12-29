# -*- coding: utf-8 -*-
import csv, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\图片体检_全量_20261205.csv", encoding="utf-8-sig")))
per = collections.Counter(r["卷id"] for r in rows)
b = collections.Counter()
for rid, n in per.items():
    b["1张" if n==1 else "2-5张" if n<=5 else "6-20张" if n<=20 else "21-50张" if n<=50 else ">50张"] += 1
print("按卷命中数分档:", dict(b))
# 全白+极低信息 的卷是否重叠
w = set(r["卷id"] for r in rows if r["问题"]=="全白")
l = set(r["卷id"] for r in rows if r["问题"]=="极低信息")
print("只全白 %d | 只极低信息 %d | 两者都有 %d" % (len(w-l), len(l-w), len(w&l)))
