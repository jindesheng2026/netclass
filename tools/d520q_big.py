# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
t=c.execute("SELECT COUNT(*) n FROM questions").fetchone()["n"]
p=c.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1").fetchone()["n"]
print("总",t,"在池",p,"池外",t-p)
c.close()
