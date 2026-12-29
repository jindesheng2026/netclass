# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='tail_relic_clean' AND q.pickable=1 ORDER BY q.id""").fetchall()
for r in rows:
    print("#%d [%s] rid=%s"%(r["id"],r["qtype"],r["rid"]))
    print("  A=%s"%(r["answer"] or "").replace("\n","\\n"))
con.close()
