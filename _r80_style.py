# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
print("--- a^m / 幂乘方 fill 题干样本 ---")
n=0
for r in c.execute("SELECT id,stem,answer FROM questions WHERE qtype='fill' AND stem LIKE '%a%' AND (stem LIKE '%^%' OR stem LIKE '%³%') LIMIT 12"):
    print(r['id'],"|",(r['stem'] or '')[:48],"|",(r['answer'] or '')[:20]); n+=1
print("--- 含 m 指数样本 ---")
for r in c.execute("SELECT id,stem FROM questions WHERE stem LIKE '%^(m)%' OR stem LIKE '%^(3m)%' LIMIT 8"):
    print(r['id'],"|",(r['stem'] or '')[:50])
c.close()
