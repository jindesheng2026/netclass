# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='answer_relic_roll' AND f.active=1 AND q.pickable=1
ORDER BY q.id LIMIT 30""").fetchall()
for r in rows:
    a=(r["answer"] or "")
    han=len(re.findall(u'[一-鿿]',a))
    print("#%d [%s] han=%d ans=%s"%(r["id"],r["qtype"],han,a[:70].replace("\n"," ")))
con.close()
