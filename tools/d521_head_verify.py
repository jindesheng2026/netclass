# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
bak=con.execute("SELECT COUNT(*) n FROM _d518_bak WHERE flag='img_head_close'").fetchone()["n"]
print("备份 img_head_close",bak)
n=con.execute("SELECT COUNT(*) n FROM quality_flags WHERE flag='img_head_unfixed' AND active=1").fetchone()["n"]
print("img_head_unfixed active",n)
for i in [2127756,2125264,1778942]:
    r=con.execute("SELECT id,options FROM questions WHERE id=?",(i,)).fetchone()
    if r: print(" #%d opts:%s"%(r["id"],(r["options"] or "")[:90]))
con.close()
