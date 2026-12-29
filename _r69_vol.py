# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
rows=c.execute("SELECT id,seq,qtype,substr(stem,1,46),answer FROM questions WHERE resource_id=737534 ORDER BY seq").fetchall()
for r in rows:
    print(f"#{r[0]} seq{r[1]} {r[2]} | {(r[3] or '')[:38]!r} | ans={(r[4] or '')[:40]!r}")
c.close()
