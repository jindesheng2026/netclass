# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
r=c.execute("SELECT COUNT(DISTINCT resource_id) n FROM questions WHERE pickable=1").fetchone()
print("在池 rid 数",r["n"])
c.close()
