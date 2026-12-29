# -*- coding: utf-8 -*-
import sqlite3, os, sys, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[r["id"] for r in con.execute("SELECT qid id FROM quality_flags WHERE flag='opt_bad' AND source='d520b_optlabel' AND active=1")]
print("出池条数:",len(ids))
random.seed(1)
for i in random.sample(ids,10):
    q=con.execute("SELECT id,resource_id,pickable,stem,options FROM questions WHERE id=?",(i,)).fetchone()
    b=con.execute("SELECT rid,length(stem) sl,length(analysis) al FROM _d518_bak WHERE id=? ORDER BY ts DESC LIMIT 1",(i,)).fetchone()
    print("#%d pickable=%s 干长=%d 备份 rid=%s 干长=%d 解析长=%d 选=%s"%(
        q["id"],q["pickable"],len(q["stem"] or ""),b["rid"],b["sl"],b["al"],(q["options"] or "")[:30]))
con.close()
