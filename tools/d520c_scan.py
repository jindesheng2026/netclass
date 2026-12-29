# -*- coding: utf-8 -*-
# D520-C 解析炸行：analysis 换行密度分布
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
buckets=collections.Counter(); cand=[]
for r in rows:
    an=r["analysis"] or ""
    body=IMG.sub("",an).strip()
    if len(body)<10: continue
    lines=[x.strip() for x in an.split("\n") if x.strip()]
    if len(lines)<3: continue
    L=sum(len(IMG.sub("",x).strip()) for x in lines)
    avg=L/len(lines)
    short=sum(1 for x in lines if len(IMG.sub("",x).strip())<=3)
    sr=short/len(lines)
    if avg<=4 and sr>=0.6: b="炸行(avg<=4,sr>=.6)"
    elif avg<=5 and sr>=0.5: b="可疑(avg<=5,sr>=.5)"
    elif avg<=6: b="偏短(avg<=6)"
    else: b="正常"
    buckets[b]+=1
    if b.startswith("炸行") or b.startswith("可疑"): cand.append((r,avg,sr,len(lines)))
print(dict(buckets))
print("候选:",len(cand))
random.seed(29)
for r,avg,sr,ln in random.sample(cand,min(20,len(cand))):
    print("\n#%d [%s] avg=%.1f sr=%.2f 行%d 答:[%s]"%(r["id"],r["qtype"],avg,sr,ln,qa._nz(r["answer"])[:8]))
    print("  析:",(r["analysis"] or "").replace("\n"," ⏎ ")[:120])
con.close()
