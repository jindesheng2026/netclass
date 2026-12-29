# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,answer,stem,analysis FROM questions WHERE pickable=1 AND has_answer=1").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
for r in rows:
    a=r["answer"] or ""
    if IMG.sub("",a).strip()=="" and not body(r["stem"]):
        print(" #%d rid=%s [%s]"%(r["id"],r["resource_id"],r["qtype"]))
        print("   stem:",(r["stem"] or "")[:60])
        print("   ans :",(r["answer"] or "")[:60])
        print("   ana :",(r["analysis"] or "")[:40])
con.close()
