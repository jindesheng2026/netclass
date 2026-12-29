# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,qtype,answer,stem,options FROM questions WHERE pickable=1 AND has_answer=0 AND qtype IN ('choice','judge')").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
for r in rows:
    b=body(r["answer"])
    print(" #%d [%s] 答:%s | 干:%s"%(r["id"],r["qtype"],(r["answer"] or "")[:26],(r["stem"] or "").replace("\n"," ")[:26]))
con.close()
