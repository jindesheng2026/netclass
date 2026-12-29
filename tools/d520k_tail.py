# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1278822,2182565,2208889):
    r=con.execute("SELECT id,rid,stem,answer,analysis FROM questions q WHERE id=?",(qid,)).fetchone() if False else con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d rid=%s"%(qid,r["resource_id"]))
    print("干:",(r["stem"] or ""))
    print("答:",(r["answer"] or "")[:60])
    print("析:",(r["analysis"] or "")[:80])
con.close()
