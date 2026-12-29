# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("SELECT id,seq,stem FROM questions WHERE resource_id=738463 AND seq IN (10,13) ORDER BY seq").fetchall()
for qid,seq,stem in rows:
    print("="*10, qid, "seq",seq)
    print(repr(stem[:260] if stem else "(空)"))
c.close()
