# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (2231533,2130828,1813428,2230933):
    r=con.execute("SELECT answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d"%qid,repr(r["answer"]))
con.close()
