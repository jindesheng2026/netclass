# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
print(con.execute("SELECT name FROM sqlite_master WHERE name='_d518_bak'").fetchone())
print(con.execute("SELECT COUNT(*) FROM _d518_bak").fetchone()[0])
con.close()
