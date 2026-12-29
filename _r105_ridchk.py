# -*- coding: utf-8 -*-
import sqlite3, os
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for rid in ['739533','743353','732804']:
    r=con.execute("SELECT id,path,name,stage,grade,subject FROM resources WHERE id=?",(rid,)).fetchone()
    print(rid, dict(r) if r else 'NOT FOUND')
q=con.execute("SELECT id,resource_id FROM questions WHERE resource_id=739533 LIMIT 1").fetchone()
print('q',dict(q) if q else 'none')
con.close()
