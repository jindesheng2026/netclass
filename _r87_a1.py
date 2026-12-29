# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (2126898,):
    r=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    for k in ("stem","answer","analysis"):
        print("---",k); print(r[k])
c.close()
