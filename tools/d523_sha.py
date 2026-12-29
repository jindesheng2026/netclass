# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='stem_has_ans' AND f.active=1 AND q.pickable=1 ORDER BY q.id""").fetchall()
for r in rows:
    print("#%d rid=%s [%s] A=%s"%(r["id"],r["resource_id"],r["qtype"],repr(r["answer"])))
    print("  S:",repr(r["stem"]))
con.close()
