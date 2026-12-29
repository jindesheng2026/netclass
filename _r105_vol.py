# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r'E:\jin\netclass\data\app.db')
total=con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
ob=con.execute("SELECT COUNT(*) FROM questions WHERE opts_bad=1").fetchone()[0]
pk=con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
print(f'total {total}  opts_bad {ob}  pickable {pk}')
bak=con.execute("SELECT COUNT(DISTINCT id) FROM _r99_bak").fetchone()[0]
print('bak 去重 id',bak)
con.close()
