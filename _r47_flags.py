# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT id,seq,qtype,pickable,is_final,opts_bad,has_answer,
 length(stem),length(answer),length(analysis)
 FROM questions WHERE resource_id=738463 ORDER BY seq""").fetchall()
for r in rows: print(r)
print("\n卷内 final=1:",sum(1 for r in rows if r[4]==1)," pickable=1:",sum(1 for r in rows if r[2] and r[3]==1))
c.close()
