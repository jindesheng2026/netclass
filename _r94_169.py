# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
r=cur.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,images FROM questions WHERE id=?",("1696682",)).fetchone()
for k in ["id","resource_id","seq","qtype"]:
    print(k,"=",r[k])
print("STEM:\n",r["stem"])
print("\nANSWER:",r["answer"])
print("\nANALYSIS:\n",r["analysis"])
con.close()
