# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
c=sqlite3.connect(DB); q=lambda s:c.execute(s).fetchone()[0]
print("total",q("SELECT COUNT(*) FROM questions"))
print("opts1",q("SELECT COUNT(*) FROM questions WHERE opts_bad=1"))
print("pick1",q("SELECT COUNT(*) FROM questions WHERE pickable=1"))
print("stem含Ä",q("SELECT COUNT(*) FROM questions WHERE stem LIKE '%Ä%'"))
print("analysis含Ä",q("SELECT COUNT(*) FROM questions WHERE analysis LIKE '%Ä%'"))
c.close()
