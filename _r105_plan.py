# -*- coding: utf-8 -*-
import csv, os
from collections import defaultdict, Counter
EXP=r"E:\jin\netclass\data\export"
det=os.path.join(EXP,"_r105_G7病害明细_20261216.csv")
rows=list(csv.DictReader(open(det,encoding="utf-8-sig")))
pool=[r for r in rows if r["在池"]=="是"]
ids={}
for r in pool:
    ids.setdefault(r["题目id"],{"rid":r["资源id"],"buckets":set(),"qt":r["题型"]})[1].add(r["桶码"]) if False else None
agg=defaultdict(lambda:{"buckets":set(),"rid":None})
for r in pool:
    a=agg[r["题目id"]]; a["rid"]=r["资源id"]; a["buckets"].add(r["桶码"])
print("在池命中去重题数:",len(agg))
# 按动作分层
ACT={"drop":"出池","clean":"可自动修","source":"须回源"}
bucket_act={}
for r in rows: pass
# 读汇总拿动作
summ=list(csv.DictReader(open(os.path.join(EXP,"_r105_G7病害汇总_20261216.csv"),encoding="utf-8-sig")))
act={x["桶码"]:x["动作"] for x in summ}
layer=defaultdict(set)
for qid,a in agg.items():
    for b in a["buckets"]:
        layer[act.get(b,"?")].add(qid)
for k,v in layer.items(): print(f"  {ACT.get(k,k)}({k}): {len(v)} 题")

# 按卷聚集 source 类（须回源）
src=defaultdict(list)
for qid,a in agg.items():
    if any(act.get(b)=="source" for b in a["buckets"]):
        src[a["rid"]].append(qid)
print("\n须回源涉及卷数:",len(src),"题数:",sum(len(v) for v in src.values()))
top=sorted(src.items(),key=lambda kv:-len(kv[1]))[:15]
print("题量 Top15 卷:")
for rid,v in top: print(f"  rid={rid} {len(v)}题")
# 卷档分布
bands=Counter()
for rid,v in src.items():
    n=len(v)
    bands["1-3" if n<=3 else "4-10" if n<=10 else "11-30" if n<=30 else "30+"]+=1
print("卷档分布:",dict(bands))
