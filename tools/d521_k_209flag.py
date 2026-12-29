# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for r in con.execute("SELECT flag,sev,active,detail FROM quality_flags WHERE qid=2094769"):
    print(r["flag"],r["sev"],r["active"],(r["detail"] or "")[:40])
r=con.execute("SELECT pickable FROM questions WHERE id=2094769").fetchone()
print("pickable",r["pickable"] if r else "题已删")
con.close()
