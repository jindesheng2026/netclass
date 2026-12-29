# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=(560169,1378894,1628638,1036286,1071252,1075261,1626754,1627628,1653633,1653883,1655033,1655379)
for qid in IDS:
    r=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d rid=%s [%s] ha=%d 答:[%s]"%(qid,r["resource_id"],r["qtype"],r["has_answer"],(r["answer"] or "")[:14]))
    print("干:",(r["stem"] or "")[:80])
    print("选:",(r["options"] or "")[:70])
    print("析:",(r["analysis"] or "")[:40])
con.close()
