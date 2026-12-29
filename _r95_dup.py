# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("""SELECT id,resource_id,seq,answer,opts_bad FROM questions
  WHERE stem LIKE '%总产量%' AND stem LIKE '%100吨%' AND qtype='choice'""").fetchall()
for r in rows:
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} ans={r['answer']} opts={r['opts_bad']}")
con.close()
