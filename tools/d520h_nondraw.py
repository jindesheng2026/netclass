# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LEAD=re.compile(r'^(解|答|为|设|即|则|故|由|代入|化简)$')
DRAW=re.compile(r'画|涂色|涂一涂|连线|连一连|描|分割|折叠|位置|示意图|网格|圆|图形|设计|补全|补画')
pure=[]
for r in rows:
    a=r["answer"] or ""
    if IMG.search(a): continue
    na=qa._nz(IMG.sub("",a))
    if not na or not LEAD.match(na): continue
    if len(qa._flat(r["analysis"] or ""))>=20: continue
    pure.append(r)
nondraw=[r for r in pure if not DRAW.search(r["stem"] or "")]
print("纯虚词壳:",len(pure)," 排除作图后:",len(nondraw))
print("排除后 has_answer=1:",sum(1 for r in nondraw if r["has_answer"]==1)," =0:",sum(1 for r in nondraw if r["has_answer"]==0))
print("题型:",dict(collections.Counter(r["qtype"] for r in nondraw)))
random.seed(131)
for r in random.sample(nondraw,min(22,len(nondraw))):
    print("#%d [%s] ha=%d 答:[%s] | %s"%(r["id"],r["qtype"],r["has_answer"],qa._nz(r["answer"]),(r["stem"] or "").replace("\n"," ")[:38]))
con.close()
