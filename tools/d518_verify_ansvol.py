# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inp=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
out=tot-inp
bak=con.execute("SELECT COUNT(*) c FROM _d518_bak").fetchone()["c"]
fl=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag='answer_key_vol' AND active=1").fetchone()["c"]
key=con.execute("SELECT COUNT(*) c FROM resources WHERE is_answer_key=1").fetchone()["c"]
print("总=%d 在池=%d 池外=%d 备份=%d 答案卷flag=%d 答案卷标记=%d"%(tot,inp,out,bak,fl,key))
# 抽查出池题
for q in (22091,1316935,1576090):
    r=con.execute("SELECT id,pickable FROM questions WHERE id=?",(q,)).fetchone()
    print("  #%d pickable=%s"%(q,r["pickable"]))
con.close()
