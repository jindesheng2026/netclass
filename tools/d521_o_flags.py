# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
for i in [970633,1278822,2174074,2182565,2208889,2235550]:
    fs=c.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=?",(i,)).fetchall()
    print(i,[(x["flag"],x["sev"],x["active"]) for x in fs])
c.close()
