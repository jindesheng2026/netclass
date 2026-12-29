# -*- coding: utf-8 -*-
import csv, collections
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\cmap分式乱码候选_20261216.csv",encoding="utf-8-sig")))
pk=collections.Counter(r["pk"] for r in rows)
print("总数",len(rows),"pk分布",dict(pk))
# 形态分组
def shape(r):
    s=r["截"]
    if "矩阵" in s: return "矩阵大括号"
    if "æ" in s or "è" in s: return "根式括号分式"
    if "解不等式" in s: return "不等式组残文"
    if "因式分解" in s or "选项" in s: return "选项残文"
    return "分式竖排/其他"
g=collections.Counter(shape(r) for r in rows)
for k,v in g.items(): print(k,v)
