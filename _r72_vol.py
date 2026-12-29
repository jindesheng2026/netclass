# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for rid in (25037,25045):
    print("#"*20,"rid",rid)
    rows=c.execute("""SELECT id,seq,qtype,stem,answer FROM questions
     WHERE resource_id=? ORDER BY seq,id""",(rid,)).fetchall()
    for r in rows:
        s=(r['stem'] or '').replace('\n',' ')
        tail=s[-70:]
        print(f"#{r['id']} seq{r['seq']:<3} {r['qtype']} ans={(r['answer'] or '')[:18]!r} | …{tail}")
c.close()
