# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
r=db.execute("SELECT path,name,quality,question_count,answer_count,parse_msg FROM resources WHERE id=?",(734955,)).fetchone()
for k in r.keys(): print(k,'=',r[k])
print('存在',os.path.exists(r['path']))
db.close()
