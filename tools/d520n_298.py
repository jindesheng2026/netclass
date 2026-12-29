# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1044298,1044297):
    r=con.execute("SELECT id,resource_id,stem,answer,analysis,options FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d stem=%r answer=%r"%(qid,r["stem"],r["answer"]))
con.close()
