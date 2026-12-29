# -*- coding: utf-8 -*-
import sqlite3, os, json, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.answer,q.analysis,f.detail FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='answer_tag_trim' AND f.active=1 AND q.pickable=1""").fetchall()
print("answer_tag_trim 在池",len(rows))
random.seed(231)
for r in random.sample(rows,15):
    print("  #%d [%s] 答:%s"%(r["id"],r["qtype"],(r["answer"] or "").replace("\n"," ")[:40]))
con.close()
