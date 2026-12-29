# -*- coding: utf-8 -*-
import sqlite3, os, sys, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
fl=con.execute("SELECT qid,rid FROM quality_flags WHERE flag='answer_lead_shell' AND active=1").fetchall()
print("留档标:",len(fl))
bad=0
for r in fl[:5]:
    q=con.execute("SELECT pickable,has_answer FROM questions WHERE id=?",(r["qid"],)).fetchone()
    print("#%d pickable=%d ha=%d"%(r["qid"],q["pickable"],q["has_answer"]))
    if q["pickable"]!=1: bad+=1
bak=con.execute("SELECT COUNT(*) FROM _d518_bak WHERE flag='d520h_lead_shell'").fetchone()[0]
print("备份:",bak," 出池异常:",bad)
con.close()
