# -*- coding: utf-8 -*-
import sqlite3, os
con=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
con.row_factory=sqlite3.Row
tot=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
ha=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1 AND has_answer=1").fetchone()["c"]
print("在池",tot,"有答案",ha)
for r in con.execute("""SELECT flag,sev,COUNT(*) c FROM quality_flags WHERE active=1 GROUP BY flag,sev ORDER BY c DESC"""):
    print("  [%d] %-22s %d"%(r["sev"],r["flag"],r["c"]))
con.close()
