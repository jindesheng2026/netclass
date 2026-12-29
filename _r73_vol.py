# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=c.execute("""SELECT id,seq,qtype,length(stem) sl,length(COALESCE(analysis,'')) al,answer
  FROM questions WHERE resource_id=26588 ORDER BY seq,id""").fetchall()
for r in rows:
    print(f"#{r['id']} seq{r['seq']:<3} {r['qtype']:<6} stem{r['sl']:<4} ana{r['al']:<4} ans={(r['answer'] or '')[:14]!r}")
c.close()
