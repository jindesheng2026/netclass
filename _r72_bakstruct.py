# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
for t in ("_r71_bak",):
    print(t, [r[1] for r in c.execute(f"PRAGMA table_info({t})")])
c.close()
