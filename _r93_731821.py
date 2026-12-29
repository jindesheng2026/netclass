# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for r in c.execute("select id,seq,qtype,stem,answer from questions where resource_id=731821 order by seq"):
    print(r["id"],"seq%s"%r["seq"],r["qtype"],"|",(r["stem"] or "")[:42].replace("\n"," "),"| A:",(r["answer"] or "")[:18].replace("\n"," "))
