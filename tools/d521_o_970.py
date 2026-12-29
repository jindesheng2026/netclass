# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
r=con.execute("SELECT * FROM questions WHERE id=970633").fetchone()
d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
print([(x[0],x[1]) for x in qa.check_q(d)])
con.close()
