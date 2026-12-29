# -*- coding: utf-8 -*-
import csv
f=r"E:\jin\netclass\data\export\golden_fail_20261216_185522.csv"
ours={"1271974","1272093","1282443","1292774","1864612","1968495","1288704","1696682"}
ids=set()
with open(f,encoding="utf-8-sig") as fh:
    for row in csv.DictReader(fh):
        for k in row:
            if row[k].strip().isdigit(): ids.add(row[k].strip())
print("失败题数:",len(ids))
print("本轮改动题误入失败集:", sorted(ids & ours) or "无")
