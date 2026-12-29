# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
t=con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
p=con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
print("总",t,"在池",p,"池外",t-p)
for x in con.execute("SELECT flag,sev,COUNT(*) n FROM quality_flags WHERE active=1 GROUP BY flag,sev ORDER BY n DESC"):
    print(x["flag"],x["sev"],x["n"])
con.close()
