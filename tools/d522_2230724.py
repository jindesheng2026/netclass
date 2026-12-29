# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("SELECT * FROM questions WHERE id=2230724").fetchone()
print("rid",r["resource_id"],"qtype",r["qtype"])
print("S:",r["stem"])
print("A:",repr(r["answer"]))
print("L:",(r["analysis"] or "")[:120])
IMG=re.compile(u"【IMG:([^】]+)】")
for f in IMG.findall(r["answer"] or ""):
    print("图",f,os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f)))
con.close()
