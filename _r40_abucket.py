# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass")
rows=list(csv.reader(open(r"data\export\拍平分式三行_台账_20261216.csv",encoding="utf-8-sig")))
hdr=rows[0]; A=[r for r in rows[1:] if r[5]=="A_数字分数堆叠"]
print("A桶块:",len(A))
for r in A[:25]:
    print(f"#{r[0]} {r[4]} 上[{r[6]}] 中[{r[7]}] 下[{r[8]}]")
