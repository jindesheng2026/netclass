# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for rid in [744099,744239,744596]:
    r=db.execute('SELECT path,name FROM resources WHERE id=?',(rid,)).fetchone()
    print(rid, r[0] if r else 'NA', os.path.exists(r[0]) if r else '')
db.close()
