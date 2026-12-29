# -*- coding: utf-8 -*-
import sqlite3, os, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for flag in ("analysis_shell","answer_lead_shell","tail_relic_clean"):
    rows=con.execute("""SELECT q.id,q.qtype,q.stem,q.options,q.answer,q.analysis,f.detail FROM quality_flags f JOIN questions q ON q.id=f.qid
      WHERE f.flag=? AND f.active=1 AND q.pickable=1""",(flag,)).fetchall()
    print("\n=== %s 在池 %d ==="%(flag,len(rows)))
    random.seed(251)
    for r in random.sample(rows,min(10,len(rows))):
        print("  #%d [%s] 干:%s | 答:%s | 析:%s"%(r["id"],r["qtype"],(r["stem"] or "").replace("\n"," ")[:22],(r["answer"] or "")[:14],(r["analysis"] or "")[:18]))
con.close()
