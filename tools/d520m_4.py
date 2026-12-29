# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (334289,333860,334097,337174):
    r=con.execute("SELECT stem,options,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d 答:[%s]"%(qid,(r["answer"] or "")[:12]))
    print("干:",(r["stem"] or ""))
    print("选:",(r["options"] or "")[:80])
con.close()
