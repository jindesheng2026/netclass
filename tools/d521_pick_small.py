# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for flag in ["tail_relic_clean","stem_has_ans","opt_resid","qtype_misjudge"]:
    rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,f.detail
      FROM quality_flags f JOIN questions q ON q.id=f.qid
      WHERE f.active=1 AND f.flag=? AND q.pickable=1 ORDER BY q.id""",(flag,)).fetchall()
    print("\n===== %s  %d 条 ====="%(flag,len(rows)))
    for r in rows[:8]:
        print("  #%d [%s] det=%s"%(r["id"],r["qtype"],(r["detail"] or "")[:40]))
        print("    S=%s"%(r["stem"] or "")[:90].replace("\n"," "))
        print("    A=%s"%(r["answer"] or "")[:60].replace("\n"," "))
con.close()
