# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for qid in ["2259571","1869262"]:
    r=cur.execute("SELECT id,qtype,opts_bad,has_answer,pickable,substr(stem,1,40) s FROM questions WHERE id=?",(qid,)).fetchone()
    if r: print(f"#{r['id']} qtype={r['qtype']} opts_bad={r['opts_bad']} ha={r['has_answer']} pick={r['pickable']} | {r['s']}")
con.close()
