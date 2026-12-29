# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
rows=c.execute("select id,analysis from questions where analysis like '%^(%' limit 5").fetchall()
for r in rows:
    print(r["id"], (r["analysis"] or "")[:160].replace("\n"," "))
print("--- 上标字母样本 ---")
rows=c.execute("select id,stem,analysis from questions where analysis like '%2^%' or stem like '%4^%' limit 5").fetchall()
for r in rows:
    print(r["id"],"S:",(r["stem"] or "")[:60],"A:",(r["analysis"] or "")[:120].replace("\n"," "))
