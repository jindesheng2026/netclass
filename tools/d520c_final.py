# -*- coding: utf-8 -*-
import sqlite3, os, sys, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[r["qid"] for r in con.execute("SELECT qid FROM quality_flags WHERE flag='analysis_shell' AND sev=1 AND active=1")]
print("sev1:",len(ids))
for i in random.sample(ids,min(8,len(ids))):
    q=con.execute("SELECT id,pickable,stem,answer FROM questions WHERE id=?",(i,)).fetchone()
    b=con.execute("SELECT rid,length(stem) sl,length(answer) al FROM _d518_bak WHERE id=? ORDER BY ts DESC LIMIT 1",(i,)).fetchone()
    print("#%d pickable=%s 干长=%d 备份 rid=%s 答长=%d"%(q["id"],q["pickable"],len(q["stem"] or ""),b["rid"],b["al"]))
con.close()
