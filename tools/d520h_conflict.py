# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LEAD=re.compile(r'^(解|答)$')
OP=re.compile(r'画|涂色|涂一涂|圈一圈|圈起来|连线|连一连|描|分割|折叠|位置|设计|补全|补画|摸一摸|标出|标一标')
ids=[]
for r in rows:
    a=r["answer"] or ""
    if IMG.search(a): continue
    na=qa._nz(IMG.sub("",a))
    if not na or not LEAD.match(na): continue
    if (r["analysis"] or "").strip(): continue
    if OP.search(r["stem"] or ""): continue
    ids.append(r["id"])
q=",".join("?"*len(ids))
fl=con.execute("SELECT flag,COUNT(*) FROM quality_flags WHERE qid IN (%s) AND active=1 GROUP BY flag"%q,ids).fetchall()
print("141 既有 active 标:",dict(fl))
print("总数:",len(ids))
con.close()
