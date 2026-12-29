# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for q in (224570,224589,224598):
    r=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    fl=[x[0] for x in con.execute("SELECT flag FROM quality_flags WHERE qid=? AND active=1",(q,))]
    print("#%d pick=%d ans=%d ana=%d flags=%s"%(q,r["pickable"],len(r["answer"] or ""),len(r["analysis"] or ""),fl))
    print("  S:",repr(r["stem"]))
con.close()
