# -*- coding: utf-8 -*-
import sqlite3, os, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.has_answer ha,f.detail
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='ha_hold_review' AND q.pickable=1 ORDER BY q.id""").fetchall()
print("总数",len(rows)," ha=0 占比",sum(1 for x in rows if not x["ha"]))
random.seed(7)
for r in random.sample(rows,18):
    print("#%d [%s] ha=%s A=%s S=%s"%(r["id"],r["qtype"],r["ha"],repr((r["answer"] or "")[:22]),(r["stem"] or "")[:32].replace("\n"," ")))
con.close()
