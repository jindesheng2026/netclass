# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=c.execute("""SELECT id,seq,qtype,stem,answer FROM questions
 WHERE resource_id=737938 ORDER BY seq,id LIMIT 20""").fetchall()
for r in rows:
    s=(r['stem'] or '').replace('\n',' ')[:50]
    a=(r['answer'] or '').replace('\n',' ')[:20]
    print(f"#{r['id']} seq{r['seq']:<3} {r['qtype']:<6} ans={a!r} | {s}")
c.close()
