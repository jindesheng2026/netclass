# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
TBL=qa._TBL_ROW
def opts(o):
    try: v=json.loads(o or "[]"); return v if isinstance(v,list) else []
    except Exception: return []
cand=[]
for r in rows:
    if not TBL.search(r["stem"] or ""): continue
    if qa._nz(qa.IMG_RE.sub("",r["answer"] or "")): continue
    if r["qtype"]=="choice": continue
    cand.append(r)
print("表格+答案空+非选择:",len(cand),dict(collections.Counter(r["qtype"] for r in cand)))
# 解析是否有论述
anl=sum(1 for r in cand if len(qa._flat(r["analysis"] or ""))>=20)
print("解析有论述:",anl," 解析空短:",len(cand)-anl)
random.seed(181)
for r in random.sample(cand,min(26,len(cand))):
    print("#%d [%s] 解长:%d | %s"%(r["id"],r["qtype"],len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:38]))
con.close()
