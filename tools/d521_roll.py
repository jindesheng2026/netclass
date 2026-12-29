# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.answer,q.analysis,f.detail
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.active=1 AND f.flag='answer_relic_roll'""").fetchall()
print("answer_relic_roll 在池",len(rows))
random.seed(3)
for x in random.sample(rows,min(25,len(rows))):
    print("  #%d [%s] ans=%s"%(x["id"],x["qtype"],repr((x["answer"] or "")[:90])))
con.close()
