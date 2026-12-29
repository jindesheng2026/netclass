# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for q in (1202729,1733877):
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print("#%d [%s] A=%s"%(q,d["qtype"],repr(d["answer"])))
    print("  S:",repr(d["stem"]))
    print("  L:",repr((d["analysis"] or "")[:120]))
con.close()
