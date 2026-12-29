# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["908326","1247565","1247533"]:
    r=cur.execute("SELECT id,options,answer FROM questions WHERE id=?",(i,)).fetchone()
    print(f"#{r['id']} ans={r['answer']}"); print("  ",r["options"])
con.close()
