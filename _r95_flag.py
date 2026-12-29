# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
ids=["1247533","1036556","1059599","1619594","1853858","1922976","1927497","2102431","2208678"]
for i in ids:
    r=cur.execute("SELECT id,opts_bad,cond_bad,txt_bad,pickable,is_final,has_answer FROM questions WHERE id=?",(i,)).fetchone()
    print(f"#{r['id']} opts={r['opts_bad']} cond={r['cond_bad']} txt='{r['txt_bad']}' pick={r['pickable']} final={r['is_final']} ha={r['has_answer']}")
con.close()
