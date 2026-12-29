# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
n=con.execute("SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='tail_relic_clean' AND q.pickable=1").fetchone()["c"]
print("tail_relic_clean 余量",n)
for r in con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.options,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='opt_resid' AND q.pickable=1"""):
    print("\n#%d [%s] rid=%s"%(r["id"],r["qtype"],r["rid"]))
    print("  OPT=%s"%(r["options"] or "").replace("\n","\\n")[:300])
    print("  ANS=%s"%repr((r["answer"] or "")[:30]))
con.close()
