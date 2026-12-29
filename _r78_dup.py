# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
print("--- rid 27562 含 8a³ 因式分解 ---")
for r in c.execute("SELECT id,seq,qtype,stem,answer,analysis,images FROM questions WHERE resource_id=27562 AND stem LIKE '%8a%'"):
    print(dict(r))
print("--- rid 738040 含 相反数/绝对值 ---")
for r in c.execute("SELECT id,seq,qtype,stem,answer FROM questions WHERE resource_id=738040 AND (stem LIKE '%相反数%' OR stem LIKE '%绝对值%') ORDER BY seq"):
    print(r['id'],r['seq'],r['qtype'],(r['stem'] or '')[:40],"|",(r['answer'] or '')[:30])
c.close()
