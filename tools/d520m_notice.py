# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1036286,1071252,1075261):
    r=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    fl=[x["flag"] for x in con.execute("SELECT flag FROM quality_flags WHERE qid=? AND active=1",(qid,))]
    print("\n#%d rid=%s [%s] ha=%d fl=%s"%(qid,r["resource_id"],r["qtype"],r["has_answer"],fl))
    print("干:",(r["stem"] or "")[:120])
    print("选:",(r["options"] or "")[:60])
    print("答:",(r["answer"] or "")[:30])
con.close()
