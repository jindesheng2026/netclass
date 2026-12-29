# -*- coding: utf-8 -*-
import sqlite3, os, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.options,q.answer,q.analysis,f.detail FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
print("watermark_banner 在池",len(rows))
random.seed(241)
for r in random.sample(rows,15):
    print("  #%d [%s] 干:%s | 答:%s"%(r["id"],r["qtype"],(r["stem"] or "").replace("\n"," ")[:28],(r["answer"] or "")[:18]))
con.close()
