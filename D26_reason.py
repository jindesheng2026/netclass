# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("SELECT txt_reason,opts_bad,txt_bad,pickable FROM questions WHERE txt_reason LIKE '%破图%'").fetchall()
c=collections.Counter(r[0] for r in rows)
for k,v in c.most_common(): print(v,repr(k))
print("---opts_bad---")
print(collections.Counter(r[1] for r in rows))
print("---pickable---")
print(collections.Counter(r[3] for r in rows))
db.close()
