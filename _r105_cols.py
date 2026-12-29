# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r'E:\jin\netclass\data\app.db')
cols=[r[1] for r in con.execute("PRAGMA table_info(resources)")]
print('resources 列:',cols)
# 找年级列
for col in cols:
    if col in ('grade','stage','subject','category','name'):
        vals=con.execute(f"SELECT DISTINCT {col} FROM resources LIMIT 30").fetchall()
        print(col, [v[0] for v in vals])
con.close()
