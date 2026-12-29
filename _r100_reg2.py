# -*- coding: utf-8 -*-
import sqlite3, os, textwrap
DB=os.path.join(r"E:\jin\netclass","data","app.db")
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
for r in c.execute("SELECT code,name,judge_sql,py_filter FROM issue_registry ORDER BY code"):
    sql=(r["judge_sql"] or "").replace("\n"," ")
    print(f"{r['code']} [{r['py_filter'] or '-'}] {r['name']}\n   SQL: {sql[:160]}")
c.close()
