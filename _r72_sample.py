# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (721996,1363543,1846277,2107272,678664,1611852):
    r=c.execute("SELECT id,qtype,stem,answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*18,"#",qid,r['qtype'])
    print(r['stem'][:400])
    print("ANS:",(r['answer'] or '')[:40])
c.close()
