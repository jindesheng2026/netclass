# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for flag in ["answer_lead_shell","analysis_shell","stem_answer_shell"]:
    rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.analysis,f.detail
      FROM quality_flags f JOIN questions q ON q.id=f.qid
      WHERE f.active=1 AND f.flag=? AND q.pickable=1 ORDER BY q.id""",(flag,)).fetchall()
    print("\n===== %s  %d ====="%(flag,len(rows)))
    for r in rows[:6]:
        print("  #%d [%s] det=%s"%(r["id"],r["qtype"],(r["detail"] or "")[:34]))
        print("    S=%s"%(r["stem"] or "")[:60].replace("\n"," "))
        print("    A=%s  N=%s"%(repr((r["answer"] or "")[:28]),repr((r["analysis"] or "")[:28])))
con.close()
