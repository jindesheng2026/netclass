# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (607840,627006,671432):
    r=con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d rid=%s"%(qid,r["resource_id"]))
    print("干:",(r["stem"] or ""))
    print("选:",(r["options"] or "")[:90])
    print("答:",(r["answer"] or "")[:20]," 析长:",len(r["analysis"] or ""))
con.close()
