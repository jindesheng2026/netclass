# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=2185186
r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
if not r:
    print('不在库'); sys.exit()
for k in r.keys(): print(k,'=',repr(r[k])[:200])
db.close()
