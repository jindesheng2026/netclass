# -*- coding: utf-8 -*-
import sqlite3, os
DB=os.path.join(r"E:\jin\netclass","data","app.db")
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
try:
    for r in c.execute("SELECT code,name,fix_policy,last_count,last_pool,status FROM issue_registry ORDER BY code"):
        print(r["code"],"|",r["name"],"| count",r["last_count"],"pool",r["last_pool"])
except Exception as e:
    print("ERR",e)
c.close()
