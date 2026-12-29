# -*- coding: utf-8 -*-
import sqlite3, os, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE id=2094769").fetchone()
print("rid",r["resource_id"],r["qtype"])
print("stem:",r["stem"])
print("opts:",r["options"])
print("ans:",r["answer"],"析:",(r["analysis"] or "")[:30])
con.close()
