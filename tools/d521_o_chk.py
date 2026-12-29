# -*- coding: utf-8 -*-
import sqlite3, os, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [2123933,2123934,2126443,2123937,2171544]:
    r=con.execute("SELECT options FROM questions WHERE id=?",(i,)).fetchone()
    opts=json.loads(r["options"])
    print("#%d"%i)
    for o in opts: print("   ",repr(o))
con.close()
