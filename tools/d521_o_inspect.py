# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [1278822,2174074,2182565,2208889,2235550,970633]:
    r=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE id=?",(i,)).fetchone()
    print("="*70)
    print("#%d rid=%s [%s]"%(r["id"],r["resource_id"],r["qtype"]))
    print("S:",(r["stem"] or "")[:220])
    print("A:",(r["answer"] or "")[:120])
    print("L:",(r["analysis"] or "")[:120])
con.close()
