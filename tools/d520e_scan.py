# -*- coding: utf-8 -*-
# D520-E 题干称图但无 IMG 标记
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
# 图引用信号
REF=re.compile(r'如图|下图|上图|右图|左图|图中|见图|图所示|图\d|坐标系如图|示意图|如图所示|图①|图②|图1|图2')
hit=[]
for r in rows:
    s=r["stem"] or ""
    if REF.search(s) and not IMG.search(s): hit.append(r)
print("称图无标记:",len(hit))
print("题型:",dict(collections.Counter(r["qtype"] for r in hit)))
random.seed(23)
for r in random.sample(hit,min(24,len(hit))):
    print("\n#%d [%s] 答:[%s]"%(r["id"],r["qtype"],qa._nz(r["answer"])[:10]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:70])
con.close()
