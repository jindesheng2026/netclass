# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
bad=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)<>0").fetchone()[0]
print("total",tot,"opts_bad",bad)
c.close()
