# -*- coding: utf-8 -*-
import csv, os, collections
os.chdir(r"E:\jin\netclass\data\export")
rows=list(csv.DictReader(open("题干半截悬空标点候选_20261216.csv",encoding="utf-8-sig")))
for x in rows: x['长度']=int(x['长度']); x['含图']=int(x['含图']); x['在池']=int(x['在池'])
buck=collections.Counter()
for x in rows:
    b="≤15" if x['长度']<=15 else ("16-30" if x['长度']<=30 else ("31-60" if x['长度']<=60 else ">60"))
    buck[b]+=1
print("长度桶",dict(buck))
print("在池长度桶",dict(collections.Counter(("≤15" if x['长度']<=15 else "16-30" if x['长度']<=30 else "31-60" if x['长度']<=60 else ">60") for x in rows if x['在池'])))
print("\n=== 短(≤20) 无图 在池 样本 ===")
n=0
for x in rows:
    if x['长度']<=20 and x['含图']==0 and x['在池']==1:
        print(f"#{x['题id']} {x['学科']} {x['题型']} len{x['长度']} ans={x['答案']!r} | {x['题干']}")
        n+=1
        if n>=25: break
