# -*- coding: utf-8 -*-
import csv, os
SRC=r"E:\jin\netclass\data\export\_r95_A档严格分级_20261216.csv"
OUT=r"E:\jin\netclass\data\export\_r95_A档处置台账_20261216.csv"

POOL={"1247533":"三年总产量函数式，答案D；同题在池副本11份答案一致，回池",
      "1036556":"两年增长方程3(1+x)²=5，答案A；原卷选项一致，回池",
      "1927497":"两年增长方程2500(1+x)²=3500，答案B；原卷第22题一致，回池",
      "2102431":"连续两次降10%售价(1-10%)²a，答案D；解析版选项一致，回池"}

FIX={  # 表面健全但回源复核仍有缺陷，留台账回源修选项
 "1059599":"几何折叠求B′坐标，答案C；需回原卷图复核坐标与选项",
 "1619594":"化学还原性判断（化学题混入数学A档），答案B；反应能否发生需按化学规则复核",
 "1853858":"路径图题：选项A缺连接箭头，选项D坐标拍平残文，需回原卷图重建选项",
 "1922976":"选项B丢分母/x，选项D混入第2题残文(a 3 a-b)，需回原卷修选项",
 "2208678":"同1853858异卷副本：选项A缺箭头，选项D坐标拍平残文，需回原卷图重建选项",
}

rows=list(csv.DictReader(open(SRC,encoding="utf-8-sig")))
n_pool=n_fix=n_scatter=0
for r in rows:
    i=r["id"]
    if i in POOL:
        r["处置结论"]="已回池"; r["备注"]=POOL[i]; n_pool+=1
    elif i in FIX:
        r["处置结论"]="留回源修选项"; r["备注"]=FIX[i]; n_fix+=1
    else:
        r["处置结论"]="留回源重建选项"; r["备注"]="选项分式/上下标/系数拍平散落，正则无法自动重组，须回原卷页图逐题重建"; n_scatter+=1

cols=["id","rid","seq","grade","flags","answer","处置结论","备注"]
with open(OUT,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader()
    for r in rows: w.writerow({k:r.get(k,"") for k in cols})
print(f"回池 {n_pool}；留回源修选项 {n_fix}；散落回源重建 {n_scatter}；合计 {len(rows)}")
print("台账:",OUT)
