# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=c.execute("""SELECT id,stem FROM questions WHERE qtype IN ('solve','fill')
 AND stem LIKE '%方程组%' AND (stem LIKE '{%' OR stem LIKE '%\n{%')
 LIMIT 6""").fetchall()
for r in rows:
    print("="*16,r['id'])
    print(r['stem'])
c.close()
