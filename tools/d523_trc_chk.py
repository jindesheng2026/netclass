# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for q in (1627211,1628009,1884338):
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print("#%d [%s] opts=%s A=%s"%(q,d["qtype"],repr(d["options"])[:60],repr(d["answer"])))
    print("  S:",repr((d["stem"] or "")[:50]))
con.close()
