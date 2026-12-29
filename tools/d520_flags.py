# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
for row in c.execute("SELECT flag,sev,COUNT(*) FROM quality_flags WHERE active=1 GROUP BY flag,sev ORDER BY 3 DESC"):
    print(row)
c.close()
