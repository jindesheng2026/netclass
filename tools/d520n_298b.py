# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("SELECT stem FROM questions WHERE id=1044298").fetchone()
print(repr(r["stem"][:10]), [hex(ord(c)) for c in r["stem"][:6]])
con.close()
