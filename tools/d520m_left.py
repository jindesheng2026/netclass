# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for qid in (1543481,1578713,1602305,1603680,607840,627006,671432):
    r=con.execute("SELECT id,pickable,stem,options,answer FROM questions WHERE id=?",(qid,)).fetchone()
    if r: print("#%d pick=%d 答:[%s] | %s"%(qid,r["pickable"],(r["answer"] or "")[:12],(r["stem"] or "").replace("\n"," ")[:40]))
con.close()
