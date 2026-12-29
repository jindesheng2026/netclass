# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
for r in c.execute("SELECT code,flag,sev,gate,scope,py_filter FROM issue_registry ORDER BY code"):
    print(r["code"],r["flag"],"sev",r["sev"],"gate",r["gate"],"scope",r["scope"],"fn",r["py_filter"])
c.close()
