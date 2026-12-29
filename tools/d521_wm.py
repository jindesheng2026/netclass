# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,f.detail
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='watermark_banner' AND q.pickable=1 ORDER BY q.id""").fetchall()
print("总数",len(rows))
for r in rows[:12]:
    print("\n#%d [%s] rid=%s det=%s"%(r["id"],r["qtype"],r["rid"],(r["detail"] or "")[:50]))
    print("  S=%s"%(r["stem"] or "")[:80].replace("\n"," "))
con.close()
