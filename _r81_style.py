# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
print("--- 绝对值分式样本 a/|a| ---")
for r in c.execute("SELECT id,stem,answer FROM questions WHERE stem LIKE '%/|%' OR answer LIKE '%/|%' LIMIT 10"):
    print(r['id'],"|",(r['stem'] or '')[:50],"|",(r['answer'] or '')[:30])
print("--- 库内第8题(2259560邻近) 源卷对应 ---")
for r in c.execute("SELECT id,seq,stem,answer FROM questions WHERE resource_id=731821 AND seq IN (69,70)"):
    print(r['id'],r['seq'],"|",(r['stem'] or '')[:40],"|",(r['answer'] or '')[:30])
c.close()
