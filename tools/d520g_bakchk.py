# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
row=c.execute("SELECT sql FROM sqlite_master WHERE name='_d518_bak'").fetchone()
print(row[0] if row else "NO BAK TABLE")
print("rows:",c.execute("SELECT COUNT(*) FROM _d518_bak").fetchone()[0])
c.close()
