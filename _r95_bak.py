# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
# 备份表结构
cols=cur.execute("PRAGMA table_info(_p07_bak)").fetchall()
print("备份表列:",[c["name"] for c in cols])
ids=["1247533","1036556","1059599","1619594","1853858","1922976","1927497","2102431","2208678"]
for i in ids:
    rows=cur.execute("SELECT * FROM _p07_bak WHERE id=?",(i,)).fetchall()
    if not rows: print(f"#{i} 无备份"); continue
    for r in rows:
        d=dict(r)
        print(f"#{i}",{k:(str(v)[:18]) for k,v in d.items() if k!="id"})
con.close()
