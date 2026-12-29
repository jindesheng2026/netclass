# -*- coding: utf-8 -*-
import csv, os
ROOT=r"E:\jin\netclass"
LED=os.path.join(ROOT,"data","export","_r96_Ä符号处置台账_20261216.csv")
rows=list(csv.DictReader(open(LED,encoding="utf-8-sig")))
cols=rows[0].keys()
DONE2={"1869238":"浙教第14讲90题 seq82 回源确认 ⊗（a⊗b=2a+b）；仅替换符号，answer 残缺未补",
 "1870210":"rid732566 同题解析版副本，沿用 ⊗；仅替换符号，answer 残缺未补",
 "2205672":"rid739533 同题解析版副本，沿用 ⊗；仅替换符号，answer 残缺未补",
 "1870918":"浙教专题02 方程组 seq25 回源确认 ⊗（a⊗b=2a−b）；ans=A 核对一致",
 "2126602":"rid739525 同题副本，沿用 ⊗；题型 fill 为承卷混切口径未校正",
 "1870921":"浙教专题02 方程组 seq28 回源确认 ⊗（a⊗b=2a+b）；仅替换符号，answer 残缺未补",
 "2126604":"rid739525 同题副本，沿用 ⊗；仅替换符号，answer 残缺未补"}
for r in rows:
    if r["id"] in DONE2:
        r["状态"]="已回源修复"; r["备注"]=DONE2[r["id"]]
with open(LED,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(cols)); w.writeheader(); w.writerows(rows)
import collections
print(collections.Counter(r["状态"] for r in rows))
