# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [143042,640475,590592,242818,21488,483938,146737]:
    r=con.execute("SELECT id,qtype,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    print("="*60)
    print("#%d [%s]"%(i,r["qtype"]))
    print("S:",(r["stem"] or "")[:120].replace("\n"," "))
con.close()
