# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
r=cur.execute("SELECT id,seq,stem,options,answer,analysis FROM questions WHERE id=?",("1864612",)).fetchone()
print("seq",r["seq"],"answer",r["answer"])
print("STEM:\n",r["stem"])
print("\nOPTIONS:\n",r["options"])
print("\nANALYSIS:\n",r["analysis"])
con.close()
