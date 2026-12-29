# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for q in (18280,2237528):
    d=con.execute("SELECT id,qtype,options,answer,analysis,has_answer FROM questions WHERE id=?",(q,)).fetchone()
    print("#%d qtype=%s ha=%d opts=%s A=%s"%(q,d["qtype"],d["has_answer"],repr(d["options"]),repr(d["answer"])))
con.close()
