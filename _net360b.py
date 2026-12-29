# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r"C:\Program Files (x86)\360\360Safe\safemon\filelog.db"); cur=con.cursor()
for t in ("t1","t2"):
    cols=[d[1] for d in cur.execute(f"PRAGMA table_info({t})")]
    print(t, cols)
    rows=cur.execute(f"SELECT * FROM {t} ORDER BY rowid DESC LIMIT 12").fetchall()
    for r in rows:
        print(" ", str(r)[:200])
con.close()
