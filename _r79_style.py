# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 立方根写法惯例
print("--- 立方根写法样本 ---")
n=0
for r in c.execute("SELECT id,stem,answer FROM questions WHERE stem LIKE '%√%' AND (stem LIKE '%³√%' OR answer LIKE '%³√%') LIMIT 8"):
    print(r['id'],"|",(r['stem'] or '')[:30],"|",(r['answer'] or '')[:24]); n+=1
# 表格填空文本惯例：含 代数式/结果/表格
print("--- 表格题写法样本 ---")
for r in c.execute("SELECT id,stem FROM questions WHERE stem LIKE '%代数式%' AND stem LIKE '%结果%' LIMIT 8"):
    print(r['id'],"|",(r['stem'] or '').replace("\n"," / ")[:70])
c.close()
