# -*- coding: utf-8 -*-
# D519-C 卷内重复副本全库复扫 dry（同 rid，题干+选项逐字相同，沿用 _dedupe_key 口径）
import sqlite3, os, sys, re, collections, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
EXP=os.path.join(ROOT,"data","export")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
by=collections.defaultdict(list)
for r in rows:
    k1=(r["stem"] or "").replace(" ","").replace("\n","")
    k2=(r["options"] or "").replace(" ","").replace("\n","")
    if len(k1)<12: continue
    by[(r["resource_id"],k1,k2)].append(r)
dup=[]
for k,v in by.items():
    if len(v)>=2:
        dup.append(v)
print("卷内重复组:",len(dup)," 副本:",sum(len(v) for v in dup))
# 分档：答案一致/冲突；完整度
def an(x): return qa._nz(x["answer"] or "")
conflict=0; safe=0; empty=0
for v in dup:
    ans={an(x) for x in v if an(x)}
    if len(ans)>=2: conflict+=len(v)
    elif len(ans)==0: empty+=len(v)
    else: safe+=len(v)
print("答案一致非空副本:",safe," 答案全空副本:",empty," 答案冲突副本:",conflict)
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d519c_dup.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","seq","qtype","answer","stem"])
    for v in dup:
        for x in v:
            w.writerow([x["id"],x["resource_id"],x["seq"],x["qtype"],an(x)[:16],(x["stem"] or "").replace("\n"," ")[:40]])
# 抽样
import random; random.seed(3)
for v in random.sample(dup,min(12,len(dup))):
    print("\nrid=%s n=%d"%({x["resource_id"] for x in v},len(v)))
    for x in v:
        print("  #%d seq=%d 答:[%s] 析长=%d 干:%s"%(x["id"],x["seq"],an(x)[:12],len(qa._flat(x["analysis"] or "")),qa._flat(x["stem"])[:30]))
con.close()
