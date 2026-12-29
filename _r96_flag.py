# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for i in ["2220920","2220946","1876991","1877066"]:
    r=cur.execute("SELECT id,has_answer,opts_bad,cond_bad,pickable,is_final,txt_bad FROM questions WHERE id=?",(i,)).fetchone()
    print(f"#{r['id']} ha={r['has_answer']} opts={r['opts_bad']} cond={r['cond_bad']} pick={r['pickable']} final={r['is_final']} txt={r['txt_bad']}")
con.close()
