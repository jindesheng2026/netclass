# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
tot = c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pick = c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
bad = c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
print("全库", tot, "pickable", pick, "opts_bad", bad)
c.close()
