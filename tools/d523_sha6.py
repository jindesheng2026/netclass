# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for q in (388007,1259079,1268676,1700121,1702001,1951828):
    d=con.execute("SELECT id,stem,answer FROM questions WHERE id=?",(q,)).fetchone()
    print("#%d A=%s"%(q,repr(d["answer"])))
    print("  S:",repr(d["stem"]))
con.close()
