# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r'E:\jin\netclass\data\app.db')
for label,sql in [("total","SELECT COUNT(*) FROM questions"),
    ("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),
    ("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1"),
    ("ha1","SELECT COUNT(*) FROM questions WHERE has_answer=1")]:
    print(label,con.execute(sql).fetchone()[0])
print("bak 备份行数",con.execute("SELECT COUNT(*) FROM _r99_bak").fetchone()[0])
con.close()
