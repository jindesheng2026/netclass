# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for tid in (1851717,2091051,2125094):
    t=con.execute("SELECT answer FROM questions WHERE id=?",(tid,)).fetchone()
    b=con.execute("SELECT answer FROM _d518_bak WHERE id=? ORDER BY ts DESC LIMIT 1",(tid,)).fetchone()
    print("#%d\n  现答:%r\n  旧答:%r"%(tid,t["answer"],b["answer"] if b else "无"))
con.close()
