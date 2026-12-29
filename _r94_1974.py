# -*- coding: utf-8 -*-
import sqlite3, json
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
r=cur.execute("SELECT id,answer,images FROM questions WHERE id=?",("1271974",)).fetchone()
print("answer:",r["answer"])
print("images:",r["images"])
con.close()
