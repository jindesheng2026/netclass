# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inp=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
bak=con.execute("SELECT COUNT(*) c FROM _d518_bak").fetchone()["c"]
fl=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag='issue_r12_dup' AND active=1").fetchone()["c"]
print("总=%d 在池=%d 池外=%d 备份=%d r12flag=%d"%(tot,inp,tot-inp,bak,fl))
for q in (124392,125928,233917):
    r=con.execute("SELECT id,pickable FROM questions WHERE id=?",(q,)).fetchone()
    print("  #%d pickable=%s"%(q,r["pickable"]))
con.close()
