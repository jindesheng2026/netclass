# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1062232,1064975,2096694):
    r=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,pickable,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    fl=con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?",(qid,)).fetchall()
    print("#%d rid=%s [%s] pick=%d ha=%d 答案:[%s]"%(r["id"],r["resource_id"],r["qtype"],r["pickable"],r["has_answer"],(r["answer"] or "")[:20]))
    print("  flags:",[(x["flag"],x["sev"],x["active"]) for x in fl])
con.close()
