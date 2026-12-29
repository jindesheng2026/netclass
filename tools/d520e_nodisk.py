# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
REF=re.compile(r'如图|下图|上图|右图|左图|图中|见图|图所示|图\d|坐标系如图|示意图|如图所示|图①|图②|图1|图2')
SELF=re.compile(r'画出|作图|作示意图|作出|补全|补画|连线|连接下列|设计|请画')
hit=[]
for r in rows:
    s=r["stem"] or ""; o=r["options"] or ""; an=r["analysis"] or ""
    if not REF.search(s) or SELF.search(s): continue
    if IMG.search(s) or IMG.search(o) or IMG.search(an): continue
    d=os.path.join(MED,str(r["resource_id"]))
    im=[x for x in os.listdir(d) if x.lower().endswith((".png",".jpg",".jpeg",".gif",".webp"))] if os.path.isdir(d) else []
    if not im: hit.append(r)
print("磁盘真无图:",len(hit))
for r in hit:
    print("\n#%d rid=%s [%s] 答:[%s]"%(r["id"],r["resource_id"],r["qtype"],qa._nz(r["answer"])[:12]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:80])
con.close()
