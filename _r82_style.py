# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
print("--- 系数分数 (1)/(2) 样本 ---")
for r in c.execute("SELECT id,stem,answer FROM questions WHERE stem LIKE '%(1)/(2)%' OR answer LIKE '%(1)/(2)%' LIMIT 8"):
    print(r['id'],"|",(r['stem'] or '')[:40],"|",(r['answer'] or '')[:30])
print("--- 升幂/降幂排列样本 ---")
for r in c.execute("SELECT id,stem,answer FROM questions WHERE stem LIKE '%升幂%' OR stem LIKE '%降幂%' LIMIT 8"):
    print(r['id'],"|",(r['stem'] or '')[:44],"|",(r['answer'] or '')[:28])
c.close()
