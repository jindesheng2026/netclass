# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√|]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
for r in rows:
    if not body(r["stem"]) and not IMG.search(r["stem"] or ""):
        print(" #%d rid=%s [%s] 答:%s ana:%s"%(r["id"],r["resource_id"],r["qtype"],(r["answer"] or "")[:14],(r["analysis"] or "")[:20]))
        print("    stem=[%s]"%(r["stem"] or ""))
con.close()
