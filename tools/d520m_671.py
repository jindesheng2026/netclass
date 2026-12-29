# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("SELECT id,stem,options,answer,analysis FROM questions WHERE id=?",(671432,)).fetchone()
print("干:\n",r["stem"])
print("\n选:",r["options"])
print("答:",r["answer"])
con.close()
