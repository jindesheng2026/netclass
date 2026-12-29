# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LEAD=re.compile(r'^(解|答)$')
OP=re.compile(r'画|涂色|涂一涂|圈一圈|圈起来|连线|连一连|描|分割|折叠|位置|设计|补全|补画|连一连|摸一摸')
tight=[]
for r in rows:
    a=r["answer"] or ""
    if IMG.search(a): continue
    na=qa._nz(IMG.sub("",a))
    if not na or not LEAD.match(na): continue
    if (r["analysis"] or "").strip(): continue   # 解析完全空
    if OP.search(r["stem"] or ""): continue
    tight.append(r)
print("最严子集:",len(tight)," has_answer=1:",sum(1 for r in tight if r["has_answer"]==1))
print("题型:",dict(collections.Counter(r["qtype"] for r in tight)))
random.seed(139)
for r in random.sample(tight,min(28,len(tight))):
    print("#%d [%s] ha=%d 答:[%s] | %s"%(r["id"],r["qtype"],r["has_answer"],qa._nz(r["answer"]),(r["stem"] or "").replace("\n"," ")[:40]))
con.close()
