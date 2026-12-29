# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
for r in c.execute("SELECT flag,sev,COUNT(*) n FROM quality_flags WHERE active=1 GROUP BY flag,sev ORDER BY n DESC"):
    print(r["flag"], r["sev"], r["n"])
c.close()
