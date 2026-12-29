# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
CN=re.compile(r'[一-鿿]')
PUNCT=re.compile(r'[\s\.。，,；;：:、！!？?（）()\-—…·～~/|＋+×÷=≤≥<>_＿\[\]【】"“”‘’＃#]')
frag=[]
for r in rows:
    s=IMG.sub("",r["stem"] or "")
    core=PUNCT.sub("",s)
    if CN.search(core): continue
    if len(core)<6:
        frag.append((r,core))
print("题干无中文+残符<6:",len(frag),dict(collections.Counter(r["qtype"] for r,_ in frag)))
random.seed(151)
for r,core in random.sample(frag,min(26,len(frag))):
    print("#%d [%s] 残:[%s] 答:[%s] 图:%d | %s"%(r["id"],r["qtype"],core,qa._nz(r["answer"])[:10],len(IMG.findall(r["stem"] or "")),(r["stem"] or "").replace("\n"," ")[:30]))
con.close()
