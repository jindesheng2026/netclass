# -*- coding: utf-8 -*-
import csv, io, collections
p = r"E:\jin\netclass\data\export\选项图堆题干_候选_20261214.csv"
rows = list(csv.reader(open(p, encoding="utf-8-sig")))
print("行数:", len(rows))
print("表头:", rows[0])
for r in rows[1:6]:
    print(r)
