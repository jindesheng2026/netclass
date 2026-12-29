# -*- coding: utf-8 -*-
# D520-C 细分：炸行候选按中文实词行占比分档
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
HAN=re.compile(r'[一-鿿]{2,}')  # 连续>=2汉字=实词行
cand=[]
for r in rows:
    an=r["analysis"] or ""
    body=IMG.sub("",an).strip()
    if len(body)<10: continue
    lines=[x.strip() for x in an.split("\n") if x.strip()]
    if len(lines)<3: continue
    L=sum(len(IMG.sub("",x).strip()) for x in lines); avg=L/len(lines)
    short=sum(1 for x in lines if len(IMG.sub("",x).strip())<=3); sr=short/len(lines)
    if not (avg<=5 and sr>=0.5): continue
    han=sum(1 for x in lines if HAN.search(x))
    hr=han/len(lines)
    cand.append((r,avg,sr,len(lines),hr,han))
# 中文实词行占比分桶
b=collections.Counter()
for r,avg,sr,ln,hr,han in cand:
    if hr<=0.15: k="骨架(中文行<=15%)"
    elif hr<=0.35: k="偏骨架(15-35%)"
    else: k="有论述(>35%)"
    b[k]+=1
print("候选:",len(cand),dict(b))
sk=[x for x in cand if x[4]<=0.15]
random.seed(3)
for r,avg,sr,ln,hr,han in random.sample(sk,min(20,len(sk))):
    print("\n#%d [%s] avg=%.1f sr=%.2f 行%d 中文行%d 答:[%s]"%(r["id"],r["qtype"],avg,sr,ln,han,qa._nz(r["answer"])[:8]))
    print("  析:",(r["analysis"] or "").replace("\n"," ⏎ ")[:110])
con.close()
