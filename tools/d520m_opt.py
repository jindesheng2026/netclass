# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1653883,1655033,1653633,1655379,607840,671432):
    r=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d [%s] 答:[%s]"%(qid,r["qtype"],(r["answer"] or "")[:14]))
    print("干:",(r["stem"] or "")[:70])
    print("选:",(r["options"] or "")[:80])
con.close()
