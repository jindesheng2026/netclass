# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
for rid in (2757, 513108, 1742, 51685, 17634):
    r = con.execute('SELECT id,name,path,grade,subject FROM resources WHERE id=?', (rid,)).fetchone()
    print(dict(r) if r else rid)
    print()

