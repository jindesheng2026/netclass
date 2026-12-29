# -*- coding: utf-8 -*-
import sys, csv
sys.stdout.reconfigure(encoding="utf-8")
for f, tag in ((r"E:\jin\netclass\data\export\跨科错配_卷级_强_20261206.csv","A 强"),
               (r"E:\jin\netclass\data\export\跨科错配_卷级_中_20261206.csv","B 中")):
    print("="*20, tag)
    for i, row in enumerate(csv.reader(open(f, encoding="utf-8-sig"))):
        if i == 0: continue
        rid, name, sub, qn, own, osub, ov, words, grade, path = row
        print(f"{rid:>6} | 标{sub} 实{osub} | 题{qn} 本{own} 他{ov} | {grade} | {name[:34]} | {words[:40]}")
