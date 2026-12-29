# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
print('RES COLS:',[r[1] for r in db.execute('PRAGMA table_info(resources)')])
for rid in (731333,):
    r=db.execute('SELECT * FROM resources WHERE id=?',(rid,)).fetchone()
    print(r)
db.close()
