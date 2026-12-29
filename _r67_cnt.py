# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pk=c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
ob=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
print("全库",tot,"pickable",pk,"opts_bad",ob)
c.close()
