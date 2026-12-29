# -*- coding: utf-8 -*-
import sqlite3, os, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.options,q.answer,q.analysis
  FROM questions q WHERE q.id=2094769""").fetchone()
print("#%d [%s] rid=%s"%(r["id"],r["qtype"],r["rid"]))
print("S=%s"%(r["stem"] or "")[:160])
print("OPT=")
for o in json.loads(r["options"] or "[]"): print("  ",repr(o))
print("A=%s"%repr((r["answer"] or "")[:40]))
con.close()
