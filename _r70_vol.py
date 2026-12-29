# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.row_factory=sqlite3.Row
rows=c.execute("""SELECT id,seq,qtype,score,answer,stem FROM questions
 WHERE resource_id=737818 ORDER BY seq""").fetchall()
for r in rows:
    s=(r['stem'] or '').replace('\n',' ')[:46]
    a=(r['answer'] or '').replace('\n',' ')[:24]
    print(f"#{r['id']} seq{r['seq']:<3} {r['qtype']:<6} sc={r['score']} ans={a!r} | {s}")
c.close()
