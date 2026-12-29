# -*- coding: utf-8 -*-
import csv
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_r87_scan_B_tight.csv",encoding="utf-8-sig")))
print("== 方程语境 ==")
for r in rows:
    if r['ctx']=='1':
        print(r['id'],r['qtype'],"pk",r['pk'],"|",r['pre'],"|",r['stem'][:60])
print("\n== 其余样本 ==")
for r in rows[:25]:
    if r['ctx']!='1':
        print(r['id'],r['qtype'],"pk",r['pk'],"|",r['pre'],"|",r['stem'][:55])
