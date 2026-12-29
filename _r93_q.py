# -*- coding: utf-8 -*-
import sqlite3, sys, json
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
ids=[1924192,1896569,1839234,2112066,1876826,2259555,2259571,2147359,1869262]
for i in ids:
    r=c.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis,images,has_answer,opts_bad,txt_bad from questions where id=?",(i,)).fetchone()
    if not r: print(i,"NOT FOUND"); continue
    print("="*80)
    print("#%d rid=%s seq=%s qtype=%s ans=%s bad=%s txt=%s img=%s"%(r["id"],r["resource_id"],r["seq"],r["qtype"],r["has_answer"],r["opts_bad"],r["txt_bad"],r["images"]))
    print("STEM:",repr(r["stem"]))
    print("OPT :",repr(r["options"]))
    print("ANS :",repr(r["answer"]))
    print("ANL :",repr(r["analysis"]))
