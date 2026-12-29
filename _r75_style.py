# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 库内含根号 Unicode 或 sqrt 写法样本
for pat,name in [("√","Unicode √"),("sqrt","sqrt"),("√(","√(")]:
    rows=c.execute("SELECT id,stem FROM questions WHERE stem LIKE ? LIMIT 3",(f"%{pat}%",)).fetchall()
    print("="*10,name,len(rows))
    for r in rows:
        i=r['stem'].find(pat)
        print(f"  #{r['id']} …{r['stem'][max(0,i-12):i+30]!r}")
c.close()
