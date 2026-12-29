# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.row_factory=sqlite3.Row
r=c.execute("SELECT analysis,answer,stem FROM questions WHERE id=1949183").fetchone()
print("STEM:\n",r['stem'])
print("\nANSWER:\n",r['answer'])
print("\nANALYSIS:\n",r['analysis'])
c.close()
