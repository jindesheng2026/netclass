# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1036285,1071251,1075260):
    r=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d rid=%s [%s] ha=%d 答:[%s]"%(qid,r["resource_id"],r["qtype"],r["has_answer"],(r["answer"] or "")[:20]))
    print("干:",(r["stem"] or "")[:120])
con.close()
