# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2264725]:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    for k in r.keys(): print(k,'=',repr(r[k])[:160])
db.close()
