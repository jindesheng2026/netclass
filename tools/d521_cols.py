# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
cols=con.execute("PRAGMA table_info(questions)").fetchall()
for c in cols: print(c["name"],c["type"])
con.close()
