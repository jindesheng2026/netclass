# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for q in (1046488,2152039,2153193,1603622,1608271,2097469,2152383,2153373):
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    if not d: continue
    print("#%d [%s] A=%s"%(q,d["qtype"],repr(d["answer"])))
    print("  S:",repr((d["stem"] or "")[:150]))
    print("  L:",repr((d["analysis"] or "")[:60]))
con.close()
